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
    for rel in paths:
        dst = HOME / rel
        if not dst.parent.resolve().is_relative_to(HOME.resolve()):
            sys.exit(f"Ruta externa a tu perfil: {dst}")
        if rel.parent != EXT and dst.is_dir() and not dst.is_symlink():
            sys.exit(f"Se esperaba un archivo: {dst}")
    if len(sys.argv) == 3 and sys.argv[1] == "--restore":
        backup = Path(sys.argv[2]).resolve()
        if backup.parent != BACKUPS.resolve():
            sys.exit("Selecciona un respaldo de este usuario.")
        old = json.loads((backup / "before.json").read_text())
        if (old.keys() != data.keys() or json.loads((backup / "paths.json").read_text())
                != list(map(str, paths))):
            sys.exit("Usa la versión que creó el respaldo.")
        replace(backup / "files", paths)
        apply(old)
        print("Preferencias restauradas. Reinicia tu sesión.")
        return
    if len(sys.argv) != 1:
        sys.exit("Uso: desktop.py [--restore DIRECTORIO]")
    enabled = "/org/gnome/shell/enabled-extensions"
    assert set(variant(data[enabled]).unpack()) == {e.name for e in exts}
    old = {key: run("dconf", "read", key) for key in data}
    # Preserve unrelated shortcuts and extensions.
    disabled = "/org/gnome/shell/disabled-extensions"
    for key in (enabled, "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings"):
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
