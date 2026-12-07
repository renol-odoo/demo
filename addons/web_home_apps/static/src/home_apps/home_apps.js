import {
    Component,
    onMounted,
    onWillUnmount,
    proxy,
    signal,
    useProps,
    usePlugin,
} from "@odoo/owl";
import { DebugModePlugin } from "@web/core/debug_mode_plugin";
import { registry } from "@web/core/registry";
import { useAutofocus, useService } from "@web/core/utils/hooks";
import { fuzzyLookup } from "@web/core/utils/search";
import { standardActionServiceProps } from "@web/webclient/actions/action_plugin";

export const HOME_APPS_ACTION = "web_home_apps.action_home_apps";
export const HOME_APPS_TAG = "web_home_apps.home";

/**
 * Whether the home screen is displayed. The home screen has no app: while it is
 * displayed, the navbar hides the name and the menus of the last visited app.
 */
export const isHomeAppsDisplayed = signal(false);

/**
 * Client action displaying all the installed apps (the root menus the user can
 * access) as a grid of icons, with a search bar.
 */
export class HomeApps extends Component {
    static template = "web_home_apps.HomeApps";
    props = useProps({ ...standardActionServiceProps });

    inputRef = signal.ref();
    debugMode = usePlugin(DebugModePlugin);

    setup() {
        this.ui = proxy(useService("ui"));
        this.state = proxy({ query: "", focusedIndex: null });
        useAutofocus({ ref: this.inputRef });
        // the "menu" service is a plugin in master, a service in 20.0: works with both
        this.menuService = useService("menu");
        const setDisplayed = (displayed) => {
            isHomeAppsDisplayed.set(displayed);
            this.env.bus.trigger("MENUS:APP-CHANGED"); // re-renders the navbar
        };
        onMounted(() => {
            sessionStorage.removeItem("menu_id");
            setDisplayed(true);
        });
        onWillUnmount(() => setDisplayed(false));
    }

    get apps() {
        return this.menuService.getApps().map((app) => {
            const [iconClass, iconColor, iconBackground] = (app.webIcon || "").split(",");
            return { ...app, iconClass, iconColor, iconBackground };
        });
    }

    get displayedApps() {
        const query = this.state.query.trim();
        return query ? fuzzyLookup(query, this.apps, (app) => app.name) : this.apps;
    }

    getAppHref(app) {
        const url = `/odoo/${app.actionPath || "action-" + app.actionID}`;
        const mode = this.debugMode.toString();
        return mode ? `${url}?debug=${mode}` : url;
    }

    getIconStyle(app) {
        return `color: ${app.iconColor || "inherit"}; background: ${app.iconBackground || "transparent"};`;
    }

    openApp(app) {
        if (app) {
            this.menuService.selectMenu(app);
        }
    }

    /**
     * Let the browser handle ctrl/cmd + click (open in a new tab).
     *
     * @param {MouseEvent} ev
     * @param {Object} app
     */
    onAppClick(ev, app) {
        if (ev.ctrlKey || ev.metaKey || ev.shiftKey || ev.button !== 0) {
            return;
        }
        ev.preventDefault();
        this.openApp(app);
    }

    onSearchInput(ev) {
        this.state.query = ev.target.value;
        this.state.focusedIndex = this.state.query.trim() ? 0 : null;
    }

    /**
     * Keyboard navigation in the grid: arrows move the selection, Enter opens
     * the selected app (or the first one), Escape clears the search.
     *
     * @param {KeyboardEvent} ev
     */
    onSearchKeydown(ev) {
        const apps = this.displayedApps;
        const count = apps.length;
        const current = this.state.focusedIndex;
        const perRow = this.getAppsPerRow();
        let next = current;
        switch (ev.key) {
            case "ArrowRight":
                next = current === null ? 0 : (current + 1) % count;
                break;
            case "ArrowLeft":
                next = current === null ? count - 1 : (current - 1 + count) % count;
                break;
            case "ArrowDown":
                next = current === null ? 0 : Math.min(current + perRow, count - 1);
                break;
            case "ArrowUp":
                next = current === null ? 0 : Math.max(current - perRow, 0);
                break;
            case "Enter":
                ev.preventDefault();
                this.openApp(apps[current ?? 0]);
                return;
            case "Escape":
                if (this.state.query) {
                    ev.preventDefault();
                    ev.stopPropagation();
                    ev.target.value = "";
                    this.state.query = "";
                    this.state.focusedIndex = null;
                }
                return;
            default:
                return;
        }
        if (count) {
            ev.preventDefault();
            this.state.focusedIndex = next;
        }
    }

    getAppsPerRow() {
        const grid = this.inputRef()?.closest(".o_home_apps")?.querySelector(".o_home_apps_grid");
        const items = grid ? [...grid.children] : [];
        if (items.length < 2) {
            return 1;
        }
        const top = items[0].offsetTop;
        const index = items.findIndex((item) => item.offsetTop !== top);
        return index === -1 ? items.length : index;
    }
}

registry.category("actions").add(HOME_APPS_TAG, HomeApps);
