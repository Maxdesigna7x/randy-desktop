#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$(realpath -- "$0")")"
cpu=false
login=false
preview=false
for opt in "$@"; do
    case "$opt" in
        --cpu) cpu=true ;;
        --login) login=true ;;
        --dry-run) preview=true ;;
        --help|-h) echo 'Uso: ./install.sh [--dry-run] [--cpu] [--login]'; exit ;;
        *) echo "Opción desconocida: $opt" >&2; exit 2 ;;
    esac
done
if (( EUID == 0 )); then
    echo 'Ejecuta ./install.sh desde la cuenta del escritorio, sin sudo.' >&2
    exit 1
fi
grep -qx 'ID=arch' /etc/os-release || { echo 'Se necesita Arch Linux.'; exit 1; }
[[ -r packages.txt && -f settings.json && -d files ]] || exit 1
mapfile -t packages < packages.txt
missing=()
for pkg in "${packages[@]}"; do
    if ! pacman -Qq "$pkg" >/dev/null 2>&1; then missing+=("$pkg"); fi
done
echo "Dependencias ausentes (${#missing[@]}): ${missing[*]:-ninguna}"
echo "GNOME 51 · GDM · 8 extensiones · Gris Neutro · Papirus · preferencias de $USER"
echo "Control de CPU: $cpu | Tema del acceso GDM: $login"
if "$preview"; then
    LC_ALL=C pacman -Si gnome-shell | sed -n '1,4p'
    exit 0
fi
admin() {
    if command -v sudo >/dev/null && [[ ${USE_SU:-0} != 1 ]]; then
        sudo "$@"
    else
        local command_line
        printf -v command_line '%q ' "$@"
        su -s /bin/bash -c "$command_line" root
    fi
}
if (( ${#missing[@]} )); then
    admin pacman -Syu --needed "${packages[@]}"
fi
version=$(LC_ALL=C gnome-shell --version)
[[ $version =~ Shell[[:space:]]51([.]|$) ]] || {
    echo "Se detectó $version. Se requiere GNOME 51. No se aplicaron temas ni extensiones." >&2
    exit 1
}
# No sustituir otro gestor gráfico o de red.
if [[ ! -L /etc/systemd/system/display-manager.service ]]; then
    admin systemctl enable gdm.service
elif [[ $(readlink -f /etc/systemd/system/display-manager.service) != */gdm.service ]]; then
    echo 'Se conserva tu gestor de acceso. Selecciona GNOME al iniciar sesión.'
fi
if ! systemctl is-enabled --quiet NetworkManager.service; then
    if systemctl is-enabled --quiet systemd-networkd.service dhcpcd.service connman.service ||
       systemctl is-active --quiet systemd-networkd.service dhcpcd.service connman.service iwd.service; then
        echo 'Se conserva tu configuración de red actual.'
    else
        admin systemctl enable NetworkManager.service
    fi
fi
if [[ $(systemctl get-default) == multi-user.target ]]; then
    admin systemctl set-default graphical.target
fi
put() {
    if ! cmp -s "$1" "$2"; then
        admin install -D -b -S ".bak-$(date +%s)" -m "$3" "$1" "$2"
    fi
}
if "$cpu"; then
    put system/resource-sidebar-cpu /usr/local/libexec/resource-sidebar-cpu 755
    put system/local.resource-sidebar.cpu.policy /usr/share/polkit-1/actions/local.resource-sidebar.cpu.policy 644
fi
if "$login"; then
    put files/.local/share/themes/Gris-Neutro/colores.py /usr/local/share/gnome-gris/colores.py 644
    put system/fondo.png /usr/local/share/gnome-gris/fondo.png 644
    put system/70-gris-neutro.conf /etc/systemd/user/org.gnome.Shell@gdm.service.d/70-gris-neutro.conf 644
fi
if [[ -z ${DBUS_SESSION_BUS_ADDRESS:-} ]]; then
    dbus-run-session -- /usr/bin/python -I desktop.py
else
    /usr/bin/python -I desktop.py
fi
systemctl --user daemon-reload || echo 'El tema se cargará tras reiniciar.'
echo 'Listo. Guarda tus documentos y reinicia para entrar a GNOME.'
