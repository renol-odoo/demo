// JavaScript tests of the campus_event module, written with HOOT, the test
// framework of Odoo. They run in a browser, against a FAKE server: the models
// and records are defined below in JavaScript, no database is involved.
//
// How to run them:
// * in your browser (easiest to debug): http://localhost:8069/web/tests?debug=assets
//   then filter on "@campus_event";
// * from the command line (needs Chrome/Chromium):
//     ./odoo-bin --addons-path addons,../demo/addons -d demo \
//                --test-tags /campus_event --stop-after-init
//
// Many examples of field widget tests: addons/web/static/tests/views/fields/
import { expect, test } from "@odoo/hoot";
import { queryAllTexts } from "@odoo/hoot-dom";
import {
    contains,
    defineModels,
    defineWebModels,
    fields,
    models,
    mountView,
    pagerNext,
} from "@web/../tests/web_test_helpers";

// A fake "campus.event" model, with only the fields the tests need, and its
// records (_records). The fake server answers the requests of the views with them.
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

    _onChanges = {
        seats_reserved(record) {
            record.seats_available = record.seats_max - record.seats_reserved;
        },
    };
}

// register the models in the fake server: the standard ones (users, partners...)
// and ours
defineWebModels();
defineModels([CampusEvent]);

test("seats badge in list view", async () => {
    // mountView: displays a real view (list, form...) with the arch below
    await mountView({
        resModel: "campus.event",
        type: "list",
        arch: `
            <list>
                <field name="name"/>
                <field name="seats_available" widget="seats_badge"/>
            </list>`,
    });

    // expect(...): the checks. Strings are CSS selectors on the page.
    // Other useful helpers from web_test_helpers: contains(selector).click() /
    // .edit("value") to interact like a user, pagerNext() for the form pager
    // (give mountView the ids to browse: resIds: [1, 2, 3])...
    expect(queryAllTexts(".o_seats_badge")).toEqual([
        "28 seats available",
        "Sold out",
        "Only 3 seats left!",
    ]);
    expect(".o_seats_badge.text-bg-success").toHaveCount(1);
    expect(".o_seats_badge.text-bg-danger").toHaveCount(1);
    expect(".o_seats_badge.text-bg-warning").toHaveCount(1);
});
