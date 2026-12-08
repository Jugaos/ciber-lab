"""Control de secretos: bloquea el commit si entra algo que no debe ser publico.

Revisa las lineas que se van a guardar y busca:
  1. archivos que nunca se suben (config_local.*, .env, llaves, datos crudos);
  2. llaves privadas y tokens de servicios conocidos;
  3. contrasenas, claves y nombres de red escritos en el codigo;
  4. direcciones IP publicas;
  5. terminos privados de tu lista personal (clientes, fincas, redes Wi-Fi).

Uso:
  python .githooks/revisar_secretos.py              lo que esta en "git add"
  python .githooks/revisar_secretos.py --todo       todos los archivos del repo
  python .githooks/revisar_secretos.py --historial  todos los commits

La lista personal vive fuera del repositorio, en tu carpeta de usuario:
  ~/.terminos_privados.txt   (un termino por linea; las lineas con # no cuentan)

Si una linea es un falso positivo, escribe al final:  secretos: permitido
"""
import ipaddress
import re
import subprocess
import sys
from pathlib import Path

PERMISO = "secretos: permitido"
LISTA_PERSONAL = Path.home() / ".terminos_privados.txt"

ARCHIVOS_PROHIBIDOS = re.compile(
    r"(^|/)(config_local\.[^/]*|\.env(\.[^/]*)?|secrets\.[^/]*|credenciales\.[^/]*"
    r"|credentials[^/]*\.json|id_(rsa|ed25519|ecdsa)[^/]*|[^/]*\.(pem|key|pfx|p12|kdbx))$"
    r"|(^|/)datos/(raw|clientes)/|40_clientes",
    re.IGNORECASE,
)
ARCHIVOS_DE_EJEMPLO = re.compile(r"\.(example|ejemplo|sample|plantilla)$", re.IGNORECASE)

TOKENS = [
    ("llave privada", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY")),
    ("token de GitHub", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})")),
    ("llave de AWS", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("llave de Google", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("token de Slack", re.compile(r"\bxox[abprs]-[A-Za-z0-9\-]{10,}")),
    ("llave de un servicio de IA", re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}")),
    ("token de bot de Telegram", re.compile(r"\b\d{8,10}:[A-Za-z0-9_\-]{35}\b")),
]

PALABRA_SENSIBLE = (
    r"(password|passwd|pwd|contrase.a|secret[oa]?|token|api_?key|ssid|psk"
    r"|((?<![A-Za-z])red|wifi|mqtt|broker|api)_?(pass|clave|key)"
    r"|((?<![A-Za-z])red|wifi)_?(nombre|name)|(nombre|name)_?(wifi|red)"
    r"|(clave|pass)_?(wifi|red|mqtt|broker|api|secreta|acceso))"
)
# El nombre puede tener letras antes (wifiPassword), pero no minusculas pegadas
# despues (secretaria, tokens, passive no son secretos).
NOMBRE_SENSIBLE = (
    r"(?P<nombre>[A-Za-z0-9_]*" + PALABRA_SENSIBLE + r"(?-i:(?![a-z]))[A-Za-z0-9_]*"
    r"|(?-i:CLAVE[A-Z0-9_]*))"
)
ASIGNACION = re.compile(
    r"(?<![A-Za-z0-9_])" + NOMBRE_SENSIBLE
    + r"[\"']?\s*(\[\s*\d*\s*\])?(\s*:\s*[A-Za-z_][\w\[\]., |]*)?\s*(=|:)\s*"
    r"[\"'](?P<valor>[^\"']+)[\"']",
    re.IGNORECASE,
)
DEFINICION = re.compile(
    r"#\s*define\s+" + NOMBRE_SENSIBLE + r"\s+\"(?P<valor>[^\"]+)\"", re.IGNORECASE
)
VALOR_DE_EJEMPLO = re.compile(
    r"^(tu_|your_|mi_|<.*>$|\*+$|x{3,}$|\.{3}$|ejemplo|example|changeme|cambiar|dummy|\$\{|\{\{|%)",
    re.IGNORECASE,
)
DIRECCION_IP = re.compile(r"(?<![\d.])(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})(?![\d.])")
IP_CONOCIDAS = {"8.8.8.8", "8.8.4.4", "1.1.1.1", "1.0.0.1", "9.9.9.9"}


def git(*argumentos):
    """Corre git y devuelve su salida como texto."""
    orden = ["git", "-c", "core.quotepath=off", *argumentos]
    salida = subprocess.run(orden, capture_output=True)
    return salida.stdout.decode("utf-8", errors="replace")


def leer_lista_personal():
    if not LISTA_PERSONAL.is_file():
        return []
    lineas = LISTA_PERSONAL.read_text(encoding="utf-8-sig").splitlines()
    return [t.strip().lower() for t in lineas if t.strip() and not t.strip().startswith("#")]


def revisar_archivo(ruta):
    """Devuelve el motivo si el archivo no debe subirse."""
    if ARCHIVOS_PROHIBIDOS.search(ruta) and not ARCHIVOS_DE_EJEMPLO.search(ruta):
        return "este archivo nunca se sube"
    return None


def revisar_linea(linea, lista_personal):
    """Devuelve los motivos por los que la linea no debe publicarse."""
    if PERMISO in linea:
        return []
    motivos = [nombre for nombre, patron in TOKENS if patron.search(linea)]
    for patron in (ASIGNACION, DEFINICION):
        for hallazgo in patron.finditer(linea):
            if not VALOR_DE_EJEMPLO.search(hallazgo["valor"].strip()):
                motivos.append(f"valor escrito en '{hallazgo['nombre']}'")
    for texto in DIRECCION_IP.findall(linea):
        try:
            direccion = ipaddress.ip_address(texto)
        except ValueError:
            continue
        if direccion.is_global and texto not in IP_CONOCIDAS:
            motivos.append(f"direccion IP publica {texto}")
    minusculas = linea.lower()
    motivos += [f"termino privado '{t}'" for t in lista_personal if t in minusculas]
    return motivos


def lineas_agregadas(diferencia):
    """Recorre un diff y entrega (archivo, numero, texto) de cada linea nueva."""
    archivo, numero = None, 0
    for linea in diferencia.splitlines():
        if linea.startswith("+++ "):
            archivo = linea[6:] if linea.startswith("+++ b/") else None
        elif linea.startswith("@@"):
            numero = int(re.search(r"\+(\d+)", linea).group(1)) - 1
        elif linea.startswith("+") and archivo:
            numero += 1
            yield archivo, numero, linea[1:]
        elif linea.startswith(" "):
            numero += 1


def revisar(modo):
    lista_personal = leer_lista_personal()
    propio = ".githooks/revisar_secretos.py"
    hallazgos = []
    if modo == "--todo":
        archivos = git("ls-files").splitlines()
        lineas = []
        for ruta in archivos:
            try:
                texto = Path(ruta).read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            lineas += [(ruta, n, t) for n, t in enumerate(texto.splitlines(), 1)]
    else:
        if modo == "--historial":
            diferencia = git("log", "--all", "-p", "-U0", "--no-color", "--format=")
            archivos = sorted(set(git("log", "--all", "--name-only", "--format=").split("\n")) - {""})
        else:
            diferencia = git("diff", "--cached", "-U0", "--no-color")
            archivos = git("diff", "--cached", "--name-only", "--diff-filter=ACMR").splitlines()
        lineas = list(lineas_agregadas(diferencia))
    for ruta in archivos:
        motivo = revisar_archivo(ruta)
        if motivo:
            hallazgos.append((ruta, 0, motivo))
        if any(t in ruta.lower() for t in lista_personal):
            hallazgos.append((ruta, 0, "el nombre del archivo tiene un termino privado"))
    for ruta, numero, texto in lineas:
        if ruta != propio:
            hallazgos += [(ruta, numero, motivo) for motivo in revisar_linea(texto, lista_personal)]
    return hallazgos, bool(lista_personal)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    modo = sys.argv[1] if len(sys.argv) > 1 else "--preparado"
    hallazgos, hay_lista = revisar(modo)
    if not hay_lista and modo == "--preparado":
        print(f"Aviso: no hay lista personal en {LISTA_PERSONAL}. Clientes y redes no se revisan.")
    if not hallazgos:
        print("Control de secretos: nada que bloquear.")
        return 0
    print("\nCONTROL DE SECRETOS: esto no debe publicarse.\n")
    for ruta, numero, motivo in sorted(set(hallazgos)):
        lugar = f"{ruta}:{numero}" if numero else ruta
        print(f"  {lugar}  ->  {motivo}")
    print(
        "\nQue hacer:\n"
        "  - Mueve el valor a config_local.py o a .env y leelo desde alli.\n"
        "  - En las guias usa TU_RED y TU_CLAVE.\n"
        f"  - Si es un falso positivo, escribe al final de la linea:  {PERMISO}\n"
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
