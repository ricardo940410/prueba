from odoo import fields, models


class HelpdeskTicketOffice(models.Model):
    _name = "helpdesk.ticket.office"
    _description = "Helpdesk Ticket Office"
    _order = "sequence, name"

    sequence = fields.Integer(default=10)
    name = fields.Char(
        required=True,
        translate=True
    )
    address = fields.Text(
        string="Address",
        translate=True
    )
    phone = fields.Char(
        string="Phone",
        translate=True
    )
    active = fields.Boolean(default=True)
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Company",
        default=lambda self: self.env.company,
    )