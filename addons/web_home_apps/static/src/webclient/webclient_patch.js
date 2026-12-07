import { usePlugin } from "@odoo/owl";
import { patch } from "@web/core/utils/patch";
import { MenuPlugin } from "@web/webclient/menus/menu_plugin";
import { WebClient } from "@web/webclient/webclient";
import { HOME_APPS_ACTION, HOME_APPS_TAG, resetCurrentApp } from "../home_apps/home_apps";

patch(WebClient.prototype, {
    setup() {
        super.setup();
        this.menuPlugin = usePlugin(MenuPlugin);
    },

    /**
     * Restoring the home screen from the URL selects the last visited app (from
     * the session storage): the home screen has none.
     *
     * @override
     */
    async loadRouterState() {
        await super.loadRouterState(...arguments);
        if (this.actionService.currentController?.action.tag === HOME_APPS_TAG) {
            resetCurrentApp(this.menuPlugin, this.env.bus);
        }
    },

    /**
     * Without any action to display, show the home screen instead of the first app.
     *
     * @override
     */
    _loadDefaultApp() {
        return this.actionService.doAction(HOME_APPS_ACTION, { clearBreadcrumbs: true });
    },
});
