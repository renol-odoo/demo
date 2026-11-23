from odoo import api, fields, models
from odoo.exceptions import AccessError, UserError


class CampusEquipmentLoan(models.Model):
    _name = 'campus.equipment.loan'
    _description = "Equipment Loan Request"
    _order = 'date_from desc, id desc'

    equipment_id = fields.Many2one('campus.equipment', string="Equipment", required=True)
    requester_id = fields.Many2one(
        'res.users', string="Requested by", required=True,
        default=lambda self: self.env.user,
    )
    date_from = fields.Date(string="From", required=True, default=fields.Date.context_today)
    date_to = fields.Date(string="To", required=True)
    reason = fields.Text()
    state = fields.Selection(
        [
            ('requested', "Requested"),
            ('approved', "Approved"),
            ('refused', "Refused"),
            ('returned', "Returned"),
        ],
        default='requested',
        required=True,
    )

    _check_dates = models.Constraint(
        'CHECK(date_to >= date_from)',
        "The end date of a loan cannot be before its start date.",
    )

    @api.depends('equipment_id', 'requester_id')
    def _compute_display_name(self):
        for loan in self:
            loan.display_name = f"{loan.equipment_id.name or ''} - {loan.requester_id.name or ''}"

    def _check_is_lab_manager(self):
        if not self.env.user.has_group('campus_equipment.group_manager'):
            raise AccessError(self.env._("Only Lab Managers can review loan requests."))

    def action_approve(self):
        self._check_is_lab_manager()
        if any(loan.state != 'requested' for loan in self):
            raise UserError(self.env._("Only pending requests can be approved."))
        if any(not loan.equipment_id.is_available for loan in self):
            raise UserError(self.env._("This equipment is already lent to someone else."))
        self.state = 'approved'

    def action_refuse(self):
        self._check_is_lab_manager()
        self.state = 'refused'

    def action_return(self):
        self._check_is_lab_manager()
        self.state = 'returned'
