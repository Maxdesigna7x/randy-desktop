"""Run from profile.sh in its isolated HOME and session bus."""
import json
import os
from pathlib import Path
import subprocess
from gi.repository import GLib

home = Path.home()
assert home / "run" == Path(os.environ["XDG_RUNTIME_DIR"])
apps = home / ".local/share/applications"
cfg = home / ".config"
backups = home / ".local/state/randy-desktop"
media = "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings"
pins = "/org/gnome/shell/extensions/arcmenu/pinned-apps"
panel = "/org/gnome/shell/favorite-apps"


def run(*args):
    return subprocess.check_output(args, text=True).strip()


def read(key):
    return GLib.Variant.parse(None, run("dconf", "read", key), None, None).unpack()


def apply():
    previous = set(backups.iterdir())
    print(run("python", "-I", "desktop.py", "--personal"))
    backup, = set(backups.iterdir()) - previous
    return backup


apps.mkdir(exist_ok=True, parents=True)
(cfg / "winspace").mkdir(exist_ok=True)
(cfg / "mimeapps.list").write_text("[Default Applications]\nimage/png=original.desktop\n")
(cfg / "xdg-terminals.list").write_text("other.desktop\n")
prefs = cfg / "winspace/settings.json"
prefs.write_text('{"version":2,"pins":["test"],"preferences":{"other":true}}')
terminal = home / ".local/bin/term"
lights = home / ".local/share/focotron/focotron"
for binary in (terminal, lights):
    binary.parent.mkdir(parents=True, exist_ok=True)
    binary.symlink_to("/usr/bin/true")
menu = json.loads(Path("personal/menu.json").read_text())
fixture = set(menu["inicio"] + menu["panel"]) | {"md.desktop", "io.github.Maxdesigna7x.Focotron.desktop"}
for app in fixture:
    (apps / app).write_text("[Desktop Entry]\nType=Application\nName=Test\nExec=/usr/bin/true\n"
                           "Icon=original\nCategories=Utility;\n")
# A missing panel app and a hidden favorite must not become dead launchers.
(apps / "codex-cuenta-2.desktop").unlink()
with (apps / "xdm-app.desktop").open("a") as f:
    f.write("NoDisplay=true\n")
run("dconf", "write", media, "['/custom/binding/']")
before = run("dconf", "dump", "/")
originals = {p: p.read_bytes() for p in [*apps.glob("*.desktop"), prefs,
             cfg / "mimeapps.list", cfg / "xdg-terminals.list"]}
first = apply()
assert read(panel) == [x for x in menu["panel"] if x != "codex-cuenta-2.desktop"]
assert [x["id"] for x in read(pins)] == [x for x in menu["inicio"] if x != "xdm-app.desktop"]
assert "/custom/binding/" in read(media)
assert media + "/focotron/" in read(media)
assert GLib.shell_parse_argv(read(media + "/ptyxis/command"))[1] == [str(terminal)]
assert GLib.shell_parse_argv(read(media + "/focotron/command"))[1] == [str(lights), "toggle"]
assert "Name=Photoshop" in (apps / "ai.storyteller.photocraft.desktop").read_text()
assert "Icon=original" in (apps / "xdm-app.desktop").read_text()
assert (home / ".local/share/icons/randy-desktop/chatgpt.png").is_file()
assert (cfg / "xdg-terminals.list").read_text() == "term.desktop\nother.desktop\n"
for line in ("text/plain=md.desktop", "image/png=original.desktop", "inode/directory=io.winspace.Development.desktop"):
    assert line in (cfg / "mimeapps.list").read_text()
merged = json.loads(prefs.read_text())
assert merged["pins"] == ["test"] and merged["preferences"]["other"]
assert merged["preferences"]["textSize"] == 110
assert prefs.stat().st_mode & 0o077 == 0
after = run("dconf", "dump", "/")
state = {p: p.read_bytes() for p in originals}
apply()
assert after == run("dconf", "dump", "/")
assert state == {p: p.read_bytes() for p in originals}
lights.unlink()
run("python", "-I", "desktop.py", "--restore", str(first))
assert before == run("dconf", "dump", "/")
assert not (home / ".local/share/icons/randy-desktop/chatgpt.png").exists()
assert originals == {p: p.read_bytes() for p in originals}
