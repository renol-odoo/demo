import { Component, useProps } from "@odoo/owl";
import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

/** Under this number of available seats, the event is considered "almost full". */
export const FEW_SEATS_LEFT = 5;

/**
 * Displays the number of available seats of an event as a colored badge:
 *   - green  : "12 seats available"
 *   - orange : "Only 3 seats left!"
 *   - red    : "Sold out"
 */
export class SeatsBadgeField extends Component {
    static template = "campus_event.SeatsBadgeField";
    props = useProps(standardFieldProps);

    setup() {
        const seats = this.props.record.data[this.props.name];
        if (seats <= 0) {
            this.badge = { label: _t("Sold out"), color: "danger" };
        } else if (seats <= FEW_SEATS_LEFT) {
            this.badge = { label: _t("Only %s seats left!", seats), color: "warning" };
        } else {
            this.badge = { label: _t("%s seats available", seats), color: "success" };
        }
    }
}

export const seatsBadgeField = {
    component: SeatsBadgeField,
    displayName: _t("Seats Badge"),
    supportedTypes: ["integer"],
};

registry.category("fields").add("seats_badge", seatsBadgeField);
