
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError

class PosOrder(models.Model):
    _inherit = 'pos.order'

    delivery_voucher_id = fields.Many2one('pos.delivery.voucher', string='Comprobante de Entrega')

    @api.model
    def _process_order(self, order, draft, existing_order):
        res = super()._process_order(order, draft, existing_order)
        pos_order = self.search([('pos_reference', '=', order['data']['name'])], limit=1)
        is_pickup = order['data'].get('is_pickup')
        warehouse_id = order['data'].get('pickup_warehouse_id')
        promise_date = order['data'].get('promise_date')
        if pos_order and is_pickup and warehouse_id:
            wh = self.env['stock.warehouse'].browse(warehouse_id)
            if not wh:
                raise UserError(_('Sucursal/bodega inválida.'))
            voucher_vals = {
                'pos_order_id': pos_order.id,
                'partner_id': pos_order.partner_id.id,
                'warehouse_id': wh.id,
                'promise_date': promise_date,
                'state': 'issued',
                'line_ids': [(0, 0, {
                    'product_id': l.product_id.id,
                    'name': l.full_product_name or l.product_id.display_name,
                    'qty': l.qty,
                    'uom_id': l.product_uom_id.id,
                }) for l in pos_order.lines],
            }
            voucher = self.env['pos.delivery.voucher'].create(voucher_vals)
            pos_order.delivery_voucher_id = voucher.id
            picking_type = wh.out_type_id
            if not picking_type:
                raise UserError(_('No se encontró un tipo de operación de salida para %s') % wh.display_name)
            picking_vals = {
                'picking_type_id': picking_type.id,
                'location_id': picking_type.default_location_src_id.id,
                'location_dest_id': self.env.ref('stock.stock_location_customers').id,
                'partner_id': pos_order.partner_id.id,
                'origin': voucher.name,
            }
            picking = self.env['stock.picking'].create(picking_vals)
            for line in pos_order.lines:
                if line.product_id.type not in ('product', 'consu'):
                    continue
                self.env['stock.move'].create({
                    'name': line.product_id.display_name,
                    'product_id': line.product_id.id,
                    'product_uom_qty': line.qty,
                    'product_uom': line.product_uom_id.id,
                    'picking_id': picking.id,
                    'location_id': picking.location_id.id,
                    'location_dest_id': picking.location_dest_id.id,
                })
            picking.action_confirm()
            try:
                picking.action_assign()
            except Exception:
                pass
            voucher.picking_id = picking.id
        return res
