"""Apply only the tracked desktop files and dconf keys, as the desktop user."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from gi.repository import GLib

ROOT = Path(__file__).resolve().parent
HOME = Path.home()
FILES = ROOT / "files"
BACKUPS = HOME / ".local/state/randy-desktop"
EXT = Path(".local/share/gnome-shell/extensions")
PERSONAL = ROOT / "personal"
APPS = Path(".local/share/applications")
ICONS = Path(".local/share/icons/randy-desktop")
MEDIA = "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings"
LIGHTS = MEDIA + "/focotron/"
FILER = "io.winspace.Development.desktop"
PHOTO = "ai.storyteller.photocraft.desktop"
OVERRIDES = {
    "chatgpt.desktop": "chatgpt.png",
    PHOTO: "photocraft.png",
    "xdm-app.desktop": "xdm.png",
    "chrome-hnpfjngllnobngcgfapefoaidbinmjnm-Default.desktop": "whatsapp.png",
    "antigravity-cuenta-2.desktop": "antigravity-2.png",
}
MIME = Path(".config/mimeapps.list")
TERM = Path(".config/xdg-terminals.list")
EXPLORER = Path(".config/winspace/settings.json")
OPTIONAL_FILES = {MIME, TERM, EXPLORER, APPS / FILER,
                  *(APPS / app for app in OVERRIDES),
                  *(ICONS / icon for icon in OVERRIDES.values())}
LIGHT_KEYS = {LIGHTS + field for field in ("name", "binding", "command")}


def run(*args):
    return subprocess.check_output(args, text=True).strip()


def variant(value):
    return GLib.Variant.parse(None, value, None, None)


def config():
    data = json.loads((ROOT / "settings.json").read_text())
    share = HOME / ".local/share"
    paths = {"@BACKGROUND": (share / "backgrounds/randy.png").as_uri(),
             "@ICON": str(share / "icons/arcmenu/windows-11-blanco.svg")}
    for key, value in data.items():
        if value in paths:
            data[key] = GLib.Variant("s", paths[value]).print_(True)
        variant(data[key])
    return data


def keyfile(path):
    result = GLib.KeyFile()
    if path.is_file():
        result.load_from_file(str(path), GLib.KeyFileFlags.KEEP_COMMENTS |
                              GLib.KeyFileFlags.KEEP_TRANSLATIONS)
    return result


def personalize(data):
    """Prepare only overrides for installed applications, without writing to HOME."""
    os.environ.setdefault("XDG_CURRENT_DESKTOP", "GNOME")
    from gi.repository import GioUnix

    def lookup(app_id):
        try:
            info = GioUnix.DesktopAppInfo.new(app_id)
        except TypeError:  # Hidden or missing .desktop
            return None
        return info if info and info.should_show() else None

    def string(value):
        return GLib.Variant("s", value).print_(True)

    result = {}
    menu = json.loads((PERSONAL / "menu.json").read_text())
    start = [app for app in menu["inicio"] if lookup(app)]
    panel = [app for app in menu["panel"] if lookup(app)]
    # Preserve a usable base on a fresh GNOME install.
    replacements = {"org.gnome.TextEditor.desktop": "md.desktop",
                    "org.gnome.Calculator.desktop": "veloz.desktop",
                    "org.gnome.Ptyxis.desktop": "term.desktop"}

    def fallback(app):
        other = replacements.get(app)
        return other if other and lookup(other) else app

    pins_key = "/org/gnome/shell/extensions/arcmenu/pinned-apps"
    panel_key = "/org/gnome/shell/favorite-apps"
    pins = start if set(start) - {"org.gnome.Settings.desktop"} else [
        fallback(item["id"]) for item in variant(data[pins_key]).unpack()]
    favorites = panel or [fallback(app) for app in variant(data[panel_key]).unpack()]
    data[pins_key] = GLib.Variant("aa{ss}", [{"id": app} for app in pins]).print_(True)
    data[panel_key] = GLib.Variant("as", favorites).print_(True)
    print(f"Accesos personales disponibles: Inicio {len(start)}/{len(menu['inicio'])}, "
          f"panel {len(panel)}/{len(menu['panel'])}.")

    # Preserve localized strings, actions and the original Exec of custom launchers.
    group = "Desktop Entry"
    for app in [*OVERRIDES, FILER]:
        info = lookup(app)
        if not info:
            continue
        launcher = keyfile(Path(info.get_filename()))
        if app in OVERRIDES:
            icon = OVERRIDES[app]
            result[ICONS / icon] = (PERSONAL / "icons" / icon).read_bytes()
            launcher.set_string(group, "Icon", str(HOME / ICONS / icon))
        if app == PHOTO:
            launcher.set_string(group, "Name", "Photoshop")
            if info.get_commandline() == "photocraft %F" and Path("/usr/bin/photocraft").is_file():
                launcher.set_string(group, "Exec", "/usr/bin/env -u WAYLAND_DISPLAY "
                                    "-u WAYLAND_SOCKET /usr/bin/photocraft %F")
        if app == FILER:
            if not Path("/usr/bin/openxplorer").is_file():
                continue
            for section in launcher.get_groups()[0]:
                if "Exec" in launcher.get_keys(section)[0]:
                    cmd = launcher.get_string(section, "Exec")
                    if cmd.startswith("openxplorer "):
                        launcher.set_string(section, "Exec", "/usr/bin/env GSK_RENDERER=cairo /usr/bin/" + cmd)
        result[APPS / app] = launcher.to_data()[0].encode()

    if lookup(FILER):
        cfg = json.loads((HOME / EXPLORER).read_text()) if (HOME / EXPLORER).is_file() else {"version": 2}
        if cfg.get("version") == 2:
            visual = json.loads((PERSONAL / "openxplorer.json").read_text())
            cfg.setdefault("preferences", {}).update(visual)
            result[EXPLORER] = (json.dumps(cfg, ensure_ascii=False, indent=2) + "\n").encode()

    types = {
        FILER: ["inode/directory", "x-scheme-handler/smb"],
        "google-chrome.desktop": ["text/html", "x-scheme-handler/http", "x-scheme-handler/https"],
        "md.desktop": ["text/markdown", "text/plain"],
        "ai.storyteller.wordcraft.desktop": [
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"],
        "chatgpt.desktop": ["x-scheme-handler/codex"],
        "antigravity.desktop": ["x-scheme-handler/antigravity"],
    }
    defaults = {name: app for app, names in types.items() if lookup(app) for name in names}
    if defaults:
        associations = keyfile(HOME / MIME)
        for name, app in defaults.items():
            associations.set_string("Default Applications", name, app)
        result[MIME] = associations.to_data()[0].encode()

    term = HOME / ".local/bin/term"
    if lookup("term.desktop") and term.is_file() and os.access(term, os.X_OK):
        data[MEDIA + "/ptyxis/command"] = string(GLib.shell_quote(str(term)))
        lines = (HOME / TERM).read_text().splitlines() if (HOME / TERM).is_file() else []
        result[TERM] = ("term.desktop\n" + "".join(s + "\n" for s in lines if s != "term.desktop")).encode()
    lights = HOME / ".local/share/focotron/focotron"
    if lookup("io.github.Maxdesigna7x.Focotron.desktop") and lights.is_file() and os.access(lights, os.X_OK):
        data[MEDIA] = GLib.Variant("as", variant(data[MEDIA]).unpack() + [LIGHTS]).print_(True)
        data[LIGHTS + "name"] = string("Lights · Alternar luces")
        data[LIGHTS + "binding"] = string("<Control><Alt>l")
        data[LIGHTS + "command"] = string(GLib.shell_quote(str(lights)) + " toggle")
    return result


def copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir() and not src.is_symlink():
        shutil.copytree(src, dst, symlinks=True)
    else:
        shutil.copy2(src, dst, follow_symlinks=False)


def replace(base, paths):
    for rel in paths:
        dst = HOME / rel
        src = base / rel
        if dst.is_symlink() or dst.is_file():
            dst.unlink()
        elif dst.is_dir():
            shutil.rmtree(dst)
        if os.path.lexists(src):
            copy(src, dst)


def apply(data):
    for key, value in data.items():
        if value:
            run("dconf", "write", key, value)
        else:
            run("dconf", "reset", key)


def main():
    if os.geteuid() == 0:
        sys.exit("Ejecuta como usuario normal.")
    data = config()
    exts = sorted((FILES / EXT).iterdir())
    paths = [item.relative_to(FILES) for item in exts]
    paths += [p.relative_to(FILES) for p in sorted(FILES.rglob("*"))
              if p.is_file() and not p.is_relative_to(FILES / EXT)]
    restoring = len(sys.argv) == 3 and sys.argv[1] == "--restore"
    extras = {}
    if restoring:
        backup = Path(sys.argv[2]).resolve()
        if backup.parent != BACKUPS.resolve() or not backup.name.startswith("backup-"):
            sys.exit("Selecciona un respaldo de este usuario.")
        old = json.loads((backup / "before.json").read_text())
        saved = json.loads((backup / "paths.json").read_text())
        # An application might have been removed since the backup was created.
        # Only allow the fixed optional destinations, never arbitrary saved paths.
        optional = saved[len(paths):]
        if (saved[:len(paths)] != list(map(str, paths))
                or not set(optional) <= set(map(str, OPTIONAL_FILES))
                or old.keys() not in (data.keys(), data.keys() | LIGHT_KEYS)):
            sys.exit("Usa la versión que creó el respaldo.")
        paths += list(map(Path, optional))
    elif sys.argv[1:] == ["--personal"]:
        extras = personalize(data)
        paths += sorted(extras)
    elif len(sys.argv) != 1:
        sys.exit("Uso: desktop.py [--personal | --restore DIRECTORIO]")
    for rel in paths:
        dst = HOME / rel
        if not dst.parent.resolve().is_relative_to(HOME.resolve()):
            sys.exit(f"Ruta externa a tu perfil: {dst}")
        if rel.parent != EXT and dst.is_dir() and not dst.is_symlink():
            sys.exit(f"Se esperaba un archivo: {dst}")
    if restoring:
        replace(backup / "files", paths)
        apply(old)
        print("Preferencias restauradas. Reinicia tu sesión.")
        return
    enabled = "/org/gnome/shell/enabled-extensions"
    if set(variant(data[enabled]).unpack()) != {e.name for e in exts}:
        sys.exit("Las extensiones no coinciden con settings.json.")
    old = {key: run("dconf", "read", key) for key in data}
    # Preserve unrelated shortcuts and extensions.
    disabled = "/org/gnome/shell/disabled-extensions"
    for key in (enabled, MEDIA):
        previous = variant(old[key] or "@as []").unpack()
        merged = list(dict.fromkeys(variant(data[key]).unpack() + previous))
        data[key] = GLib.Variant("as", merged).print_(True)
    data[disabled] = GLib.Variant("as", [s for s in variant(old[disabled] or "@as []").unpack()
                                        if s not in {e.name for e in exts}]).print_(True)
    data[enabled] = data.pop(enabled)
    BACKUPS.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=BACKUPS) as tmp:
        stage = Path(tmp) / "files"
        shutil.copytree(FILES, stage)
        for rel, contents in extras.items():
            dst = stage / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(contents)
            dst.chmod(0o600)
        build = Path(tmp) / "build"
        subprocess.run(["cargo", "build", "--locked", "--release",
                        "--manifest-path", str(ROOT / "monitor/Cargo.toml"),
                        "--target-dir", str(build)], check=True)
        copy(build / "release/randy-monitor", stage / EXT / "resource-sidebar@randy.local/randy-monitor")
        for schema in (stage / EXT).glob("*/schemas"):
            run("glib-compile-schemas", "--strict", str(schema))
        backup = Path(tempfile.mkdtemp(prefix="backup-", dir=BACKUPS))
        for rel in paths:
            if os.path.lexists(HOME / rel):
                copy(HOME / rel, backup / "files" / rel)
        (backup / "before.json").write_text(json.dumps(old))
        (backup / "paths.json").write_text(json.dumps(list(map(str, paths))))
        print("Respaldo:", backup, flush=True)
        try:
            replace(stage, paths)
            apply(data)
        except BaseException:
            replace(backup / "files", paths)
            apply(old)
            raise
        print(f"{len(exts)} extensiones y {len(data)} ajustes aplicados.")


if __name__ == "__main__":
    main()
