# Órbita — Panel de operaciones / Operations dashboard

**Demo original de portafolio.** Administración de pedidos para una pyme, con una interfaz adaptable. Los clientes, negocio, montos y pedidos son datos sintéticos. No hay backend ni dependencias externas.

## Español
- KPIs: total de pedidos, pendientes/en proceso, entregados, monto de pedidos no cancelados (MXN).
- Gráfico por estados y agenda de entregas próximas/atrasadas.
- Búsqueda por número, cliente o producto y filtros por estado y prioridad.
- Alta/edición de pedidos, notas e historial de cambios.
- Exportación CSV del resultado filtrado (campos entrecomillados, protección básica contra fórmulas).
- Persistencia local, recuperación de datos inválidos y restablecimiento de demo con confirmación.
- Diseño responsive y navegación básica por teclado.

### Ejecutar y probar

Abre index.html en un navegador moderno. Alternativamente, desde esta carpeta:

    python3 -m http.server 8000

Abre http://localhost:8000/. Las pruebas de lógica no tienen dependencias (Node 18+):

    node --test test-core.cjs

### Recorrido demostrativo: atender un pedido y comprobar el resultado

Con el [HTML autónomo del panel](../docs/index.html), descarga el archivo y ábrelo en un navegador moderno, o usa el servidor local descrito arriba. Recomendamos este último para comprobar el almacenamiento local. No hay que instalar dependencias ni introducir datos reales.

1. En una sesión de demostración, selecciona **Restablecer demo** y confirma. Esto borra los cambios locales de la demo, no datos de un servidor.
2. Busca `cafe` en Pedidos recientes: aparece un registro, PED-1051 — Café Brújula.
3. Edita el pedido, cambia Estado de **Pendiente** a **Entregado** y guarda. Los indicadores esperados son:

   | Indicador | Antes | Después |
   | --- | ---: | ---: |
   | Pedidos | 12 | 12 |
   | Pendientes / en proceso | 5 | 4 |
   | Entregados | 4 | 5 |
   | Tasa de entrega | 33% | 42% |
   | Monto no cancelado (MXN) | $31,995.00 | $31,995.00 |

4. Vuelve a abrir el pedido; el historial debe mostrar Pendiente y Entregado, con sus fechas.
5. Recarga la página y busca `cafe` otra vez. Si el navegador permite almacenamiento local, el nuevo estado debe mantenerse.
6. Exporta CSV con la búsqueda activa: debe contener los encabezados y un solo registro, PED-1051, con estado Entregado.
7. Restablece la demo para recuperar los datos sintéticos iniciales.

**Verificación de la lógica (26 dic 2026):** se ejecutó el mismo módulo integrado en el HTML autónomo y se comprobaron los valores de la tabla, el historial, la recarga con un almacenamiento simulado y las dos líneas del CSV. La interacción completa, la descarga desde un navegador y el despliegue de GitHub Pages todavía no se han verificado.

### Límites

Es una demostración, no un ERP de producción. Sin cuentas, inventario, pagos, facturación, usuarios simultáneos, permisos, auditoría de servidor ni copias de seguridad. Los registros se guardan en el origen de almacenamiento del navegador y pueden perderse al borrar los datos locales. **No uses datos de clientes reales.** Una implementación real requiere backend, base de datos compartida, autenticación, controles de acceso, seguridad, copias de seguridad y más pruebas.

## English
A dependency-free, original portfolio demo for small business order operations, using synthetic company/customer/order records. Includes KPI cards, order status chart, overdue/next delivery queue, filters, add/edit orders, status history, CSV export and browser-local persistence. No real customer records, backend, third-party API, fonts or assets. Open index.html or serve the folder using python3 -m http.server 8000, then visit http://localhost:8000/. Run node --test test-core.cjs on Node 18+.

Not a production ERP. No payment/billing processing, inventory, authentication, shared database, server audits, backups or multi-user support. Browser storage can be cleared. Do not enter real client data.

## Architecture

- index.html — user-facing entry point, navigation, table, dialogs.
- styles.css — original responsive design.
- core.js — reusable data helpers, validation, metrics, date handling, CSV, storage.
- app.js — browser interactions, status rendering, event handlers.
- test-core.cjs — automated logic tests with Node's built-in test runner.
