# ciber-lab

Hands-on security practice notes, hardened configurations and a fictional agribusiness case study (asset inventory, access control, backups, risk). Work in progress, in Spanish, with English summaries.

Notas de práctica de ciberseguridad, configuraciones seguras y el caso de una agroempresa de práctica.

## Qué hay aquí
- `laboratorio/`: prácticas hechas en mis propios equipos, máquinas virtuales y red de casa.
- `agroempresa/`: caso de estudio de una empresa **ficticia**: inventario, accesos, copias, riesgos y políticas.
- `listas/`: listas de chequeo reutilizables.

## Reglas
- Todo lo de `agroempresa/` es inventado. No describe a ninguna empresa real.
- Sin claves, contraseñas, direcciones reales ni datos de terceros.
- Ninguna prueba sobre sistemas ajenos sin autorización escrita de su dueño.
## Control de secretos
Antes de cada commit, un programa revisa que no entren claves, contraseñas, nombres de red, direcciones IP públicas ni datos de clientes. Si encuentra algo, detiene el commit y dice en qué archivo y en qué línea está.

- Se activa una vez por cada copia del repositorio: `git config core.hooksPath .githooks`
- El programa es `.githooks/revisar_secretos.py`. GitHub, por su parte, rechaza el push si detecta tokens de servicios conocidos.
- Los nombres de clientes, fincas y redes propias van en `~/.terminos_privados.txt`, fuera del repositorio.

Autor: Juan Gabriel Osorio Rueda. Proyecto personal, independiente de cualquier institución.
