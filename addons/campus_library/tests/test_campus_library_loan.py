from datetime import date

from odoo.tests import Form, TransactionCase, freeze_time, tagged

# How to run these tests (from the odoo/ folder):
#   ./odoo-bin --addons-path=addons,../demo/addons -d demo \
#              --test-tags=/campus_library --stop-after-init
# Add "-u campus_library" if you changed Python fields, XML or CSV files.


# post_install: run the tests once all the modules are installed (not during the
# installation of this module), so that the database is in its final state.
@tagged('post_install', '-at_install')
class TestCampusLibraryLoan(TransactionCase):
    """ TransactionCase: each test runs in a transaction that is rolled back at
    the end, so the tests are independent and leave the database untouched.
    Each test method must start with "test_".

    Useful tools from odoo.tests:
    * freeze_time('2026-11-20'): makes "today" a fixed date;
    * Form(record or model): simulates the form view of the web client, with
      its live updates (computed fields, onchanges), then .save();
    * self.assertEqual / assertTrue / assertIn / assertRaises...: the checks.
    """

    @classmethod
    def setUpClass(cls):
        """ Runs once, before all the tests of the class: create the shared data. """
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

    def test_due_date_member_change(self):
        """ Changing the member of a loan updates its due date. """
        loan = self.env['campus.library.loan'].create({
            'book_id': self.book.id,
            'member_id': self.student.id,
            'loan_date': date(2026, 11, 2),
        })
        self.assertEqual(loan.due_date, date(2026, 11, 16))

        loan.member_id = self.teacher
        self.assertEqual(loan.due_date, date(2026, 12, 2))

        loan.member_id = self.student
        self.assertEqual(loan.due_date, date(2026, 11, 16))

    def test_due_date_member_change_in_form(self):
        """ The due date is updated live in the form, before saving. """
        with Form(self.env['campus.library.loan']) as form:
            form.book_id = self.book
            form.loan_date = date(2026, 11, 2)
            form.member_id = self.student
            self.assertEqual(form.due_date, date(2026, 11, 16))
            form.member_id = self.teacher
            self.assertEqual(form.due_date, date(2026, 12, 2))

    def test_due_date_member_type_change(self):
        """ Changing the type of a member updates the due date of their loans. """
        loan = self.env['campus.library.loan'].create({
            'book_id': self.book.id,
            'member_id': self.student.id,
            'loan_date': date(2026, 11, 2),
        })
        self.assertEqual(loan.due_date, date(2026, 11, 16))

        self.student.member_type = 'staff'
        self.assertEqual(loan.due_date, date(2026, 12, 2))

        self.student.member_type = 'student'
        self.assertEqual(loan.due_date, date(2026, 11, 16))

    @freeze_time('2026-11-20')  # "today" is 2026-11-20 during this test
    def test_late_loans(self):
        loan = self.env['campus.library.loan'].create({
            'book_id': self.book.id,
            'member_id': self.student.id,
            'loan_date': date(2026, 11, 2),
        })
        self.assertTrue(loan.is_late)
        # what the "Late" filter does: it calls _search_is_late()
        self.assertIn(loan, self.env['campus.library.loan'].search([('is_late', '=', True)]))
        self.assertFalse(self.book.is_available)

        loan.action_return()

        self.assertFalse(loan.is_late)
        self.assertTrue(self.book.is_available)

    def test_availability_warning(self):
        Loan = self.env['campus.library.loan']
        ongoing = Loan.create({
            'book_id': self.book.id,
            'member_id': self.student.id,
            'loan_date': date(2026, 11, 2),
        })
        self.assertFalse(ongoing.availability_warning, "A loan does not conflict with itself")

        # Loan.new(): an in-memory record, never saved in the database, like a
        # record being edited in a form. Its computed fields are computed live.
        # The book is not returned yet: a new loan of the same book overlaps.
        new_loan = Loan.new({'book_id': self.book.id, 'member_id': self.teacher.id, 'loan_date': date(2026, 11, 10)})
        self.assertIn("Student", new_loan.availability_warning)

        # another book is available
        other_book = self.env['campus.library.book'].create({'name': "Refactoring"})
        new_loan.book_id = other_book
        self.assertFalse(new_loan.availability_warning)

        # the book was returned before the new loan starts: no conflict
        ongoing.return_date = date(2026, 11, 8)
        new_loan.book_id = self.book
        self.assertFalse(new_loan.availability_warning)

        # ... but a loan before the return date overlaps
        new_loan.loan_date = date(2026, 11, 5)
        self.assertIn("Student", new_loan.availability_warning)
