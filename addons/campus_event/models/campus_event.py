from odoo import api, fields, models
from odoo.exceptions import ValidationError


class CampusEvent(models.Model):
    _name = 'campus.event'
    _description = "Campus Event"
    _order = 'date_begin, id'

    name = fields.Char(required=True)
    date_begin = fields.Datetime(string="Date", required=True)
    location = fields.Char()
    organizer_id = fields.Many2one('res.users', string="Organizer", default=lambda self: self.env.user)
    description = fields.Html()
    seats_max = fields.Integer(string="Capacity", default=50)
    seats_reserved = fields.Integer(string="Reserved Seats")
    seats_available = fields.Integer(string="Available Seats", compute='_compute_seats_available')

    @api.depends('seats_max', 'seats_reserved')
    def _compute_seats_available(self):
        for event in self:
            event.seats_available = event.seats_max - event.seats_reserved

    @api.constrains('seats_max', 'seats_reserved')
    def _check_seats(self):
        for event in self:
            if event.seats_reserved < 0 or event.seats_max < 0:
                raise ValidationError(self.env._("The number of seats cannot be negative."))
            if event.seats_reserved > event.seats_max:
                raise ValidationError(self.env._(
                    "Event '%(event)s' only has %(seats)s seats.",
                    event=event.name, seats=event.seats_max,
                ))
