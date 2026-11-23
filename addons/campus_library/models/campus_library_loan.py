from datetime import timedelta

from odoo import api, fields, models

# Number of days a member can keep a book, depending on the member type
LOAN_DURATION = {
    'student': 14,
    'staff': 30,
}


class CampusLibraryLoan(models.Model):
    _name = 'campus.library.loan'
    _description = "Book Loan"
    _order = 'loan_date desc, id desc'

    book_id = fields.Many2one('campus.library.book', string="Book", required=True)
    member_id = fields.Many2one('campus.library.member', string="Member", required=True)
    loan_date = fields.Date(required=True, default=fields.Date.context_today)
    due_date = fields.Date(compute='_compute_due_date', store=True)
    return_date = fields.Date()
    is_late = fields.Boolean(compute='_compute_is_late', search='_search_is_late', string="Late")

    @api.depends('book_id', 'member_id')
    def _compute_display_name(self):
        for loan in self:
            loan.display_name = f"{loan.book_id.name or ''} ({loan.member_id.name or ''})"

    @api.depends('loan_date')
    def _compute_due_date(self):
        for loan in self:
            duration = LOAN_DURATION.get(loan.member_id.member_type, LOAN_DURATION['student'])
            loan.due_date = loan.loan_date and loan.loan_date + timedelta(days=duration)

    @api.depends('due_date', 'return_date')
    def _compute_is_late(self):
        today = fields.Date.context_today(self)
        for loan in self:
            loan.is_late = not loan.return_date and loan.due_date and loan.due_date < today

    def _search_is_late(self, operator, value):
        if operator != 'in':
            return NotImplemented
        today = fields.Date.context_today(self)
        return [('return_date', '=', False), ('due_date', '<', today)]

    def action_return(self):
        self.return_date = fields.Date.context_today(self)
