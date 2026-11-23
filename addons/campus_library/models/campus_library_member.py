from odoo import api, fields, models


class CampusLibraryMember(models.Model):
    _name = 'campus.library.member'
    _description = "Library Member"
    _order = 'name'

    name = fields.Char(required=True)
    email = fields.Char()
    member_type = fields.Selection(
        [('student', "Student"), ('staff', "Staff")],
        string="Type", required=True, default='student',
    )
    loan_ids = fields.One2many('campus.library.loan', 'member_id', string="Loans")
    loan_count = fields.Integer(compute='_compute_loan_count')

    @api.depends('loan_ids')
    def _compute_loan_count(self):
        for member in self:
            member.loan_count = len(member.loan_ids)
