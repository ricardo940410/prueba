
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _

class PosDeliveryVoucher(models.Model):
    _name = 'pos.delivery.voucher'
    _description = 'Comprobante de Entrega POS (Will Call)'
    _order = 'id desc'

    name = fields.Char('Folio', required=True, copy=False, readonly=True, default=lambda self: _('New'))
    pos_order_id = fields.Many2one('pos.order', string='Pedido POS', required=True, ondelete='cascade')
    partner_id = fields.Many2one('res.partner', string='Cliente')
    warehouse_id = fields.Many2one('stock.warehouse', string='Sucursal/Bodega de Entrega', required=True)
    picking_id = fields.Many2one('stock.picking', string='Entrega', readonly=True)
    promise_date = fields.Datetime('Fecha Compromiso')
    note = fields.Text('Notas')
    state = fields.Selection([
        ('draft', 'Borrador'),
        ('issued', 'Emitido'),
        ('picked', 'Entregado'),
        ('cancel', 'Cancelado'),
    ], default='draft', tracking=True)
    token = fields.Char('Token de verificación', readonly=True)

    line_ids = fields.One2many('pos.delivery.voucher.line', 'voucher_id', string='Líneas')

    @api.model
    def create(self, vals):
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('pos.delivery.voucher') or _('New')
        vals.setdefault('token', self.env['ir.sequence'].next_by_code('pos.delivery.voucher.token'))
        return super().create(vals)

    def action_print(self):
        self.ensure_one()
        return self.env.ref('pos_pickup_voucher_v18_final.action_report_pos_delivery_voucher').report_action(self)

    def action_mark_picked(self):
        for rec in self:
            if rec.state == 'picked':
                continue
            if rec.picking_id and rec.picking_id.state not in ('done', 'cancel'):
                rec.picking_id.action_confirm()
                rec.picking_id.action_assign()
                for ml in rec.picking_id.move_line_ids:
                    if not ml.qty_done:
                        ml.qty_done = ml.product_uom_qty
                rec.picking_id.button_validate()
            rec.state = 'picked'

class PosDeliveryVoucherLine(models.Model):
    _name = 'pos.delivery.voucher.line'
    _description = 'Línea de Comprobante de Entrega POS'

    voucher_id = fields.Many2one('pos.delivery.voucher', required=True, ondelete='cascade')
    product_id = fields.Many2one('product.product', string='Producto', required=True)
    name = fields.Char('Descripción')
    qty = fields.Float('Cantidad', digits='Product Unit of Measure', required=True)
    uom_id = fields.Many2one('uom.uom', string='UdM')
