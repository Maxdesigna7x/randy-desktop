import GLib from 'gi://GLib';
import Gio from 'gi://Gio';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import {AppMenu} from 'resource:///org/gnome/shell/ui/appMenu.js';
import {PopupMenuItem} from 'resource:///org/gnome/shell/ui/popupMenu.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

export default class Uninstall extends Extension {
    enable() {
        this.items = new Map();
        const extension = this;
        const original = AppMenu.prototype.open;
        this.previous = Object.getOwnPropertyDescriptor(AppMenu.prototype, 'open');
        this.wrapper = function (...args) {
            if (extension.items && this.actor.has_style_class_name('arcmenu-menu') &&
                this._arcMenuPinnedItem && this.closeMenus) {
                try {
                    extension.prepare(this);
                } catch (e) {
                    console.error(e);
                }
            }
            return original.apply(this, args);
        };
        AppMenu.prototype.open = this.wrapper;
    }

    prepare(menu) {
        const path = menu._app?.get_app_info()?.get_filename();
        let item = this.items.get(menu);
        const local = GLib.get_user_data_dir() + '/applications/';
        if (!path?.endsWith('.desktop') || !(path.startsWith(local) || path.startsWith('/usr/share/applications/'))) {
            if (item)
                item.visible = false;
            return;
        }
        if (!item) {
            item = new PopupMenuItem('Desinstalar…');
            item.label.set_style('color: #ff7b75;');
            item.connect('destroy', () => this.items?.delete(menu));
            item.connect('activate', () => {
                const file = menu._app?.get_app_info()?.get_filename();
                menu.closeMenus();
                if (!file)
                    return;
                try {
                    Gio.Subprocess.new(['/usr/bin/python', '-I', this.path + '/remove.py', file],
                        Gio.SubprocessFlags.NONE);
                } catch (e) {
                    Main.notifyError('No se pudo iniciar el desinstalador', e.message);
                }
            });
            menu.addMenuItem(item);
            this.items.set(menu, item);
        }
        item.visible = true;
    }

    disable() {
        if (AppMenu.prototype.open === this.wrapper) {
            if (this.previous)
                Object.defineProperty(AppMenu.prototype, 'open', this.previous);
            else
                delete AppMenu.prototype.open;
        }
        for (const item of this.items.values())
            item.destroy();
        this.items = null;
        this.wrapper = null;
    }
}
