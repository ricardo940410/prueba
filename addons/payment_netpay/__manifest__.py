# -*- coding: utf-8 -*-
{
    'name': 'NetPay Payment Provider',
    'summary': 'NetPay Smart API (TPV) + múltiples terminales + logos kanban/checkout (Odoo 18)',
    'version': '18.0.2.0.6',
    'category': 'Accounting/Payment Acquirers',
    'license': 'LGPL-3',
    'author': 'Luis Ricardo De la Cruz & M365 Copilot',
    'depends': ['payment', 'website'],
    'data': [
        'security/ir.model.access.csv',
        'data/payment_provider_data.xml',
        'data/payment_provider_images.xml',
        'views/payment_provider_views.xml',
        'views/netpay_terminal_views.xml',
    ],
    # 'post_init_hook': 'post_init_hook',
    'installable': True,
    'application': False,
}
