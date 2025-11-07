# -*- coding: utf-8 -*-
from odoo import api, SUPERUSER_ID
from odoo.modules.module import get_module_resource
import base64

def post_init_hook(cr, registry):
    env = api.Environment(cr, SUPERUSER_ID, {})

    # Crear el icono de checkout SOLO si el modelo existe en este build
    try:
        PaymentIcon = env['payment.icon']
    except KeyError:
        return  # Modelo no disponible, salimos sin fallar

    icon = PaymentIcon.search([('name', '=', 'NetPay')], limit=1)
    if not icon:
        img_path = get_module_resource('payment_netpay', 'static/src/img', 'netpay_logo.png')
        data = False
        if img_path:
            with open(img_path, 'rb') as f:
                data = base64.b64encode(f.read())
        vals = {'name': 'NetPay'}
        if data:
            if 'image' in PaymentIcon._fields:
                vals['image'] = data
            elif 'image_payment_form' in PaymentIcon._fields:
                vals['image_payment_form'] = data
        icon = PaymentIcon.create(vals)

    provider = env.ref('payment_netpay.payment_provider_netpay', raise_if_not_found=False)
    if provider and icon:
        provider.write({'payment_icon_ids': [(4, icon.id)]})
