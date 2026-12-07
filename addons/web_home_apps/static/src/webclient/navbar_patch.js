import { patch } from "@web/core/utils/patch";
import { NavBar } from "@web/webclient/navbar/navbar";
import { HOME_APPS_ACTION, isHomeAppsDisplayed } from "../home_apps/home_apps";

patch(NavBar.prototype, {
    /**
     * No current app on the home screen: hide its name and its menus.
     *
     * @override
     */
    get currentApp() {
        return isHomeAppsDisplayed() ? null : super.currentApp;
    },

    get homeAppsHref() {
        const mode = this.debugMode.toString();
        return mode ? `/odoo/home?debug=${mode}` : "/odoo/home";
    },

    /**
     * @param {MouseEvent} [ev]
     */
    openHomeApps(ev) {
        if (ev && (ev.ctrlKey || ev.metaKey || ev.shiftKey)) {
            return;
        }
        ev?.preventDefault();
        this._closeAppMenuSidebar();
        return this.actionService.doAction(HOME_APPS_ACTION, { clearBreadcrumbs: true });
    },

    /**
     * The "All Apps" button of the mobile sidebar opens the home screen.
     *
     * @override
     */
    onAllAppsBtnClick() {
        return this.openHomeApps();
    },
});
