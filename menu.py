"""List the entries used by the bundled ArcMenu Eleven layout, without writing settings."""
import json
import locale
import os
import subprocess
import unicodedata

import gi

os.environ.setdefault("XDG_CURRENT_DESKTOP", "GNOME")
os.environ.setdefault("XDG_MENU_PREFIX", "gnome-")
gi.require_version("GMenu", "3.0")
from gi.repository import GLib, GMenu, GioUnix


def walk(directory, root=False):
    cursor = directory.iter()
    while (kind := cursor.next()) != GMenu.TreeItemType.INVALID:
        if kind == GMenu.TreeItemType.DIRECTORY:
            child = cursor.get_directory()
            if not child.get_is_nodisplay():
                yield from walk(child)
        elif kind == GMenu.TreeItemType.ENTRY and not root:
            entry = cursor.get_entry()
            app_id = entry.get_desktop_file_id()
            try:
                info = GioUnix.DesktopAppInfo.new(app_id)
            except TypeError:
                # ArcMenu falls back to the tree entry if Shell lookup fails.
                info = entry.get_app_info()
            if info and info.should_show():
                yield app_id, unicodedata.normalize("NFC", info.get_name())


def read_list(path):
    raw = subprocess.check_output(["dconf", "read", path], text=True).strip()
    return GLib.Variant.parse(None, raw, None, None).unpack() if raw else []


def main():
    locale.setlocale(locale.LC_ALL, "")
    tree = GMenu.Tree(menu_basename="applications.menu")
    tree.load_sync()
    apps = dict(walk(tree.get_root_directory(), root=True))
    pins = read_list("/org/gnome/shell/extensions/arcmenu/pinned-apps")
    panel = read_list("/org/gnome/shell/favorite-apps")
    result = {
        "inicio": [p["id"] for p in pins if p.get("id") in apps],
        "panel": [app for app in panel if app in apps],
        "aplicaciones": dict(sorted(apps.items(), key=lambda item: locale.strxfrm(item[1].casefold()))),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
