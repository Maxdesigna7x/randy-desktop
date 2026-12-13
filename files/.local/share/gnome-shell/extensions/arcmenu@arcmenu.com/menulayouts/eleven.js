import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GObject from 'gi://GObject';
import Shell from 'gi://Shell';
import St from 'gi://St';

import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';
import * as SystemActions from 'resource:///org/gnome/shell/misc/systemActions.js';
import * as Util from 'resource:///org/gnome/shell/misc/util.js';

import {ArcMenuManager} from '../arcmenuManager.js';
import {BaseMenuLayout} from './baseMenuLayout.js';
import * as Constants from '../constants.js';
import {IconGrid} from '../iconGrid.js';
import * as MW from '../menuWidgets.js';
import {getOrientationProp} from '../utils.js';

import {gettext as _} from 'resource:///org/gnome/shell/extensions/extension.js';

export class Layout extends BaseMenuLayout {
    static {
        GObject.registerClass(this);
    }

    constructor(menuButton) {
        super(menuButton, {
            display_type: Constants.DisplayType.GRID,
            search_display_type: Constants.DisplayType.GRID,
            search_results_spacing: 5,
            context_menu_location: Constants.ContextMenuLocation.BOTTOM_CENTERED,
            column_spacing: 0,
            row_spacing: 0,
            ...getOrientationProp(true),
            default_menu_width: 650,
        });

        this.iconSizeCategories = Constants.IconSizes.LARGE;
        this.iconSizeApps = Constants.IconSizes.LARGE;
        this.iconSizeShortcuts = Constants.IconSizes.SMALL;
        this.iconSizeButtons = Constants.IconSizes.SMALL;
        this.iconSizePinnedApps = Constants.IconSizes.LARGE;

        this.connect('button-press-event', (actor, event) => {
            if (this.backButton.visible && event.get_button() === 8)
                this.backButton.activate(event);
        });

        this.searchEntry.style = 'margin: 8px 15px 10px;';
        this.searchEntry.hint_text = 'Escribir para buscar';

        this._mainBox = new St.BoxLayout({
            x_expand: true,
            y_expand: true,
            x_align: Clutter.ActorAlign.FILL,
            y_align: Clutter.ActorAlign.FILL,
            ...getOrientationProp(true),
        });
        this.add_child(this._mainBox);

        const navButtonsStyle = 'padding: 0px 20px 10px 25px;';
        this.backButton = this._createNavigationRow(_('All Apps'), Constants.Direction.GO_PREVIOUS,
            _('Back'), () => this.setDefaultMenuView());
        this.backButton.set({
            style: navButtonsStyle,
            visible: false,
        });
        this._mainBox.add_child(this.backButton);

        this.allAppsButton = this._createNavigationRow('Favoritos', Constants.Direction.GO_NEXT,
            _('All Apps'), () => this.displayAllApps());
        this.allAppsButton.set({
            style: navButtonsStyle,
            visible: false,
        });
        this._mainBox.add_child(this.allAppsButton);

        this._allHeader = this.createLabelRow('Todas las aplicaciones');
        this._allHeader.style = 'padding: 12px 20px 2px; font-size: 14px; color: #999999;';
        this._favoritesHeader = this.createLabelRow('Favoritos');
        this._favoritesHeader.style = 'padding: 17px 20px 3px; font-size: 14px; color: #fafafa;';
        this.frequentAppsHeader = this.createLabelRow(_('Frequent'));

        this.frequentAppsHeader.label.y_align = Clutter.ActorAlign.CENTER;
        this.frequentAppsHeader.style = 'padding: 10px 20px;';

        const topBox = new St.BoxLayout({
            x_expand: false,
            y_expand: false,
            x_align: Clutter.ActorAlign.FILL,
            y_align: Clutter.ActorAlign.START,
            ...getOrientationProp(false),
        });
        topBox.add_child(this.searchEntry);
        this.insert_child_at_index(topBox, 0);

        this.applicationsBox = new St.BoxLayout({
            ...getOrientationProp(true),
            x_expand: true,
            y_expand: true,
            x_align: Clutter.ActorAlign.FILL,
            y_align: Clutter.ActorAlign.FILL,
            style: 'padding-bottom: 10px; spacing: 0px;',
            style_class: 'arcmenu-margin-box',
        });
        this.applicationsScrollBox = this._createScrollView({
            x_expand: true,
            y_expand: true,
            x_align: Clutter.ActorAlign.FILL,
            y_align: Clutter.ActorAlign.START,
            style_class: this._disableFadeEffect ? '' : 'vfade',
        });
        this._addChildToParent(this.applicationsScrollBox, this.applicationsBox);
        this._mainBox.add_child(this.applicationsScrollBox);

        this.actionsContainerBox = new St.BoxLayout({
            x_expand: true,
            y_expand: true,
            x_align: Clutter.ActorAlign.FILL,
            y_align: Clutter.ActorAlign.END,
            ...getOrientationProp(false),
        });
        this._mainBox.add_child(this.actionsContainerBox);

        this.actionsBox = new St.BoxLayout({
            x_expand: true,
            y_expand: true,
            x_align: Clutter.ActorAlign.FILL,
            y_align: Clutter.ActorAlign.CENTER,
            ...getOrientationProp(false),
        });
        this.actionsBox.style = 'spacing: 0px;';
        this.actionsContainerBox.add_child(this.actionsBox);

        this.shortcutsBox = new St.BoxLayout({
            x_expand: true,
            y_expand: true,
            x_align: Clutter.ActorAlign.FILL,
            y_align: Clutter.ActorAlign.CENTER,
            ...getOrientationProp(true),
            style: 'padding: 0px 25px;',
        });

        this.shortcutsGrid = new IconGrid({
            halign: Clutter.ActorAlign.FILL,
            column_spacing: 10,
            row_spacing: 5,
            force_columns: 2,
        });
        this.shortcutsBox.add_child(this.shortcutsGrid);

        this.applicationsGrid.layout_manager.set({
            force_columns: 1,
            column_spacing: 5,
            row_spacing: 5,
        });
        this.applicationsGrid.halign = Clutter.ActorAlign.FILL;

        ArcMenuManager.settings.connectObject('changed::eleven-layout-extra-shortcuts', () => this._createExtraButtons(), this);
        ArcMenuManager.settings.connectObject('changed::eleven-show-frequent-apps', () => this.setDefaultMenuView(), this);

        this._createExtraButtons();
        this.updateStyle();
        this.updateWidth();
        this.loadCategories();
        this.loadPinnedApps();
        this.setDefaultMenuView();
        this._connectAppChangedEvents();
    }

    _createExtraButtons() {
        this.actionsBox.destroy_all_children();

        const account = new MW.BaseMenuItem(this);
        account.set({x_expand: false, y_expand: false, y_align: Clutter.ActorAlign.CENTER});
        const avatar = new MW.AvatarMenuIcon(this, 32, false);
        avatar.reactive = false;
        account.add_child(avatar);
        account.add_child(avatar.label);
        account.label_actor = avatar.label;
        this.actionsBox.add_child(account);
        const actions = SystemActions.getDefault();
        const userMenu = this._footerMenu(account, 'padding: 9px 14px 9px 2px; spacing: 6px; border-radius: 9px;');
        userMenu.addAction('Configuración de la cuenta', () => {
            this.closeArcMenu();
            Util.spawnCommandLine('gnome-control-center system users');
        }, 'avatar-default-symbolic');
        userMenu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());
        this._systemItem(userMenu, 'Bloquear', Constants.PowerType.LOCK,
            'can-lock-screen', () => actions.activateLockScreen());
        const logout = userMenu.addAction('Cerrar la sesión...', () => {
            this.closeArcMenu();
            Util.spawnCommandLine('gnome-session-quit --logout');
        }, 'system-log-out-symbolic');

        const lockdown = new Gio.Settings({schema_id: 'org.gnome.desktop.lockdown'});
        lockdown.bind('disable-log-out', logout, 'sensitive',
            Gio.SettingsBindFlags.GET | Gio.SettingsBindFlags.INVERT_BOOLEAN);

        this.actionsBox.add_child(new St.Widget({x_expand: true}));

        const isContainedInCategory = false;
        const extraButtons = ArcMenuManager.settings.get_value('eleven-layout-extra-shortcuts').deep_unpack();

        for (let i = 0; i < extraButtons.length; i++) {
            const {id} = extraButtons[i];
            if (id === Constants.ShortcutCommands.SEPARATOR) {
                const separator = new MW.ArcMenuSeparator(this, Constants.SeparatorStyle.LONG,
                    Constants.SeparatorAlignment.VERTICAL);
                separator.x_expand = false;
                this.actionsBox.add_child(separator);
            } else {
                const button = this.createMenuItem(extraButtons[i], Constants.DisplayType.BUTTON,
                    isContainedInCategory);
                if (button.shouldShow)
                    this.actionsBox.add_child(button);
                else
                    button.destroy();
            }
        }

        const power = new MW.BaseMenuItem(this);
        power.set({x_expand: false, y_expand: false, y_align: Clutter.ActorAlign.CENTER,
            accessible_name: 'Apagar'});
        power.add_child(new St.Icon({icon_name: 'system-shutdown-symbolic', icon_size: 16}));
        this.actionsBox.add_child(power);
        const powerMenu = this._footerMenu(power, 'padding: 15px; border-radius: 23px;');
        this._systemItem(powerMenu, 'Suspender', Constants.PowerType.SUSPEND,
            'can-suspend', () => actions.activateSuspend());
        this._systemItem(powerMenu, 'Reiniciar...', Constants.PowerType.RESTART,
            'can-restart', () => actions.activateRestart());
        this._systemItem(powerMenu, 'Apagar...', Constants.PowerType.POWER_OFF,
            'can-power-off', () => actions.activatePowerOff());
    }

    _systemItem(menu, label, type, capability, action) {
        const item = menu.addAction(label, () => {
            this.closeArcMenu();
            action();
        }, Constants.PowerOptions[type].icon);
        const binding = SystemActions.getDefault().bind_property(capability, item, 'sensitive',
            GObject.BindingFlags.SYNC_CREATE);
        item.connect('destroy', () => binding.unbind());
    }

    _footerMenu(button, style) {
        const popup = new PopupMenu.PopupMenu(button, 0.5, St.Side.BOTTOM);
        popup.blockSourceEvents = true;
        popup.actor.add_style_class_name('arcmenu-menu');
        popup.actor.style = 'font-size: 14px; min-width: 210px; -arrow-rise: 0px; -boxpointer-gap: 4px;';
        popup.box.connect('child-added', (_box, item) => {
            if (!(item instanceof PopupMenu.PopupSeparatorMenuItem))
                item.style = 'height: 18px; border-radius: 9px;';
        });
        popup.actor.hide();
        Main.uiGroup.add_child(popup.actor);
        this.subMenuManager.addMenu(popup);
        const updateHighlight = () => {
            button.style = popup.isOpen || button.hover
                ? style + ' background-color: #555555;' : style;
        };
        updateHighlight();
        button.connect('notify::hover', updateHighlight);
        button.connect('activate', () => popup.toggle());
        popup.connect('open-state-changed', (_menu, open) => {
            updateHighlight();
            if (open) {
                this.menuButton.clearTooltipShowingId();
                this.menuButton.hideTooltip();
                SystemActions.getDefault().forceUpdate();
            }
        });
        button.connect('destroy', () => popup.destroy());
        return popup;
    }

    loadPinnedApps() {
        this.display_type = Constants.DisplayType.GRID;
        super.loadPinnedApps();
    }

    loadFrequentApps() {
        this.frequentAppsList?.forEach(item => {
            item.destroy();
        });
        this.frequentAppsList = [];

        if (!ArcMenuManager.settings.get_boolean('eleven-show-frequent-apps'))
            return;

        const mostUsed = Shell.AppUsage.get_default().get_most_used();

        if (mostUsed.length < 1)
            return;

        const pinnedApps = ArcMenuManager.settings.get_value('pinned-apps').deepUnpack();
        const pinnedAppsIds = pinnedApps.map(item => item.id);

        for (let i = 0; i < mostUsed.length; i++) {
            if (!mostUsed[i])
                continue;

            const appInfo = mostUsed[i].get_app_info();
            if (appInfo.should_show() && !pinnedAppsIds.includes(appInfo.get_id())) {
                const item = new MW.ApplicationMenuItem(this, mostUsed[i], Constants.DisplayType.LIST);
                this.frequentAppsList.push(item);
            }
        }

        const MaxItems = 8;
        if (this.frequentAppsList.length > MaxItems)
            this.frequentAppsList.splice(MaxItems);
    }

    setDefaultMenuView() {
        this.setGridLayout(Constants.DisplayType.GRID, 0);
        super.setDefaultMenuView();
        this.displayPinnedApps();
    }

    _clearActorsFromBox(box) {
        super._clearActorsFromBox(box);
    }

    displayAllApps() {
        this.applicationsGrid.layout_manager.force_columns = 0;
        this.setGridLayout(Constants.DisplayType.GRID, 0);
        super.displayAllApps();
        this.setGridLayout(Constants.DisplayType.GRID, 0, false);
    }

    updateStyle() {
        this.actionsContainerBox.style = 'margin: 9px 26px 0px; padding: 17px 16px 14px 8px; border-top: 1px solid #393939;';
        this.arcMenu.box.style = 'padding-bottom: 0px; padding-left: 0px; padding-right: 0px;';
    }

    setGridLayout(displayType, spacing, setStyle = true) {
        if (setStyle) {
            if (displayType === Constants.DisplayType.LIST)
                this.applicationsScrollBox.style_class = this._disableFadeEffect ? '' : 'small-vfade';
            else
                this.applicationsScrollBox.style_class = this._disableFadeEffect ? '' : 'vfade';
            this.applicationsGrid.halign = displayType === Constants.DisplayType.LIST ? Clutter.ActorAlign.FILL
                : Clutter.ActorAlign.CENTER;
        }

        this.applicationsGrid.layout_manager.column_spacing = spacing;
        this.applicationsGrid.layout_manager.row_spacing = spacing;
        this.display_type = displayType;
    }

    loadCategories() {
        this.display_type = Constants.DisplayType.GRID;
        this.categoryDirectories = null;
        this.categoryDirectories = new Map();
        this.hasPinnedApps = true;
        super.loadCategories();
    }

    displayPinnedApps() {
        this._hideNavigationButtons();
        this.loadFrequentApps();
        super.displayPinnedApps();
        if (this._pinnedAppsGrid.getItemAt(0))
            this.applicationsBox.insert_child_at_index(this._favoritesHeader, 0);
        if (this._sortedAppsList?.length) {
            const first = this.activeMenuItem;
            this.applicationsBox.add_child(this._allHeader);
            this.applicationsGrid.layout_manager.force_columns = 0;
            this.applicationsGrid.halign = Clutter.ActorAlign.CENTER;
            super._displayAppList(this._sortedAppsList, Constants.CategoryType.ALL_PROGRAMS, this.applicationsGrid);
            this.activeCategoryType = Constants.CategoryType.PINNED_APPS;
            if (first)
                this.activeMenuItem = first;
        }

        if (this.frequentAppsList.length > 0 && ArcMenuManager.settings.get_boolean('eleven-show-frequent-apps')) {
            this._displayAppList(this.frequentAppsList, Constants.CategoryType.HOME_SCREEN, this.shortcutsGrid);
            if (!this.applicationsBox.contains(this.shortcutsBox))
                this.applicationsBox.add_child(this.shortcutsBox);
        } else if (this.applicationsBox.contains(this.shortcutsBox)) {
            this.applicationsBox.remove_child(this.shortcutsBox);
        }
    }

    _displayAppList(apps, category, grid) {
        super._displayAppList(apps, category, grid);

        this._hideNavigationButtons();

        if (category === Constants.CategoryType.HOME_SCREEN || category === Constants.CategoryType.PINNED_APPS) {
            this.allAppsButton.visible = true;
            if (!this.applicationsBox.contains(this.frequentAppsHeader))
                this.applicationsBox.insert_child_at_index(this.frequentAppsHeader, 2);
        } else if (category === Constants.CategoryType.ALL_PROGRAMS) {
            this.backButton.visible = true;
        }
    }

    _hideNavigationButtons() {
        this.allAppsButton.visible = false;
        this.backButton.visible = false;
    }

    _onSearchEntryChanged(searchEntry, searchString) {
        if (!searchEntry.isEmpty())
            this._hideNavigationButtons();
        super._onSearchEntryChanged(searchEntry, searchString);
    }

    _onDestroy() {
        if (this.arcMenu)
            this.arcMenu.box.style = null;

        this.frequentAppsList?.forEach(item => {
            item.destroy();
        });
        this.backButton.destroy();
        this._favoritesHeader.destroy();
        this._allHeader.destroy();
        this.allAppsButton.destroy();

        super._onDestroy();
    }
}
