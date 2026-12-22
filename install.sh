#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$(realpath -- "$0")")"
cpu=false
login=false
preview=false
profile=()
for opt in "$@"; do
    case "$opt" in
        --personal) profile=(--personal) ;;
        --cpu) cpu=true ;;
        --login) login=true ;;
        --dry-run) preview=true ;;
        --help|-h) echo 'Uso: ./install.sh [--dry-run] [--personal] [--cpu] [--login]'; exit ;;
        *) echo "Opción desconocida: $opt" >&2; exit 2 ;;
    esac
done
if (( EUID == 0 )); then
    echo 'Ejecuta ./install.sh desde la cuenta del escritorio, sin sudo.' >&2
    exit 1
fi
grep -qx 'ID=arch' /etc/os-release || { echo 'Se necesita Arch Linux.'; exit 1; }
[[ -r packages.txt && -f settings.json && -d files ]] || exit 1
packages=()
while IFS= read -r pkg; do
    # The personal profile can use Terminal, MD and Veloz in place of the base apps.
    if (( ${#profile[@]} )); then
        case "$pkg" in
            ptyxis) [[ -x "$HOME/.local/bin/term" && -f "$HOME/.local/share/applications/term.desktop" ]] && continue ;;
            gnome-text-editor) [[ -x "$HOME/.local/bin/md" && -f "$HOME/.local/share/applications/md.desktop" ]] && continue ;;
            gnome-calculator) [[ -x "$HOME/.local/bin/veloz" && -f "$HOME/.local/share/applications/veloz.desktop" ]] && continue ;;
        esac
    fi
    packages+=("$pkg")
done < packages.txt
if ! command -v cargo >/dev/null || ! command -v rustc >/dev/null; then
    packages+=(rust)
fi
missing=()
for pkg in "${packages[@]}"; do
    if ! pacman -Qq "$pkg" >/dev/null 2>&1; then missing+=("$pkg"); fi
done
echo "Dependencias ausentes (${#missing[@]}): ${missing[*]:-ninguna}"
echo "GNOME 51 · GDM · 9 extensiones · Gris Neutro · Papirus · preferencias de $USER"
echo "Perfil: ${profile[*]:-base} | Randy Monitor se compilará con Cargo"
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
    # Keep any administrator-defined databases and their precedence.
    gdm_profile=/etc/dconf/profile/gdm
    source_profile=$gdm_profile
    if [[ ! -f $source_profile ]]; then source_profile=/usr/share/dconf/profile/gdm; fi
    tmp=$(mktemp -d)
    trap 'rm -rf -- "$tmp"' EXIT
    login_db=/usr/local/share/gnome-gris/login-db
    dconf compile "$tmp/login-db" system/login.d
    if grep -Fqx "file-db:$login_db" "$source_profile"; then
        put "$tmp/login-db" "$login_db" 644
    elif grep -Fqx 'file-db:/usr/share/gdm/greeter-dconf-defaults' "$source_profile"; then
        sed "\|^file-db:/usr/share/gdm/greeter-dconf-defaults$|i file-db:$login_db" "$source_profile" > "$tmp/gdm"
        put "$tmp/login-db" "$login_db" 644
        put "$tmp/gdm" "$gdm_profile" 644
    else
        echo 'Se conserva el perfil de GDM personalizado. El logo puede seguir visible.'
    fi
    put files/.local/share/themes/Gris-Neutro/colores.py /usr/local/share/gnome-gris/colores.py 644
    put system/fondo.png /usr/local/share/gnome-gris/fondo.png 644
    put system/70-gris-neutro.conf /etc/systemd/user/org.gnome.Shell@gdm.service.d/70-gris-neutro.conf 644
fi
if [[ -z ${DBUS_SESSION_BUS_ADDRESS:-} ]]; then
    dbus-run-session -- /usr/bin/python -I desktop.py "${profile[@]}"
else
    /usr/bin/python -I desktop.py "${profile[@]}"
fi
systemctl --user daemon-reload || echo 'El tema se cargará tras reiniciar.'
echo 'Listo. Guarda tus documentos y reinicia para entrar a GNOME.'
