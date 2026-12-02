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
