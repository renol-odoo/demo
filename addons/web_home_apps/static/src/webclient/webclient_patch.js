import { patch } from "@web/core/utils/patch";
import { WebClient } from "@web/webclient/webclient";
import { HOME_APPS_ACTION } from "../home_apps/home_apps";

patch(WebClient.prototype, {
    /**
     * Without any action to display, show the home screen instead of the first app.
     *
     * @override
     */
    _loadDefaultApp() {
        return this.actionService.doAction(HOME_APPS_ACTION, { clearBreadcrumbs: true });
    },
});
