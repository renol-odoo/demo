from odoo import api, fields, models


class CampusEquipment(models.Model):
    _name = 'campus.equipment'
    _description = "Lab Equipment"
    _order = 'name'

    name = fields.Char(required=True)
    category = fields.Selection(
        [
            ('laptop', "Laptop"),
            ('camera', "Camera"),
            ('microcontroller', "Microcontroller"),
            ('vr_headset', "VR Headset"),
            ('other', "Other"),
        ],
        required=True,
        default='other',
    )
    serial_number = fields.Char()
    description = fields.Text()
    active = fields.Boolean(default=True)
    loan_ids = fields.One2many('campus.equipment.loan', 'equipment_id', string="Loans")
    is_available = fields.Boolean(compute='_compute_is_available', string="Available")

    _serial_number_unique = models.Constraint(
        'UNIQUE(serial_number)',
        "Two pieces of equipment cannot have the same serial number.",
    )

    @api.depends('loan_ids.state')
    def _compute_is_available(self):
        for equipment in self:
            equipment.is_available = not any(
                loan.state == 'approved' for loan in equipment.sudo().loan_ids
            )
