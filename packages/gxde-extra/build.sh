#!/usr/bin/env bash
# Build one pinned optional GXDE application in the RPM working tree.
set -euo pipefail
name=$1 tag=$2 libdir=$3 jobs=$4
stage="$PWD/stage"
mkdir -p "$stage" "$PWD/toolbin"

# Fedora installs Qt linguist binaries with explicit version suffixes.
ln -sf /usr/bin/lrelease-qt6 "$PWD/toolbin/lrelease"
ln -sf /usr/bin/lupdate-qt6 "$PWD/toolbin/lupdate"
ln -sf /usr/bin/lconvert-qt6 "$PWD/toolbin/lconvert"
if [[ $name == gxde-clone ]]; then
    ln -sf /usr/bin/lrelease-qt5 "$PWD/toolbin/lrelease"
    ln -sf /usr/bin/lupdate-qt5 "$PWD/toolbin/lupdate"
fi
install -m 0755 deepin-policy-ts-convert "$PWD/toolbin/deepin-policy-ts-convert"
install -m 0755 deepin-desktop-ts-convert "$PWD/toolbin/deepin-desktop-ts-convert"
export PATH="$PWD/toolbin:$PATH"

# Upstream translation scripts use Arch/Debian absolute paths. Rewrite only
# the extracted build tree to point at the RPM-local toolbin counterparts.
while IFS= read -r -d '' script; do
    sed -i \
        -e "s#/usr/lib/qt6/bin/#$PWD/toolbin/#g" \
        -e "s#/usr/lib/qt5/bin/#$PWD/toolbin/#g" \
        -e "s#/usr/lib/x86_64-linux-gnu/qt6/bin/#$PWD/toolbin/#g" \
        -e "s#/usr/lib/x86_64-linux-gnu/qt5/bin/#$PWD/toolbin/#g" \
        -e "s#/usr/bin/deepin-desktop-ts-convert#$PWD/toolbin/deepin-desktop-ts-convert#g" \
        "$script"
done < <(find upstream -type f \( -name '*.sh' -o -name '*.py' \) -print0)

if [[ $name == gxde-calendar ]]; then
    # Preserve Fedora hardening flags that upstream's unconditional set discards.
    sed -i 's#set(CMAKE_CXX_FLAGS "-g -Wall")#set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -g -Wall")#' upstream/CMakeLists.txt
fi
if [[ $name == gxde-ocr ]]; then
    # Bundled OpenCV and ncnn use Fedora's lib64 GNUInstallDirs default.
    sed -i 's#build/install/lib/#build/install/lib64/#g' upstream/src/CMakeLists.txt
fi
if [[ $name == libimageeditor || $name == libimageeditor6 ]]; then
    # Keep Fedora's flags and avoid overriding shared-library PIC with PIE under LTO.
    sed -i -E -e 's/set\((CMAKE_C(X{2})?_FLAGS) "-fPIC"\)/set(\1 "${\1} -fPIC")/' \
        -e 's/ -fPIE / /g' \
        upstream/CMakeLists.txt upstream/libimageviewer/libimageviewer.cmake \
        upstream/libimagevisualresult/libimagevisualresult.cmake
fi

case "$name" in
    gxde-ai-core)
        tar -xf "$5" -C "$stage" usr
        ;;
    fcitx5-theme-deepin)
        install -d "$stage/usr/share/fcitx5/themes"
        cp -a upstream/{deepin-dark,deepin-light} "$stage/usr/share/fcitx5/themes/"
        ;;
    gxde-deepin-gettext-tools)
        make -C upstream PREFIX=/usr DESTDIR="$stage" install
        ;;
    gxde-downloader-neo)
        cp -a upstream/src/. "$stage/"
        ;;
    gxde-hardware-viewer)
        make -C upstream build -j "$jobs"
        make -C upstream install DESTDIR="$stage"
        ;;
    gxde-boot-maker|gxde-filetransfer|gxde-image-viewer|gxde-music|gxde-screen-recorder|gxde-voice-recorder)
        if [[ $name == gxde-music ]]; then
            (cd upstream/src/music-player && ./update-translation.sh)
        fi
        qmake_opts=(PREFIX=/usr CONFIG+=no_qt_rpath CONFIG+=nostrip
                    "QMAKE_CFLAGS_RELEASE=$CFLAGS" "QMAKE_CXXFLAGS_RELEASE=$CXXFLAGS"
                    "QMAKE_LFLAGS_RELEASE=$LDFLAGS" "LIB_INSTALL_DIR=$libdir"
                    "DEFINES+=VERSION=$tag")
        if [[ $name == gxde-music ]]; then qmake_opts+=(BUNDLED_MPRIS=1); fi
        if [[ $name == gxde-screen-recorder ]]; then
            qmake_opts+=("VERSION=$tag" "VERSION_UPSTREAM=$tag")
            qmake_opts+=("INCLUDEPATH+=/usr/include/ffmpeg")
        fi
        (cd upstream && qmake6 "${qmake_opts[@]}" && make -j "$jobs" &&
         make INSTALL_ROOT="$stage" install)
        if [[ $name == gxde-music ]]; then
            rm -rf "$stage/usr/include" "$stage/usr/lib/pkgconfig" \
                "$stage/usr/lib64/pkgconfig" "$stage/usr/lib/qt6" "$stage/usr/lib64/qt6"
        fi
        ;;
    *)
        cmake_opts=(-DCMAKE_BUILD_TYPE=None -DCMAKE_INSTALL_PREFIX=/usr
                    "-DCMAKE_INSTALL_LIBDIR=${libdir#/usr/}"
                    -DBUILD_TESTING=OFF "-DVERSION=$tag" "-DAPP_VERSION=$tag"
                    "-DQt6_LRELEASE_EXECUTABLE=$PWD/toolbin/lrelease")
        case "$name" in
            gxde-ai-see)
                tar -xf "$5" usr/lib/gxde-ai-see/memory
                install -d "$PWD/npm-cache"
                tar -xf "$6" -C "$PWD/npm-cache"
                export npm_config_cache="$PWD/npm-cache" npm_config_offline=true
                cmake_opts+=("-DGXDE_PACKAGED_MEMORY_DIR=$PWD/usr/lib/gxde-ai-see/memory"
                             -DCMAKE_SKIP_INSTALL_RPATH=ON -DCMAKE_INSTALL_LIBEXECDIR=/usr/libexec)
                ;;
            dtkmultimedia)
                install -d "$PWD/pkgconfig"
                cat > "$PWD/pkgconfig/opencv_mobile.pc" <<EOF
Name: opencv_mobile
Description: Compatibility name for Fedora OpenCV
Version: $(pkg-config --modversion opencv4)
Requires: opencv4
EOF
                export PKG_CONFIG_PATH="$PWD/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
                cmake_opts+=(-DBUILD_DOCS=OFF -DBUILD_EXAMPLES=OFF
                             -DDTK_ENABLE_TABLERECOGNIZER=ON -DCMAKE_SKIP_INSTALL_RPATH=ON)
                ;;
            libimageeditor)
                cmake_opts+=(-DCMAKE_DISABLE_FIND_PACKAGE_Qt6=ON
                             -DCMAKE_POSITION_INDEPENDENT_CODE=ON -DCMAKE_POLICY_VERSION_MINIMUM=3.5)
                ;;
            libimageeditor6)
                cmake_opts+=(-DCMAKE_POSITION_INDEPENDENT_CODE=ON -DCMAKE_POLICY_VERSION_MINIMUM=3.5)
                ;;
            deepin-home)
                cmake_opts+=(-DCMAKE_INSTALL_SYSCONFDIR=/etc -DCMAKE_SKIP_INSTALL_RPATH=ON)
                ;;
            gxde-clone) cmake_opts+=(-DDISABLE_DFM_PLUGIN=YES) ;;
            gxde-mail)
                (cd upstream && sh lib/make-mailsync "$PWD/../mailsync-build" "$jobs")
                # The bundled libraries are static and the shared ones use Fedora's system paths.
                chrpath --delete "$PWD/mailsync-build/mailsync/mailsync"
                cmake_opts+=(-DGXDE_MAIL_GXTK=SYSTEM -DCMAKE_INSTALL_SYSCONFDIR=/etc
                             "-DGXDE_MAIL_MAILSYNC=$PWD/mailsync-build/mailsync/mailsync")
                ;;
            gio-qt6) cmake_opts+=(-DBUILD_UTILS=OFF -DBUILD_DOCS=OFF) ;;
            libimagevisualresult6) cmake_opts+=(-DSUPPORT_QT6=ON) ;;
            gxde-reader) cmake_opts+=("-DCMAKE_CXX_FLAGS=$CXXFLAGS -include cstdint") ;;
            gxde-log-viewer|gxde-reader|gxde-roller)
                cmake_opts+=(-DCMAKE_SAFETYTEST_ARG=CMAKE_SAFETYTEST_ARG_OFF) ;;
        esac
        if [[ $name == gxde-roller ]]; then
            cmake_opts+=("-DCOMPRESSOR_PLUGIN_PATH=$libdir/deepin-compressor/plugins")
        fi
        cmake_source=upstream
        if [[ $name == libimageeditor6 ]]; then
            # The Qt 6 filters already belong to libimagevisualresult6.
            mkdir -p cmake-source
            cat > cmake-source/CMakeLists.txt <<'CMAKE'
cmake_minimum_required(VERSION 3.16)
project(gxde-imageviewer6-wrapper LANGUAGES C CXX)
include_directories("${CMAKE_CURRENT_SOURCE_DIR}/../upstream")
add_subdirectory("../upstream/libimageviewer" libimageviewer)
CMAKE
            # Enter the upstream Qt 6 recipe directly to avoid its unconditional Qt 5 build.
            printf 'include(libimageviewer-qt6.cmake)\n' > upstream/libimageviewer/CMakeLists.txt
            cmake_source=cmake-source
        fi
        if [[ $name == libimagevisualresult6 ]]; then
            # The upstream subdirectory is not a standalone CMake project.
            mkdir -p cmake-source
            cat > cmake-source/CMakeLists.txt <<'CMAKE'
cmake_minimum_required(VERSION 3.16)
project(gxde-imagevisualresult6-wrapper LANGUAGES C CXX)
add_subdirectory("../upstream/libimagevisualresult" libimagevisualresult)
CMAKE
            cmake_source=cmake-source
        fi
        cmake -S "$cmake_source" -B build -G Ninja "${cmake_opts[@]}"
        cmake --build build --parallel "$jobs"
        DESTDIR="$stage" cmake --install build
        if [[ $name == deepin-home ]]; then
            rm -rf "$stage$libdir/libQtDeepinHomeAPI.a" "$stage$libdir/cmake/QtDeepinHomeAPI" \
                "$stage/etc/skel"
        fi
        if [[ $name == gio-qt6 ]]; then
            rm -f "$stage$libdir"/libgio-qt.so* "$stage$libdir/pkgconfig/gio-qt.pc"
        fi
        if [[ $name == libimagevisualresult6 ]]; then
            rm -f "$stage$libdir"/libimagevisualresult.so* \
                "$stage$libdir/pkgconfig/libimagevisualresult.pc"
            rm -rf "$stage/usr/include/libimagevisualresult" \
                "$stage/usr/share/libimagevisualresult"
        fi
        ;;
esac

if [[ $name == gxde-mail ]]; then
    rm -r "$stage/usr/share/doc/gxde-mail"
fi
case "$name" in
    dde-clipboard) desktop=gxde-clipboard ;;
    gxde-mail) desktop=gxde-mail-daemon ;;
    *) desktop= ;;
esac
if [[ -n $desktop ]]; then
    desktop="$stage/etc/xdg/autostart/$desktop.desktop"
    sed -i '/^OnlyShowIn=/d; /^\[Desktop Entry\]$/a OnlyShowIn=GXDE;Deepin;' "$desktop"
    grep -Fqx 'OnlyShowIn=GXDE;Deepin;' "$desktop"
fi

# Arch/Debian installs may hardcode /usr/lib or a multiarch subdirectory.
mkdir -p "$stage$libdir"
for triplet in x86_64-linux-gnu aarch64-linux-gnu; do
    if [[ -d $stage/usr/lib/$triplet ]]; then
        cp -a "$stage/usr/lib/$triplet/." "$stage$libdir/"
        rm -rf "$stage/usr/lib/$triplet"
    fi
done
if [[ $libdir != /usr/lib && -d $stage/usr/lib ]]; then
    for path in "$stage/usr/lib/"*.so "$stage/usr/lib/"*.so.* \
                "$stage/usr/lib/qt6" "$stage/usr/lib/pkgconfig"; do
        [[ -e $path || -L $path ]] || continue
        mv "$path" "$stage$libdir/"
    done
fi
if [[ -d $stage/usr/sbin ]]; then
    mkdir -p "$stage/usr/bin"
    cp -a "$stage/usr/sbin/." "$stage/usr/bin/"
    rm -rf "$stage/usr/sbin"
fi
