from datetime import date, timedelta

from odoo.tests import Form, TransactionCase


class TestCampusLibraryDueDate(TransactionCase):
    """ Ticket W-101: the due date must follow the member and the member type. """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.book = cls.env['campus.library.book'].create({'name': "Test Book"})
        cls.student = cls.env['campus.library.member'].create({
            'name': "Test Student", 'member_type': 'student',
        })
        cls.staff = cls.env['campus.library.member'].create({
            'name': "Test Staff", 'member_type': 'staff',
        })
        cls.loan_date = date(2026, 1, 1)

    def _create_loan(self, member):
        return self.env['campus.library.loan'].create({
            'book_id': self.book.id,
            'member_id': member.id,
            'loan_date': self.loan_date,
        })

    def test_change_member_updates_due_date(self):
        loan = self._create_loan(self.student)
        self.assertEqual(loan.due_date, self.loan_date + timedelta(days=14))
        loan.member_id = self.staff
        self.assertEqual(loan.due_date, self.loan_date + timedelta(days=30))

    def test_change_member_type_updates_due_date(self):
        loan = self._create_loan(self.student)
        self.assertEqual(loan.due_date, self.loan_date + timedelta(days=14))
        self.student.member_type = 'staff'
        self.assertEqual(loan.due_date, self.loan_date + timedelta(days=30))

    def test_form_shows_due_date_of_selected_member(self):
        with Form(self.env['campus.library.loan']) as loan_form:
            loan_form.book_id = self.book
            loan_form.loan_date = self.loan_date
            loan_form.member_id = self.staff
            self.assertEqual(loan_form.due_date, self.loan_date + timedelta(days=30))
