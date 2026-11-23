from datetime import date

from odoo.tests import TransactionCase, freeze_time, tagged


@tagged('post_install', '-at_install')
class TestCampusLibraryLoan(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.student = cls.env['campus.library.member'].create({'name': "Student", 'member_type': 'student'})
        cls.teacher = cls.env['campus.library.member'].create({'name': "Teacher", 'member_type': 'staff'})
        cls.book = cls.env['campus.library.book'].create({'name': "Clean Code"})

    def test_due_date_student(self):
        loan = self.env['campus.library.loan'].create({
            'book_id': self.book.id,
            'member_id': self.student.id,
            'loan_date': date(2026, 11, 2),
        })
        self.assertEqual(loan.due_date, date(2026, 11, 16))

    def test_due_date_staff(self):
        loan = self.env['campus.library.loan'].create({
            'book_id': self.book.id,
            'member_id': self.teacher.id,
            'loan_date': date(2026, 11, 2),
        })
        self.assertEqual(loan.due_date, date(2026, 12, 2))

    @freeze_time('2026-11-20')
    def test_late_loans(self):
        loan = self.env['campus.library.loan'].create({
            'book_id': self.book.id,
            'member_id': self.student.id,
            'loan_date': date(2026, 11, 2),
        })
        self.assertTrue(loan.is_late)
        self.assertIn(loan, self.env['campus.library.loan'].search([('is_late', '=', True)]))
        self.assertFalse(self.book.is_available)

        loan.action_return()

        self.assertFalse(loan.is_late)
        self.assertTrue(self.book.is_available)
