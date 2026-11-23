import { expect, test } from "@odoo/hoot";
import { queryAllTexts } from "@odoo/hoot-dom";
import {
    defineModels,
    defineWebModels,
    fields,
    models,
    mountView,
} from "@web/../tests/web_test_helpers";

class CampusEvent extends models.Model {
    _name = "campus.event";

    name = fields.Char();
    seats_max = fields.Integer();
    seats_reserved = fields.Integer();
    seats_available = fields.Integer();

    _records = [
        { id: 1, name: "Hackathon", seats_max: 40, seats_reserved: 12, seats_available: 28 },
        { id: 2, name: "Job Fair", seats_max: 200, seats_reserved: 200, seats_available: 0 },
        { id: 3, name: "OWL Workshop", seats_max: 20, seats_reserved: 17, seats_available: 3 },
    ];
}

defineWebModels();
defineModels([CampusEvent]);

test("seats badge in list view", async () => {
    await mountView({
        resModel: "campus.event",
        type: "list",
        arch: `
            <list>
                <field name="name"/>
                <field name="seats_available" widget="seats_badge"/>
            </list>`,
    });

    expect(queryAllTexts(".o_seats_badge")).toEqual([
        "28 seats available",
        "Sold out",
        "Only 3 seats left!",
    ]);
    expect(".o_seats_badge.text-bg-success").toHaveCount(1);
    expect(".o_seats_badge.text-bg-danger").toHaveCount(1);
    expect(".o_seats_badge.text-bg-warning").toHaveCount(1);
});
