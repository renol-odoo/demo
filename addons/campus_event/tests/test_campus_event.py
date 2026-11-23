from datetime import datetime

from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestCampusEvent(TransactionCase):

    def test_seats_available(self):
        event = self.env['campus.event'].create({
            'name': "Test event",
            'date_begin': datetime(2026, 12, 1, 18, 0),
            'seats_max': 30,
            'seats_reserved': 12,
        })
        self.assertEqual(event.seats_available, 18)

    def test_cannot_reserve_more_seats_than_capacity(self):
        with self.assertRaises(ValidationError):
            self.env['campus.event'].create({
                'name': "Test event",
                'date_begin': datetime(2026, 12, 1, 18, 0),
                'seats_max': 30,
                'seats_reserved': 31,
            })
