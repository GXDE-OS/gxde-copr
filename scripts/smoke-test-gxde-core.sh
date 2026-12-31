#!/usr/bin/env bash
set -euo pipefail
# Expectations verified against the installed split packages and Arch ground
# truth (startgxde-git / gxde-core-git file lists) on the Fedora VM.

# Core binaries. The session binary is deepin-session (startgxde module);
# there is no "gxde-session" on Arch either.
for executable in startgxde deepin-session deepin-menu gxde-control-center \
                  gxde-launcher gxde-dock gxde-terminal gxde-top-panel rofd \
                  gxde-app-installer gxde-requ gxde-wallpaper-chooser \
                  gxde-lock-classic gxde-lock-neo; do
    command -v "$executable" >/dev/null
done
test "$(rpm -qf --qf '%{NAME}' /usr/bin/gxde-dock)" = gxde-dock-neo

# deepin-daemon service binaries (under /usr/lib by design, not on PATH)
test -x /usr/lib/deepin-daemon/dde-session-daemon
test -x /usr/lib/deepin-daemon/dde-system-daemon

# Shared libraries actually produced by the split groups
for module in gxde-network-utils-qt6 gxde-bernese-qt6 rofd_ffi dfm6-io \
              dfm6-search deepin-pdfium; do
    found=
    for lib in "/usr/lib64/lib${module}.so"* "/usr/lib/lib${module}.so"*; do
        if [[ -e $lib ]]; then found=1; break; fi
    done
    if [[ -z $found ]]; then
        echo "smoke: missing shared library lib${module}.so*" >&2
        exit 1
    fi
done

# Theme / artwork
test -d /usr/share/icons/gxde
test -d /usr/share/wallpapers/deepin
wallpaper=/usr/share/wallpapers/deepin/TheSourceofDeepin.jpg
read -r wallpaper_digest _ < <(printf '%s' "$wallpaper" | md5sum)
test -s "/var/cache/image-blur/$wallpaper_digest.jpg"
ls /usr/share/glib-2.0/schemas/*.gschema.xml >/dev/null 2>&1
ls /usr/share/glib-2.0/schemas/ | grep -q deepin

# GXDE is Wayland-only on Fedora.  startgxde upstream still installs the old
# Deepin X11 entry, but the gxde-daemon package must remove it.  The supported
# gxde-flakewm.desktop entry ships in the separate flakewm package.
test ! -e /usr/share/xsessions/deepin.desktop
test -f /usr/share/wayland-sessions/gxde-flakewm.desktop

# The locker is installed as a core component, but its XDG autostart must be
# limited to GXDE/startgxde rather than leaking into Plasma or GNOME.
test -x /usr/libexec/gxde-lock-guard
grep -Fqx 'OnlyShowIn=GXDE;Deepin;' /etc/xdg/autostart/gxde-lock.desktop
! grep -Eq '^OnlyShowIn=.*(KDE|GNOME)' /etc/xdg/autostart/gxde-lock.desktop

# Polkit
test -d /usr/share/polkit-1/actions

# DBus services
test -d /usr/share/dbus-1/services
test -d /usr/share/dbus-1/system-services

# systemd units from deepin-daemon
test -d /usr/lib/systemd/system

# rofd
test -f /usr/bin/rofd
test -f /usr/share/applications/rofd.desktop
test -f /usr/share/icons/hicolor/256x256/apps/rofd.png

# gxde-daemon
test -d /usr/libexec/gxde-daemon
test -x /usr/libexec/gxde-daemon/dock/gxde-dock-daemon

# Lock file (shipped as %doc by every split group package).  Read it from the
# mandatory gxde-lock component: unchanged split packages can legitimately
# retain the lock snapshot from the build that produced their current RPM.
python3 - <<'PY'
import json
from pathlib import Path
lock = json.loads(Path('/usr/share/doc/gxde-lock/upstream-lock.json').read_text())
assert 'gxde-lock' in lock['components']
assert 'gxde-lock' in lock['groups']
# Branch-pinned modules must record their branch.
for name in ('gxde-sni-server', 'gxde-top-panel-plugins', 'gxde-file-manager',
             'gxde-terminal', 'rofd'):
    assert lock['components'][name].get('branch'), f'{name} missing branch'
PY
