#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
TEST_HOME=$(mktemp -d)
trap 'rm -rf -- "$TEST_HOME"' EXIT
export CARGO_HOME="${CARGO_HOME:-$HOME/.cargo}" RUSTUP_HOME="${RUSTUP_HOME:-$HOME/.rustup}"
export HOME="$TEST_HOME" GIO_USE_VFS=local
export XDG_CONFIG_HOME=$HOME/.config XDG_DATA_HOME=$HOME/.local/share XDG_RUNTIME_DIR=$HOME/run
mkdir -m700 "$XDG_RUNTIME_DIR"
unset DBUS_SESSION_BUS_ADDRESS DCONF_PROFILE G_RESOURCE_OVERLAYS
export XDG_CURRENT_DESKTOP=GNOME XDG_MENU_PREFIX=gnome-
cargo test --locked --manifest-path monitor/Cargo.toml --target-dir "$HOME/rust-tests"
dbus-run-session -- bash -ec '
mkdir -p "$HOME/.config/gtk-4.0"
echo original > "$HOME/.config/gtk-4.0/gtk.css"
dconf write /org/gnome/desktop/interface/clock-show-weekday false
dconf dump / > "$HOME/before"
python -I desktop.py
dconf dump / > "$HOME/one"
test -e "$HOME/.local/share/gnome-shell/extensions/arcmenu@arcmenu.com/schemas/gschemas.compiled"
extensions="$HOME/.local/share/gnome-shell/extensions"
test -f "$extensions/arc-uninstall@randy.local/remove.py"
test -x "$extensions/resource-sidebar@randy.local/randy-monitor"
python -I "$extensions/resource-sidebar@randy.local/collector.py" --samples 2 > "$HOME/frames"
test "$(wc -l < "$HOME/frames")" -eq 2
grep -q frequency_ghz "$HOME/frames"
first=$(echo "$HOME"/.local/state/randy-desktop/backup-*)
python -I desktop.py
dconf dump / > "$HOME/two"
diff "$HOME/one" "$HOME/two"
python -I desktop.py --restore "$first"
dconf dump / > "$HOME/after"
diff "$HOME/before" "$HOME/after"
grep -qx original "$HOME/.config/gtk-4.0/gtk.css"
python -I tests/personal.py
echo OK'
