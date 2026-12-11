from datetime import date, timedelta

from psycopg2 import IntegrityError

from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, new_test_user, tagged
from odoo.tools import mute_logger


@tagged('post_install', '-at_install')
class TestCampusEquipmentLoan(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.student = new_test_user(cls.env, login='test_student', groups='campus_equipment.group_user')
        cls.lab_manager = new_test_user(cls.env, login='test_lab_manager', groups='campus_equipment.group_manager')
        cls.raspberry = cls.env['campus.equipment'].create({
            'name': "Raspberry Pi (test)",
            'category': 'microcontroller',
        })

    def _create_loan(self, requester, **values):
        return self.env['campus.equipment.loan'].sudo().create({
            'equipment_id': self.raspberry.id,
            'requester_id': requester.id,
            'date_from': date.today(),
            'date_to': date.today() + timedelta(days=7),
            **values,
        })

    def test_student_sees_only_own_requests(self):
        own_loan = self._create_loan(self.student)
        other_student = new_test_user(self.env, login='test_other_student', groups='campus_equipment.group_user')
        other_loan = self._create_loan(other_student)

        visible = self.env['campus.equipment.loan'].with_user(self.student).search([])

        self.assertIn(own_loan, visible)
        self.assertNotIn(other_loan, visible)

    def test_lab_manager_sees_all_requests(self):
        student_loan = self._create_loan(self.student)
        manager_loan = self._create_loan(self.lab_manager)

        visible = self.env['campus.equipment.loan'].with_user(self.lab_manager).search([])

        self.assertIn(student_loan, visible)
        self.assertIn(manager_loan, visible)

    def test_student_can_request_a_loan(self):
        self.raspberry.with_user(self.student).action_request_loan()

        loan = self.env['campus.equipment.loan'].with_user(self.student).search([('equipment_id', '=', self.raspberry.id)])
        self.assertEqual(len(loan), 1)
        self.assertEqual(loan.requester_id, self.student)
        self.assertEqual(loan.state, 'requested')

    def test_student_cannot_delete_request(self):
        loan = self._create_loan(self.student)
        with self.assertRaises(AccessError):
            loan.with_user(self.student).unlink()

    def test_student_cannot_edit_equipment(self):
        with self.assertRaises(AccessError):
            self.raspberry.with_user(self.student).write({'name': "Hacked"})

    def test_student_cannot_approve_request(self):
        loan = self._create_loan(self.student)
        with self.assertRaises(AccessError):
            loan.with_user(self.student).action_approve()
        self.assertEqual(loan.state, 'requested')

    def test_approved_loan_makes_equipment_unavailable(self):
        loan = self._create_loan(self.lab_manager)
        self.assertTrue(self.raspberry.is_available)

        loan.with_user(self.lab_manager).action_approve()

        self.assertEqual(loan.state, 'approved')
        self.assertFalse(self.raspberry.is_available)

    @mute_logger('odoo.sql_db')
    def test_end_date_before_start_date(self):
        with self.assertRaises(IntegrityError):
            self._create_loan(self.student, date_to=date.today() - timedelta(days=1))
