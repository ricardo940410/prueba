
# -*- coding: utf-8 -*-
{
    'name': 'POS Pickup Voucher (v18 FINAL)',
    'summary': 'POS: Recoger en sucursal/bodega con comprobante media carta (cliente/cajero).',
    'version': '18.0.1.0.3',
    'author': 'Luis + M365 Copilot',
    'category': 'Point of Sale',
    'license': 'LGPL-3',
    'depends': ['point_of_sale', 'stock'],
    'data': [
        'security/ir.model.access.xml',
        'data/sequence.xml',
        'report/paperformat.xml',
        'report/delivery_voucher_report.xml',
        'views/pos_delivery_voucher_views.xml',
    ],
    'assets': {
        'point_of_sale._assets_pos': [
            '@pos_pickup_voucher_v18_final/js/pos_pickup_button',
            'pos_pickup_voucher_v18_final/static/src/xml/pos_pickup_button.xml',
        ],
    },

    'installable': True,
}
