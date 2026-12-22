import fnmatch
import os
from pathlib import Path
import re
import subprocess
import sys

import gi
gi.require_version('Adw', '1')
from gi.repository import Adw, Gio, GLib

PAC = '/usr/bin/pacman'
ROOT = Path('/usr/share/applications')
PROTECTED = set("""
base bash coreutils filesystem glibc pacman sudo polkit systemd systemd-sysvcompat
linux linux-lts linux-zen linux-hardened grub networkmanager gdm gnome-shell mutter
gnome-session gnome-settings-daemon gnome-control-center gnome-keyring nautilus
gnome-bluetooth-3.0 gnome-online-accounts gnome-color-manager gnome-disk-utility
gcr ibus geoclue evolution-data-server xorg-xwayland pinentry python python-gobject
""".split())


def query(*args):
    result = subprocess.run(args, capture_output=True, text=True, timeout=20)
    if result.returncode:
        raise ValueError(result.stderr.strip()[:700] or 'No se pudo verificar el paquete.')
    return result.stdout.strip()


def plan(path):
    if not path.is_relative_to(ROOT) or path.suffix != '.desktop' or not path.is_file() or path.resolve() != path:
        raise ValueError('No se pudo verificar el lanzador de la aplicación.')
    package = query(PAC, '-Qoq', '--', str(path))
    if not re.fullmatch(r'[a-zA-Z0-9_+@][a-zA-Z0-9_+.@-]*', package):
        raise ValueError('No se encontró un único paquete instalado.')
    held = query('/usr/bin/pacman-conf', 'HoldPkg').splitlines()
    if (package in PROTECTED or package.startswith(('xdg-', 'systemd-', 'linux-'))
            or any(fnmatch.fnmatchcase(package, pattern) for pattern in held)):
        raise ValueError(f'El paquete «{package}» está protegido por ser un componente del sistema o por la configuración de Pacman.')
    try:
        preview = query(PAC, '-Rp', '--print-format', '%n %v', '--', package)
    except ValueError as error:
        raise ValueError(f'Pacman no puede quitar «{package}» de forma segura.\n\n{error}') from error
    if preview != query(PAC, '-Q', '--', package):
        raise ValueError('La operación afectaría a más paquetes de los previstos.')
    names = set()
    for filename in query(PAC, '-Qlq', '--', package).splitlines():
        if filename.startswith(str(ROOT) + '/') and filename.endswith('.desktop'):
            app = Gio.DesktopAppInfo.new_from_filename(filename)
            if app and (app.should_show() or filename == str(path)):
                names.add(app.get_name())
    return package, preview, sorted(names)


def dialog(title, body, confirm=False):
    loop = GLib.MainLoop()
    alert = Adw.AlertDialog.new(title, body)
    alert.set_body_use_markup(False)
    alert.set_heading_use_markup(False)
    alert.add_response('cancel', 'Cancelar' if confirm else 'Aceptar')
    alert.set_close_response('cancel')
    alert.set_default_response('cancel')
    if confirm:
        alert.add_response('remove', 'Desinstalar' if confirm is True else confirm)
        if confirm != 'Abrir':
            alert.set_response_appearance('remove', Adw.ResponseAppearance.DESTRUCTIVE)
    answer = []
    def respond(widget, response):
        answer.append(response)
        loop.quit()
    alert.connect('response', respond)
    alert.present(None)
    loop.run()
    return answer == ['remove']


HOME = Path.home()
LOCAL = HOME / '.local'
APPS = Path(GLib.get_user_data_dir()) / 'applications'
# Only verified installation layouts may nominate a whole directory.
LAYOUTS = {
    'io.github.stephenlovino.TaskManager': ('opt/linux-task-manager/bin/linux-task-manager', 'opt/linux-task-manager'),
    'io.github.Maxdesigna7x.MissionCenterRandy': ('bin/mission-center-randy', 'bin/mission-center-randy', 'lib/mission-center-randy'),
    'code': ('bin/code', 'bin/code', 'opt/vscode'),
    'io.github.Maxdesigna7x.Focotron': ('share/focotron/focotron', 'share/focotron'),
    'com.markopejic.downloader': ('bin/media-downloader', 'bin/media-downloader', 'share/com.markopejic.downloader'),
    'xdm-app': ('opt/xdm-adwaita/xdm-app', 'opt/xdm-adwaita', 'opt/xdm-app-9.0.13'),
    'md': ('bin/md', 'bin/md'),
    'veloz': ('bin/veloz', 'bin/veloz'),
    'ai.artcraft.app': ('bin/artcraft', 'bin/artcraft'),
    'ai.storyteller.artcraft-launcher': ('bin/artcraft-launcher', 'bin/artcraft-launcher'),
}
OVERRIDES = {'ai.storyteller.photocraft': 'photocraft', 'chatgpt': 'chatgpt',
             'io.winspace.Development': 'openxplorer'}


def snapshot(paths):
    result = []
    for path in paths:
        if (not path.is_relative_to(HOME) or path.parent.resolve() != path.parent
                or path.lstat().st_uid != os.getuid() or path.is_mount()
                or (path.is_symlink() and path != LOCAL / 'bin/mission-center-randy')):
            raise ValueError(f'No se puede verificar la ruta {path}')
        stat = path.lstat()
        result.append((path, stat.st_dev, stat.st_ino, stat.st_mtime_ns))
    return result


def trash(entries):
    moved = []
    for entry in entries:
        path = entry[0]
        try:
            if snapshot([path]) != [entry]:
                raise ValueError(f'La ruta cambió durante la operación.\n{path}')
            if not Gio.File.new_for_path(str(path)).trash(None):
                raise ValueError(f'No se pudo mover {path}')
            moved.append(str(path))
        except (ValueError, GLib.Error, OSError) as error:
            extra = '\n\nYa en la papelera, puedes restaurar estos elementos\n' + '\n'.join(moved) if moved else ''
            raise ValueError(f'{error}{extra}') from error


def command(path):
    key = GLib.KeyFile()
    key.load_from_file(str(path), GLib.KeyFileFlags.NONE)
    return GLib.shell_parse_argv(key.get_string('Desktop Entry', 'Exec'))[1]


def local_plan(path):
    snapshot([path])
    args = command(path)
    exe = Path(args[0])
    if path.stem in OVERRIDES:
        binary = OVERRIDES[path.stem]
        system = ROOT / path.name
        if (system.is_file() and (binary in args or '/usr/bin/' + binary in args)
                and query(PAC, '-Qoq', '--', '/usr/bin/' + binary) == query(PAC, '-Qoq', '--', str(system))):
            return 'package', system
    if exe.name in ('google-chrome', 'google-chrome-stable', 'chrome') and any(
            re.fullmatch('--app-id=[a-p]{32}', a) for a in args):
        profile = next((a for a in args if a.startswith('--profile-directory=')), '--profile-directory=Default')
        if not re.fullmatch('--profile-directory=(Default|Profile [0-9]+)', profile):
            raise ValueError('Abre chrome://apps en el perfil de esta aplicación.')
        return 'Chrome', ['/usr/bin/google-chrome-stable', profile, 'chrome://apps']
    if any(Path(a).name in ('wine', 'wine64') for a in args):
        prefix = Path(next((a[11:] for a in args if a.startswith('WINEPREFIX=')), str(HOME / '.wine')))
        if not (prefix.is_relative_to(HOME) and prefix.resolve() == prefix and (prefix / 'system.reg').is_file()
                and Path('/usr/bin/wine').is_file()):
            raise ValueError('No se encontró Wine del sistema o el entorno de esta aplicación. Usa el gestor de Wine con el que se instaló.')
        return 'Wine', [str(prefix)]
    targets = []
    layout = LAYOUTS.get(path.stem)
    if layout and exe == LOCAL / layout[0] and exe.is_file():
        targets = [LOCAL / value for value in layout[1:]]
        if exe.name == 'mission-center-randy' and exe.resolve() != targets[1] / exe.name:
            raise ValueError('Cambió el destino del enlace de Mission Center.')
        if exe.name in ('code', 'media-downloader', 'xdm-app'):
            if str(targets[-1].relative_to(HOME)) not in exe.read_text():
                raise ValueError('El script de inicio cambió. Revisa la instalación.')
        if path.stem == 'xdm-app':
            startup = HOME / '.config/autostart/xdm-app.desktop'
            if startup.exists() and command(startup)[0] == str(exe):
                targets.append(startup)
        if path.stem == 'code' and (LOCAL / 'opt/vscode/data').exists():
            raise ValueError('VS Code contiene datos portátiles. Revísalos antes de desinstalar.')
    elif exe.is_relative_to(HOME) and exe.is_file() and not exe.is_symlink():
        with exe.open('rb') as f:
            magic = f.read(11)
        if magic[:4] == b'\x7fELF' and magic[8:] in (b'AI\x01', b'AI\x02'):
            targets = [exe]
    if targets:
        for other in APPS.rglob('*.desktop'):
            if other == path or not other.is_file():
                continue
            contents = other.read_text(errors='replace')
            if any(re.search(re.escape(str(t)) + r'''(?=[/"'\s]|$)''', contents) for t in targets):
                raise ValueError(f'Otro acceso usa la misma instalación.\n{other.name}')
    return ('local' if targets else 'shortcut'), snapshot([*targets, path])


def handle_local(path, name):
    kind, data = local_plan(path)
    if kind == 'package':
        return data
    if kind in ('Chrome', 'Wine'):
        text = (f'En Chrome, haz clic derecho en «{name}» y elige desinstalar.' if kind == 'Chrome'
                else f'Selecciona «{name}» en el desinstalador de Wine.\n\nEntorno\n{data[0]}')
        if dialog(f'¿Abrir {kind}?', text, 'Abrir'):
            if local_plan(path) != (kind, data):
                raise ValueError('El lanzador cambió.')
            if kind == 'Chrome':
                subprocess.Popen(data)
            else:
                subprocess.Popen(['/usr/bin/wine', 'uninstaller'], env=dict(os.environ, WINEPREFIX=data[0]))
        return
    shortcut = kind == 'shortcut'
    title = f'¿Quitar el acceso a {name}?' if shortcut else f'¿Desinstalar {name}?'
    body = ('No se identificó una instalación independiente. La aplicación seguirá instalada.\n\n' if shortcut else '')
    body += 'Se moverá a la papelera lo siguiente, incluido el contenido de las carpetas\n\n'
    body += '\n'.join(str(row[0]).replace(str(HOME) + '/', '~/', 1) for row in data)
    if path.stem in ('ai.artcraft.app', 'ai.storyteller.artcraft-launcher'):
        body += '\n\nEl actualizador compartido de ArtCraft podría volver a instalar esta aplicación.'
    if dialog(title, body, 'Quitar acceso' if shortcut else 'Desinstalar'):
        if local_plan(path) != (kind, data):
            raise ValueError('La instalación cambió. Vuelve a abrir el menú.')
        trash(data)
        dialog('Acceso retirado' if shortcut else 'Desinstalación completada', 'Puedes restaurar los elementos desde la papelera.')


def main(path):
    try:
        local = path if path.is_relative_to(APPS) else None
        extra = []
        if local:
            name = Gio.DesktopAppInfo.new_from_filename(str(path)).get_name()
            path = handle_local(local, name)
            if not path:
                return
            extra = snapshot([local])
        proposal = plan(path)
        package, version, names = proposal
        name = Gio.DesktopAppInfo.new_from_filename(str(path)).get_name()
        body = f'Se eliminará un paquete\n{version}\n\nAplicaciones incluidas\n' + ', '.join(names or [name])
        body += '\n\nSe conservarán las dependencias y tus archivos personales.'
        if local:
            body += f'\n\nTambién se enviará a la papelera el acceso local\n{local}'
        if not dialog(f'¿Desinstalar {name}?', body, True):
            return
        if plan(path) != proposal or (local and snapshot([local]) != extra):
            raise ValueError('El paquete cambió. Vuelve a abrir el menú para revisarlo.')
        result = subprocess.run(['/usr/bin/pkexec', PAC, '-R', '--noconfirm', '--', package],
                                capture_output=True, text=True, stdin=subprocess.DEVNULL)
        if result.returncode == 126:
            return
        if result.returncode:
            raise ValueError(result.stderr.strip()[:700] or 'No se pudo completar la operación.')
        if extra:
            try:
                trash(extra)
            except ValueError as error:
                return dialog('Paquete eliminado, acceso pendiente', str(error))
        dialog('Desinstalación completada', f'Se eliminó el paquete «{package}».')
    except (ValueError, OSError, subprocess.SubprocessError, GLib.Error, AttributeError) as error:
        dialog('No se pudo desinstalar', str(error))


if __name__ == '__main__':
    GLib.set_application_name('Desinstalar desde Inicio')
    Adw.init()
    main(Path(sys.argv[1]))
