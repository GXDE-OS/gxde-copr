#!/usr/bin/env bash
set -euo pipefail
libdir=$1 jobs=$2 common=$3
. "$common"

install -m644 gxde-dock-neo/COPYING licenses/gxde-dock-neo.COPYING
for library in abseil-cpp material-color-utilities qwindowkit; do
    install -m644 "gxde-dock-neo/lib/3rdparty/$library/LICENSE" "licenses/$library.LICENSE"
done

_cmake gxde-dock-neo -DUSE_VENDORED_LIBS=OFF -DINSTALL_KWIN_PLUGIN=OFF

# StartGXDE and existing clients use the original dock executable and bus name.
install -d "$stage/usr/share/dbus-1/services" "$stage/usr/libexec"
cat > "$stage/usr/libexec/gxde-dock-activate" <<'EOF'
#!/bin/sh
case ":${XDG_CURRENT_DESKTOP:-${XDG_SESSION_DESKTOP:-}}:" in
    *:GXDE:*|*:Deepin:*|*:deepin:*) exec /usr/bin/gxde-dock ;;
esac
exit 1
EOF
chmod 755 "$stage/usr/libexec/gxde-dock-activate"
cat > "$stage/usr/share/dbus-1/services/com.deepin.dde.Dock.service" <<'EOF'
[D-BUS Service]
Name=com.deepin.dde.Dock
Exec=/usr/libexec/gxde-dock-activate
EOF

normalize_stage
