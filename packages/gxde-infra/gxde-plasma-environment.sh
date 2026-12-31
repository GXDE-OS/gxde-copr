# Plasma imports its startup environment into the user manager before launching
# plasmashell. Override a Deepin theme left there by the previous GXDE session.
case ${QT_QPA_PLATFORMTHEME:-} in
    deepin)
        export QT_QPA_PLATFORMTHEME=kde
        ;;
    '')
        if systemctl --user show-environment 2>/dev/null | grep -Fxq 'QT_QPA_PLATFORMTHEME=deepin'; then
            export QT_QPA_PLATFORMTHEME=kde
        fi
        ;;
esac
