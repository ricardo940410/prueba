# -*- coding: utf-8 -*-
from odoo import api, fields, models

class PaymentProviderTerminal(models.Model):
    _name = 'payment.provider.terminal'
    _description = 'NetPay Smart Terminal'
    _order = 'sequence, id'

    provider_id = fields.Many2one('payment.provider', required=True, ondelete='cascade', index=True)
    name = fields.Char(required=True)
    serial_number = fields.Char(string='Serial Number (S/N)', required=True)
    store_id = fields.Char(string='Store ID', required=True)
    website_id = fields.Many2one('website', string='Website (opcional)')
    is_default = fields.Boolean(string='Default')
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)

    env_mode = fields.Selection([
        ('sandbox', 'Sandbox'),
        ('prod', 'Producción')
    ], string='Entorno', default='sandbox', required=True)

    base_url = fields.Char(string='Base URL (override opcional)',
                           help='Si lo dejas vacío se usa el valor por defecto del entorno.')

    _sql_constraints = [
        ('uniq_provider_serial', 'unique(provider_id, serial_number)',
         'Ya existe una terminal con ese Serial Number para este proveedor.'),
    ]

    @api.constrains('is_default')
    def _check_only_one_default(self):
        for rec in self:
            if rec.is_default:
                others = self.search([
                    ('id', '!=', rec.id),
                    ('provider_id', '=', rec.provider_id.id),
                    ('is_default', '=', True)
                ], limit=1)
                if others:
                    others.is_default = False
