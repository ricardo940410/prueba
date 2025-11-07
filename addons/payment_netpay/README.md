# payment_netpay (Odoo 18)

Integración NetPay Smart API (tarjeta presente) para Odoo 18 con **múltiples terminales** y **logos**:
- `payment.provider` extendido con credenciales OAuth y o2m de terminales.
- Modelo `payment.provider.terminal` para administrar S/N, Store ID, website y entorno.
- Endpoint `/payment/netpay/terminal/response` que responde `{"code":"00"}` a la TPV.
- Logo del provider en kanban: `image_128` cargado desde data.
- Logo del checkout: creado por `post_init_hook` **solo si** existe el modelo `payment.icon`.

## Instalación
1. Copiar el módulo a su ruta de addons y reiniciar Odoo.
2. Actualizar/instalar el módulo `payment_netpay`.
3. Completar credenciales OAuth en el provider NetPay y dar de alta las terminales.

## Notas
- Las vistas usan `<list>` (Odoo 18) en lugar de `<tree>`.
- El orden de `data/` garantiza que el provider exista antes de aplicar imágenes.
