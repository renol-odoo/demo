from odoo import api, fields, models


class CampusLibraryBook(models.Model):
    _name = 'campus.library.book'
    _description = "Library Book"
    _order = 'name'

    name = fields.Char(string="Title", required=True)
    author = fields.Char()
    isbn = fields.Char(string="ISBN")
    loan_ids = fields.One2many('campus.library.loan', 'book_id', string="Loans")
    is_available = fields.Boolean(compute='_compute_is_available', string="Available")

    _isbn_unique = models.Constraint('UNIQUE(isbn)', "A book with this ISBN already exists.")

    @api.depends('loan_ids.return_date')
    def _compute_is_available(self):
        for book in self:
            book.is_available = all(loan.return_date for loan in book.loan_ids)
