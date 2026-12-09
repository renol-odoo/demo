from datetime import timedelta

from odoo import api, fields, models
from odoo.tools import format_date

# Number of days a member can keep a book, depending on the member type
LOAN_DURATION = {
    'student': 14,
    'staff': 30,
}


class CampusLibraryLoan(models.Model):
    """ A loan: a book lent to a library member. The ORM maps this class to the
    PostgreSQL table "campus_library_loan", and each field below to a column
    (except the non-stored computed fields).
    """
    _name = 'campus.library.loan'           # technical name of the model
    _description = "Book Loan"              # human name, shown in error messages
    _order = 'loan_date desc, id desc'      # default sort order of search()

    # Many2one = a link to one record of another model (column "book_id" holds its id)
    book_id = fields.Many2one('campus.library.book', string="Book", required=True)
    member_id = fields.Many2one('campus.library.member', string="Member", required=True)
    loan_date = fields.Date(required=True, default=fields.Date.context_today)

    # Computed fields: their value is set by the method given in compute=...
    # * store=True: the value is saved in the database (so it can be searched,
    #   sorted and grouped by), and the ORM recomputes it when the fields listed
    #   in the method's @api.depends(...) change;
    # * not stored (default): computed each time it is read, never saved.
    due_date = fields.Date(compute='_compute_due_date', store=True)
    return_date = fields.Date()
    # search=...: a non-stored field cannot be searched in SQL, so this method
    # translates a search on it (e.g. the "Late" filter) into a domain on stored fields
    is_late = fields.Boolean(compute='_compute_is_late', search='_search_is_late', string="Late")
    availability_warning = fields.Char(compute='_compute_availability_warning')

    @api.depends('book_id', 'member_id')
    def _compute_display_name(self):
        """ The name shown for a loan everywhere in the UI (breadcrumbs, links...). """
        for loan in self:
            if not loan.book_id or not loan.member_id:
                loan.display_name = "New Loan"
            else:
                loan.display_name = f"{loan.book_id.name or ''} ({loan.member_id.name or ''})"

    # fix : ajouter 'member_id.member_type'
    @api.depends('loan_date', 'member_id.member_type')
    def _compute_due_date(self):
        """ Due date = loan date + loan duration of the member (spec § 3.1). """
        # compute methods receive several records at once ("self" is a recordset):
        # always loop on them, and assign the field on each record
        for loan in self:
            duration = LOAN_DURATION.get(loan.member_id.member_type, LOAN_DURATION['student'])
            loan.due_date = loan.loan_date and loan.loan_date + timedelta(days=duration)

    @api.depends('due_date', 'return_date')
    def _compute_is_late(self):
        """ Late = not returned yet, and the due date is in the past (spec § 3.2). """
        today = fields.Date.context_today(self)
        for loan in self:
            loan.is_late = not loan.return_date and loan.due_date and loan.due_date < today

    @api.depends('book_id', 'loan_date', 'due_date', 'return_date')
    def _compute_availability_warning(self):
        """ Warn (without blocking) when the book is already lent to someone
        else during the period of this loan. A loan occupies the book from its
        loan date until its return date or, if not returned yet, until its due
        date. A late loan (not returned, due date passed) still occupies the
        book today, as the book is not back yet.
        """
        today = fields.Date.context_today(self)
        for loan in self:
            end_date = loan.return_date or loan.due_date
            if not (loan.book_id and loan.loan_date and end_date):
                loan.availability_warning = False
                continue
            if loan.loan_date <= today:
                # starts now or in the past: any book not returned yet is missing
                not_returned_overlap = [('return_date', '=', False)]
            else:
                not_returned_overlap = ['&', ('return_date', '=', False), ('due_date', '>', loan.loan_date)]
            others = self.search([
                ('book_id', '=', loan.book_id.id),
                ('id', '!=', loan._origin.id),
                ('loan_date', '<', end_date),
                '|', ('return_date', '>', loan.loan_date), *not_returned_overlap,
            ])
            if not others:
                loan.availability_warning = False
                continue
            periods = [
                self.env._(
                    "%(member)s (%(start)s - %(end)s)",
                    member=other.member_id.name,
                    start=format_date(self.env, other.loan_date),
                    end=format_date(self.env, other.return_date or other.due_date),
                )
                for other in others
            ]
            loan.availability_warning = self.env._(
                "This book is not available for this period. It is lent to %(periods)s.",
                periods=", ".join(periods),
            )

    def _search_is_late(self, operator, value):
        """ Called by search([('is_late', ...)]), e.g. by the "Late" filter.
        Returns an equivalent domain on stored fields, that the ORM turns into SQL.
        Odoo normalizes the domain first, so only the "in" operator is expected
        (e.g. ('is_late', '=', True) becomes ('is_late', 'in', [True])).
        """
        if operator != 'in':
            return NotImplemented
        today = fields.Date.context_today(self)
        return [('return_date', '=', False), ('due_date', '<', today)]

    def action_return(self):
        """ Called by the "Book Returned" button of the form (type="object"). """
        self.return_date = fields.Date.context_today(self)
