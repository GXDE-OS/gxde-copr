#!/usr/bin/env bash
# gxde-screensaver: deepin-screensaver (Qt6) + gxde-time-screensaver (Qt5).
set -euo pipefail
libdir=$1 jobs=$2 common=$3
. "$common"

_qmake qmake-qt5 gxde-time-screensaver
_cmake deepin-screensaver -DQT_VERSION_MAJOR=6 -DVERSION="$(_ver deepin-screensaver)" \
    -DAPP_VERSION="$(_ver deepin-screensaver)"

# Keep the upstream Arch module list and use Fedora's XScreenSaver libexec path.
module_dir="$stage/usr/lib/deepin-screensaver/modules"
read -r modules < <(sed -n 's/^for ss in \(.*\); do$/\1/p' \
    deepin-screensaver/debian/deepin-screensaver-xscreensaver-data.postinst)
for module in $modules; do
    target="/usr/libexec/xscreensaver/$module"
    test -x "$target"
    ln -sfn "$target" "$module_dir/$module"
done

normalize_stage
