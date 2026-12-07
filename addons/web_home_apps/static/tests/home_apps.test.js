// JavaScript tests of the web_home_apps module (HOOT, fake server).
// Run them in a browser: http://localhost:8069/web/tests?debug=assets, filter on "@web_home_apps".
import { expect, test } from "@odoo/hoot";
import { press, queryAllTexts, waitFor } from "@odoo/hoot-dom";
import { animationFrame } from "@odoo/hoot-mock";
import { Component, useProps, xml } from "@odoo/owl";
import {
    contains,
    defineActions,
    defineMenus,
    getService,
    mountWithCleanup,
} from "@web/../tests/web_test_helpers";
import { registry } from "@web/core/registry";
import { standardActionServiceProps } from "@web/webclient/actions/action_plugin";
import { WebClient } from "@web/webclient/webclient";

class AppAction extends Component {
    static template = xml`<div class="o_test_app_action" t-out="this.props.action.name"/>`;
    props = useProps({ ...standardActionServiceProps });
}
registry.category("actions").add("test_app_action", AppAction);

defineActions([
    {
        id: 1,
        xml_id: "web_home_apps.action_home_apps",
        name: "Home",
        tag: "web_home_apps.home",
        type: "ir.actions.client",
        path: "home",
    },
    { id: 101, name: "Discuss", tag: "test_app_action", type: "ir.actions.client" },
    { id: 102, name: "Contacts", tag: "test_app_action", type: "ir.actions.client" },
    { id: 103, name: "Calendar", tag: "test_app_action", type: "ir.actions.client" },
]);

defineMenus([
    { id: 11, name: "Discuss", appID: 11, actionID: 101, webIcon: "oi-chat,#fff,#714B67" },
    { id: 12, name: "Contacts", appID: 12, actionID: 102 },
    { id: 13, name: "Calendar", appID: 13, actionID: 103 },
], { mode: "replace" });

test.tags("desktop");
test("home screen is displayed by default with all the apps", async () => {
    await mountWithCleanup(WebClient);
    await waitFor(".o_home_apps");
    expect(".o_home_apps").toHaveCount(1);
    expect(queryAllTexts(".o_home_apps_item .o_caption")).toEqual([
        "Discuss",
        "Contacts",
        "Calendar",
    ]);
    expect(".o_home_apps_item:first").toHaveAttribute("href", "/odoo/action-101");
    expect(".o_main_navbar .o_menu_brand").toHaveCount(0);
    expect(".o_navbar_apps_menu .o_home_apps_toggle").not.toBeVisible();
});

test.tags("desktop");
test("search filters the apps, Enter opens the first one", async () => {
    await mountWithCleanup(WebClient);
    await waitFor(".o_home_apps");
    await contains(".o_home_apps_search input").edit("cont", { confirm: false });
    expect(queryAllTexts(".o_home_apps_item .o_caption")).toEqual(["Contacts"]);
    await press("Enter");
    await waitFor(".o_test_app_action");
    expect(".o_home_apps").toHaveCount(0);
    expect(".o_test_app_action").toHaveText("Contacts");
    expect(".o_main_navbar .o_menu_brand").toHaveText("Contacts");
});

test.tags("desktop");
test("open an app, then come back with the navbar button", async () => {
    await mountWithCleanup(WebClient);
    await waitFor(".o_home_apps");
    await contains(".o_home_apps_item:contains(Calendar)").click();
    await waitFor(".o_test_app_action");
    expect(".o_test_app_action").toHaveText("Calendar");
    expect(".o_main_navbar .o_menu_brand").toHaveText("Calendar");
    expect(".o_navbar_apps_menu .o_home_apps_toggle").toBeVisible();

    await contains(".o_navbar_apps_menu .o_home_apps_toggle").click();
    await waitFor(".o_home_apps");
    await animationFrame();
    expect(".o_test_app_action").toHaveCount(0);
    expect(".o_main_navbar .o_menu_brand").toHaveCount(0);
    expect(".o_navbar_apps_menu .o_home_apps_toggle").not.toBeVisible();
    expect(getService("menu").getCurrentApp()).toBe(null);
});
