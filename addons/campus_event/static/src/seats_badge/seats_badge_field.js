import { Component, useProps } from "@odoo/owl";
import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

export const FEW_SEATS_LEFT = 5;

/**
 * Displays the number of available seats of an event as a colored badge:
 *   - green  : "12 seats available"
 *   - orange : "Only 3 seats left!"
 *   - red    : "Sold out"
 *
 * This is a FIELD WIDGET: an OWL component that displays one field of a record
 * in a view. It is used in the XML views with
 *     <field name="seats_available" widget="seats_badge"/>
 *
 * An OWL component = a JavaScript class (state + logic) + a QWeb template (the
 * HTML, see seats_badge_field.xml). When the data the component uses changes,
 * OWL renders the template again and updates the page.
 *
 * Where to put the logic of a component? A few common options:
 *   - setup(): runs when the component is created (hooks, initial state...);
 *   - GETTERS: methods declared with "get", e.g.
 *         get total() { return this.price * this.quantity; }
 *     They are read like properties (this.total, also in the template), and
 *     their code runs each time they are read;
 *   - lifecycle hooks, registered in setup(): onWillStart, onMounted,
 *     onWillUpdateProps... (see the OWL documentation).
 * The standard field widgets are good examples, e.g. "formattedValue" and
 * "badgeClass" in addons/web/static/src/views/fields/badge/badge_field.js.
 */
export class SeatsBadgeField extends Component {
    static template = "campus_event.SeatsBadgeField";
    // the props are the inputs given by the parent component (here, the view).
    // standardFieldProps: the props every field widget receives:
    //   - record: the record displayed (record.data = its field values, by name)
    //   - name:   the name of the field the widget is used on
    //   - readonly, id...
    props = useProps(standardFieldProps);

    // setup() is called when the component is created (use it instead of the
    // constructor): it's where OWL components initialize themselves.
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

// The description of the widget for the views: which component to use, its name
// in the UI (developer mode), and the field types it can be used on.
export const seatsBadgeField = {
    component: SeatsBadgeField,
    displayName: _t("Seats Badge"),
    supportedTypes: ["integer"],
};

// The registry is how Odoo finds things by name: when a view contains
// widget="seats_badge", the view looks up "seats_badge" in the "fields" category.
// Standard widgets are registered the same way, e.g. "badge" in
// addons/web/static/src/views/fields/badge/badge_field.js.
registry.category("fields").add("seats_badge", seatsBadgeField);
