# Excel Consolidator | Automatización de reportes por área

**Demo original de portafolio / Original portfolio demo**

Una utilidad Python de línea de comandos que reúne archivos Excel con el mismo esquema en un único libro auditable. Esta muestra ficticia ilustra una solución adaptable al flujo documental de una organización; no es una implementación en una empresa ni contiene datos reales.

[English documentation](README.en.md) · [Entradas ficticias](examples/input/) · [Resultado de ejemplo](examples/output/consolidated.xlsx)

## Qué resuelve

- Consolidación reproducible de reportes administrativos sin copiar y pegar.
- Una pestaña general, pestañas por área y un resumen de cada archivo y su número de registros.
- Trazabilidad por fila: área, archivo original y número de fila de origen.
- Conservación de formato esencial: tipos de dato, fechas, moneda, fuente, color, bordes y alineación; alturas de fila y anchos de columna útiles.
- Validaciones antes de escribir el resultado, con protección frente a sobrescritura accidental.

## Ejemplo

Los cuatro archivos suministrados contienen ocho registros ficticios de Compras, Operaciones y Ventas. El resultado tiene cinco hojas: Summary, Consolidated, Compras, Operaciones y Ventas. Los conteos por área son 4, 2 y 2. La hoja general contiene todos los registros y sus referencias al origen.

La pestaña Summary muestra una línea por archivo y el total de registros, calculado durante la ejecución; no suma los importes ni elimina registros repetidos.

### Vista del resultado (sin instalar Python)

![Vista ilustrativa antes/después: fechas, importes, colores y procedencia de ocho registros ficticios](examples/antes-despues.svg)

La imagen muestra los valores y colores básicos extraídos de los XLSX de ejemplo; es una representación ilustrativa, no una captura de Excel. [Descarga el libro consolidado](examples/output/consolidated.xlsx) para revisarlo directamente.

## Uso local

Requisitos: Python 3.10+, openpyxl 3.1 y un sistema de archivos local compatible con enlaces duros (Linux/macOS típicamente; NTFS en Windows).

```bash
python -m venv .venv
```

Activa el entorno virtual según tu sistema operativo y ejecuta:

```bash
python -m pip install .
python examples/generate_demo.py
python -m excel_consolidator examples/input examples/output/consolidated.xlsx --sheet Registro --overwrite
```

También está disponible el comando instalado:

```bash
excel-consolidate examples/input examples/output/consolidated.xlsx --sheet Registro --overwrite
```

Salida comprobada:

```text
OK: 4 files | 3 areas | 8 rows
Output: examples/output/consolidated.xlsx
```

## Preparar archivos propios

1. Coloca las fuentes .xlsx en una carpeta separada del destino.
2. El nombre define el área: Area__Periodo.xlsx (sin doble guion bajo, se usa el nombre completo sin extensión).
3. Cada hoja debe tener encabezados de texto contiguos, únicos y en el mismo orden (exactitud después de quitar espacios en los extremos).
4. Por defecto se toma la hoja activa y la fila 1; usa --sheet Nombre y --header-row 3 si necesitas otra hoja o fila.
5. El programa omite filas completamente vacías y archivos temporales de Excel. Conserva valores cero y añade tres columnas de trazabilidad.
6. El destino debe terminar en .xlsx. No reemplaza una salida existente salvo con --overwrite, y no permite escribir en la carpeta de fuentes.

```bash
python -m excel_consolidator --help
python -m excel_consolidator reportes/capturas reportes/salida.xlsx --sheet Registro
```

## Validación reproducible

```bash
python -m unittest discover -s tests -v
```

Las pruebas ejecutan la CLI real y verifican archivos, filas, procedencia, estilos, ceros, conteos, filtros, paneles congelados, esquemas incompatibles, fórmulas, archivos protegidos, elección explícita de hoja/encabezado y nombres de hojas sin colisiones.

## Límites

Diseñada para reportes rectangulares y archivos locales de origen confiable. No soporta .xls, macros, tablas dinámicas, gráficos, imágenes, reglas de formato condicional, validaciones, hipervínculos, celdas combinadas en la tabla ni fórmulas; estas últimas deben exportarse primero como valores calculados. Las fórmulas se rechazan para no alterar referencias. No recalcula ni garantiza una copia visual idéntica. El estilo de los encabezados procede del primer reporte de cada tabla.

Carga los libros y sus filas en memoria; grandes volúmenes requieren pruebas de carga y controles adicionales. Se recomienda trabajar con copias y revisar Summary. Se probó con openpyxl; no se ha verificado de forma independiente en Excel de escritorio ni LibreOffice.

La demo no utiliza información privada, contraseñas, datos de clientes ni servicios externos. Las cifras son ficticias y no son resultados comerciales.

## Estructura

- excel_consolidator/: motor, CLI y punto de entrada.
- examples/input/: cuatro archivos ficticios.
- examples/output/: libro consolidado.
- examples/generate_demo.py: generador de ejemplos.
- tests/test_cli.py: pruebas automatizadas.
- pyproject.toml: dependencia y consola instalable.
