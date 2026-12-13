import Clutter from 'gi://Clutter';
import GLib from 'gi://GLib';
import Shell from 'gi://Shell';
import St from 'gi://St';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

export default class IconMotion extends Extension {
    enable() {
        this._owner = new St.Widget();
        this._seen = new WeakSet();
        this._last = new WeakMap();
        this._hoverTargets = new WeakSet();
        Main.extensionManager.connectObject('extension-state-changed',
            () => this._sync(), this._owner);
        global.window_manager.connectObject('minimize', (_wm, actor) => {
            const win = actor.meta_window;
            const app = Shell.WindowTracker.get_default().get_window_app(win);
            if (!app) return;
            for (const panel of global.dashToPanel?.panels ?? []) {
                for (const icon of panel.taskbar?._getAppIcons() ?? []) {
                    if (icon.app === app && (!icon.window || icon.window === win))
                        this._pulse(icon._dtpIconContainer, true);
                }
            }
        }, this._owner);
        this._sync();
    }

    _watch(obj, signal, callback) {
        if (!obj || this._seen.has(obj)) return;
        obj.connectObject(signal, callback, this._owner);
        this._seen.add(obj);
    }

    _sync() {
        const dash = global.dashToPanel;
        this._watch(dash, 'panels-created', () => this._sync());
        for (const panel of dash?.panels ?? []) {
            const bar = panel.taskbar;
            this._watch(bar?._box, 'child-added', (_box, item) =>
                this._bindIcon(item.child?._delegate));
            for (const icon of bar?._getAppIcons() ?? [])
                this._bindIcon(icon);
            const button = panel.panel?.statusArea?.ArcMenu;
            this._hover(button, () => button.menuButtonWidget?._icon);
            this._hover(bar?.showAppsButton, () => bar._showAppsIcon?.icon?.icon);
            this._watch(button?.arcMenu, 'open-state-changed', (_menu, open) => {
                if (open) this._pulse(button.menuButtonWidget?._icon, false);
            });
        }
    }

    _bindIcon(icon) {
        if (!icon?._dtpIconContainer) return;
        this._hover(icon, () => icon._dtpIconContainer);
        this._watch(icon, 'clicked', (_actor, button) => {
            if (button !== 3 && !icon.isDragged)
                this._pulse(icon._dtpIconContainer, false);
        });
    }

    _hover(button, getIcon) {
        if (!button || this._hoverTargets.has(button)) return;
        this._hoverTargets.add(button);
        let origin = null;
        let lastTime = 0;
        let direction = 0;
        // Track the stationary button. Only the artwork moves, never its hit area.
        button.connectObject('motion-event', (_button, event) => {
            const [x] = event.get_coords();
            const now = GLib.get_monotonic_time();
            if (now - lastTime > 150000 || button.isDragged ||
                (event.get_state() & Clutter.ModifierType.BUTTON1_MASK)) {
                origin = null;
                direction = 0;
            }
            lastTime = now;
            origin ??= x;
            const dx = x - origin;
            if (Math.abs(dx) < 2) return Clutter.EVENT_PROPAGATE;
            origin = x;
            const sign = Math.sign(dx);
            if (sign === direction) return Clutter.EVENT_PROPAGATE;
            direction = sign;
            const icon = getIcon();
            if (icon?.mapped && St.Settings.get().enable_animations) {
                icon.ease({
                    translation_x: sign * 2, duration: 85,
                    mode: Clutter.AnimationMode.EASE_OUT_QUAD,
                    onComplete: () => icon.ease({
                        translation_x: 0, duration: 165,
                        mode: Clutter.AnimationMode.EASE_OUT_CUBIC,
                    }),
                });
            }
            return Clutter.EVENT_PROPAGATE;
        }, 'leave-event', () => {
            origin = null;
            direction = 0;
            return Clutter.EVENT_PROPAGATE;
        }, this._owner);
    }

    _pulse(actor, minimize) {
        if (!actor?.mapped || !St.Settings.get().enable_animations) return;
        const now = GLib.get_monotonic_time();
        const prev = this._last.get(actor);
        // A click may also emit minimize. Keep only the downward motion.
        if (prev && now - prev.time < 90000 && (!minimize || prev.minimize)) return;
        this._last.set(actor, {time: now, minimize});
        actor.set_pivot_point(0.5, 0.5);
        const scale = minimize ? 0.87 : 0.89;
        actor.ease({
            scale_x: scale, scale_y: scale, translation_y: minimize ? 2 : -1,
            duration: 78, mode: Clutter.AnimationMode.EASE_OUT_QUAD,
            onComplete: () => actor.ease({
                scale_x: 1, scale_y: 1, translation_y: 0,
                duration: 155, mode: Clutter.AnimationMode.EASE_OUT_BACK,
            }),
        });
    }

    disable() {
        this._owner.destroy();
        this._owner = this._seen = this._last = this._hoverTargets = null;
    }
}
