#!/usr/bin/env bash
# gxde-artwork: themes, icons, wallpapers, sounds, account faces, defaults.
set -euo pipefail
libdir=$1 jobs=$2 common=$3
. "$common"

make -C gxde-icon-theme

make -C gxde-account-faces install DESTDIR="$stage"
chmod 775 "$stage/var/lib/AccountsService" "$stage/var/lib/AccountsService/icons"
install -d "$stage/usr/share/icons"
cp -a gxde-icon-theme/{gxde,deepin,gxde-dark,gxde-Sea} "$stage/usr/share/icons/"
make -C deepin-gtk-theme install DESTDIR="$stage"
cp -a gxde-artwork/etc "$stage/"
install -d "$stage/usr/share/wallpapers/deepin" "$stage/var/cache/image-blur"
cp -a gxde-wallpapers/deepin "$stage/usr/share/wallpapers/"
cp -a gxde-wallpapers/deepin-community/. gxde-wallpapers/deepin-solidwallpapers/. \
    "$stage/usr/share/wallpapers/deepin/"
# ImageBlur looks up the MD5 of the installed absolute path and keeps the
# source extension. Include community wallpapers and solid colors, too.
for wallpaper in "$stage"/usr/share/wallpapers/deepin/*.{jpg,jpeg,png}; do
    [[ -f "$wallpaper" ]] || continue
    read -r digest _ < <(printf '%s' "${wallpaper#"$stage"}" | md5sum)
    magick "$wallpaper" -blur 0x30 "$stage/var/cache/image-blur/$digest.${wallpaper##*.}"
done
make -C gxde-default-settings install DESTDIR="$stage"
# gxde-default-settings-tuning extras (debian/install in AUR)
install -Dm644 gxde-default-settings/tuning/cups-filters/*.pdf \
    -t "$stage/usr/share/deepin-default-settings/cups-filters/"
install -Dm644 gxde-default-settings/tuning/google-chrome/*.tar \
    -t "$stage/usr/share/deepin-default-settings/google-chrome/"
install -Dm644 gxde-default-settings/tuning/fcitx/*.png \
    -t "$stage/usr/share/deepin-default-settings/fcitx/"
make -C gxde-sound-theme install DESTDIR="$stage"

# /usr/share/applications/mimeapps.list is owned by shared-mime-info on
# Fedora (distribution-managed defaults); drop our copy to avoid the file
# conflict, mirroring the /etc config-filtering policy.
rm -f "$stage/usr/share/applications/mimeapps.list"

normalize_stage
