# ciber-lab

Hands-on security practice notes, hardened configurations and fictional case studies for small businesses: a distributor (2027, first half) and a fruit packing house (from June 2027). Data, scripts, controls and reports for each case. Work in progress, in Spanish, with English summaries.

Notas de práctica de seguridad de la información, configuraciones seguras y casos de práctica de pymes **ficticias**, con sus datos, scripts, controles e informes.

## Qué hay aquí
- `laboratorio/`: prácticas hechas en mis propios equipos, máquinas virtuales y red de casa.
- `distribuidora/`: caso de 2027, bloques 1 y 2. Una distribuidora **ficticia** pierde su archivo de pedidos.
- `listas/`: listas de chequeo reutilizables.
- `agroempresa/`: caso del plan anterior. Se conserva, sin trabajo nuevo.

Desde el 21 de junio de 2027 se suma `empacadora/`: trazabilidad y gobierno de datos de una empacadora de fruta **ficticia**.

## Reglas
- Todo lo de `distribuidora/`, `empacadora/` y `agroempresa/` es inventado. No describe a ninguna empresa real.
- Sin claves, contraseñas, direcciones reales ni datos de terceros.
- Ninguna prueba sobre sistemas ajenos sin autorización escrita de su dueño.
## Control de secretos
Antes de cada commit, un programa revisa que no entren claves, contraseñas, nombres de red, direcciones IP públicas ni datos de clientes. Si encuentra algo, detiene el commit y dice en qué archivo y en qué línea está.

- Se activa una vez por cada copia del repositorio: `git config core.hooksPath .githooks`
- El programa es `.githooks/revisar_secretos.py`. GitHub, por su parte, rechaza el push si detecta tokens de servicios conocidos.
- Los nombres de clientes, fincas y redes propias van en `~/.terminos_privados.txt`, fuera del repositorio.

Autor: Juan Gabriel Osorio Rueda. Proyecto personal, independiente de cualquier institución.
