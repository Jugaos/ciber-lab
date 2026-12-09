# distribuidora

Caso de estudio **ficticio** de 2027, bloques 1 y 2 (4 de enero – 20 de junio). No describe a ninguna empresa real.

*Fictional case study: a small distributor loses its orders file on a Friday and must ship on Monday. Who can restore it, how do they prove it is complete, and what would the business lose if they could not?*

## El problema
Una distribuidora privada inventada pierde un viernes el archivo de pedidos y el lunes hay que despachar. En 12 semanas, del 4 de enero al 28 de marzo de 2027, este caso responde tres preguntas:

1. ¿Quién puede recuperar el archivo?
2. ¿Cómo comprueba que está completo?
3. ¿Qué perdería la empresa si no se pudiera recuperar?

## Partes
Cada carpeta se crea cuando se usa por primera vez.

- `datos/`: pedidos y productos ficticios, con su diccionario de datos. Los pedidos se generan con una semilla fija, para que otra persona obtenga los mismos.
- `scripts/`: programas en Python y consultas SQL: leer, revisar, cargar en SQLite, copiar con fecha y hash, conciliar e informar.
- `controles/`: permisos, plan de copias, guía de restauración y evidencias.
- `informes/`: la página para el gerente, que responde «¿qué perdería la empresa?».

## Reglas
- Todo es inventado: nombres de clientes de práctica, sin cédulas, NIT, teléfonos ni direcciones reales.
- La base SQLite no se sube. Un script la vuelve a armar desde el CSV.
- Un script está terminado cuando otra persona lo corre y obtiene el mismo resultado.

## Cierre: 28 de marzo de 2027
Se publica el caso: diagrama de red y activos, permisos, restauración e informe. Otra persona reproduce la restauración del archivo de pedidos siguiendo la guía. Al cerrar se graba una explicación de dos minutos en inglés.
