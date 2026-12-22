# Propuesta de servicio | Automatización y consolidación de Excel

## Problema
Cuando cada área utiliza archivos separados, consolidar registros de forma manual consume tiempo y puede producir discrepancias o pérdida de formato.

## Solución propuesta
Una herramienta reproducible que valide la estructura de los archivos de entrada, consolide registros y genere un libro de salida con trazabilidad por archivo y área. Se ajustaría a las columnas, reglas y formatos reales del cliente.

## Entregables
- Inventario de entradas y reglas de validación.
- Programa de consolidación y generación del libro de salida.
- Reporte de filas procesadas y errores controlados.
- Pruebas con muestras anonimizadas, documentación de ejecución y entrega de código.

## Criterios de aceptación propuestos
- El total consolidado coincide con la suma de los registros válidos.
- La procedencia de cada registro queda identificada.
- Los formatos de fecha, importe, tipografía y relleno acordados se conservan.
- Los archivos originales no se sobrescriben.
- La salida se abre correctamente y supera las pruebas acordadas.

**Demostración existente:** [Excel Consolidator](../excel-consolidator/README.md). Sus límites están documentados; no supone compatibilidad universal con macros, gráficos, fórmulas, archivos protegidos ni formatos avanzados. Dichos requisitos se cotizarían tras inspeccionar una muestra.

**Precio y plazo:** a definir al confirmar número de archivos, frecuencia, volumen y formatos. No constituye un presupuesto vinculante ni una oferta aceptada.
