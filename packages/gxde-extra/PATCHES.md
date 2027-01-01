# gxde-extra 源码修改登记

源码按选定的上游发布标签锁定。

## 补齐 Arch 二进制仓库组件

- **DTK Multimedia / OCR / Table Recognizer** 使用 GXDE 标签 `6.0.5-arch2`。Arch 在标签之后的四笔提交只调整 `arch/PKGBUILD`，源码相同。Fedora 使用 Arch 也采用的 `opencv_mobile` pkg-config 兼容名，指向系统 OpenCV，并链接 Fedora ONNX Runtime。源码补丁 `dtkmultimedia-6.0.5-arch2-ncnn-extractor.patch` 移除新版 ncnn 已删除的 per-extractor Vulkan API 调用，沿用网络实例上的设备配置。RPM 将三个运行库和各自的开发文件拆开。补丁 `dtkmultimedia-6.0.5-arch2-mpv-soname.patch` 让 Fedora 使用系统 libmpv 的 SONAME 2，并显式声明播放器和相机用动态加载取得的运行依赖。若上游兼容当前 ncnn 和 libmpv ABI，复查并移除对应补丁。
- **Image Editor** 锁定 GXDE 标签 `6.5.1`。Qt5 RPM 使用上游 Qt5 配方。Qt6 RPM 直接调用上游 viewer 子目录的 Qt6 配方并补上其源码包含路径，现有 `libimagevisualresult6` 继续提供 Qt6 滤镜，避免重复安装相同 SONAME。两个包均保留 Fedora 的调试和加固编译参数，移除共享库代码中的 `-fPIE`，避免它在 Fedora LTO 下覆盖 `-fPIC`。构建后拆开发文件。
- **GXDE AI Core** 锁定官方 `1.0.3-beta3`，封装该发布的两架构 Node SEA 产物，不二次 strip。**GXDE AI See** 锁定官方 `1.1.0-beta2`，GUI 和 Wayland 客户端在 Fedora 原生重编，避免复用与 Fedora Qt 私有 ABI 不兼容的 Arch GUI。源码补丁 `gxde-ai-see-1.1.0-beta2-packaged-memory.patch` 允许从同标签校验过的发布产物导入 Java AOT 内存组件，默认路径仍由上游 Gradle 构建。Node Web UI 依赖准备时按 lockfile 下载，COPR 构建使用离线缓存。更新任一 AI 包时同时核对源码标签和两份发布资产的 SHA256；资产在锁文件中手动更新。
- **Deepin Home** 延续 Arch 丢弃内部静态 API 的做法，并移除向 `/etc/skel/Desktop` 全局写入快捷方式的安装项，保留应用菜单入口和按需 D-Bus 服务。
- **Liferaft、Fcitx5 主题和 Gettext 工具** 使用锁定的 GXDE 上游标签。Liferaft 保留 GXDE K9 的会话监控任务。主题与翻译工具作为独立可选包发布。

## 既有源码补丁

- `gxde-music` 4.0.2：`gxde-music-4.0.2-add-missing-ui-theme-token.patch`
  补入上游提交 `e88aaac3` 引用、但没有加入仓库的
  `src/music-player/view/uithemetoken.h`。该标签内十个源文件使用
  `UiToken::*`，导致 COPR 11270762 在首个包含点直接编译失败。补丁只定义
  已被调用的尺寸常量和基于当前 Qt palette 的前景、背景、强调色函数，
  不引入 tag 之后的代码。上游正式标签包含等价头文件或移除这些引用后，
  应删除此补丁。
- `gxde-calculator` 6.6.2：COPR 11624224 中 `src/math/hmath.cpp` 从错误的相对路径
  引入 `3rdparty/core/settings.h`。`gxde-calculator-6.6.2-settings-header.patch`
  仅修正这一行，适用于 6.6.2。上游正式标签修复路径后删除。
- `gxde-screen-recorder` 7.0.3-gxde4：COPR 11624283 在 Qt 6.12 中编译
  `src/main_window.cpp` 时缺少 `QPainterPath` 的完整定义。
  `gxde-screen-recorder-7.0.3-gxde4-painter-path.patch` 只补一条头文件引用。
  上游正式标签加入该头文件后删除。

## 构建树内修改

`build.sh` 在 RPM `%build` 中仅修改解包后的构建树，不回写上游仓库：

- 对 `upstream/**/*.sh` 与 `upstream/**/*.py` 内硬编码的 `/usr/lib/qt6/bin/`、
  `/usr/lib/qt5/bin/`、`/usr/lib/x86_64-linux-gnu/qt6/bin/`、
  `/usr/lib/x86_64-linux-gnu/qt5/bin/` 和 `/usr/bin/deepin-desktop-ts-convert`
  路径进行字符串替换，改为当前构建目录的 `toolbin/`。Fedora 的 Qt6 工具以
  `lrelease-qt6`（Qt5 为 `lrelease-qt5`）等名称安装，不提供这些 Arch/Debian
  路径。Boot Maker 的 `src/tools/translate_generation.py` 是必须覆盖的 Python
  脚本（COPR 11177680 暴露）；
  `deepin-desktop-ts-convert` 则从 `gxde-infra` 锁定的
  `deepin-gettext-tools` 正式 tag 中提取，作为 SRPM Source105 携带。
  同源的 `deepin-policy-ts-convert` 作为 Source104 携带。
  当上游改用可配置的工具路径或 Fedora 提供相同路径时，可移除此替换。

`gio-qt6` 0.0.16-2 将头文件、`.pc` 和链接器用的 `.so` 符号链接移到
`gio-qt6-devel`，实际运行库仍由 `gio-qt6` 提供。
旧包中的 `.pc` 使日志查看器间接拉入 Qt6 和 glibmm 开发包；此次只调整 RPM 拆包。
`gxde-font-manager` 2.0.2-2 同样将安装器库的头文件和 `.pc` 移到
`gxde-font-manager-devel`，Fontconfig 和 FreeType 继续通过共享库依赖提供。
日志查看器插件 SDK 和图像分析库的头文件、pkg-config 元数据也拆入各自的
`-devel` RPM，原有运行库和插件仍由各自的运行包提供。
音乐播放器和阅读器安装的链接器符号链接同样拆入 `-devel`。
剪贴板的 XDG 自动启动仅用于 GXDE/Deepin 会话。

`gxde-mail` 使用已打包的 GXTK7，构建时由上游 `lib/make-mailsync` 离线编译
正式标签附带的 MailSync 源码。邮件守护进程只在 GXDE/Deepin 自动启动，其他桌面上
可从客户端按需启动。COPR 11634919 中 MailSync 带有上游 `/opt/openssl/lib` 和
临时构建目录的 RUNPATH，打包前用 `chrpath --delete` 移除，动态库由 Fedora 提供。
以上为 RPM 构建和安装配置，无新增源码补丁。

其余 Fedora 路径、依赖和构建选项适配在 spec 与 `build.sh` 中实现；
Picker 首轮 COPR 构建 11177678 缺少 `Qt6GuiPrivateConfig.cmake`，Release 2
仅补 `qt6-qtbase-private-devel` 构建依赖，没有修改上游源码。
Clipboard 首轮 11177679 同样缺 Qt6GuiPrivate，Release 2 加相同依赖。
Clone 首轮 11177684 缺 Qt5 私有头 `private/qiodevice_p.h`，且翻译阶段缺
`lrelease` 和 Perl XML 模块；Release 2 增加 `qt5-qtbase-private-devel`、
`perl-XML-LibXML`、`perl-Config-Tiny`，Qt5 构建时将 toolbin 指向
`lrelease-qt5`。这些均不修改上游 C++ 源码。
如后续必须增添其他源码修改，需在这里记下涉及的包、tag、修改原因与移除条件，
并向用户报告。

- `gxde-calendar` 6.0.3：在构建树的根 `CMakeLists.txt`，将
  `set(CMAKE_CXX_FLAGS "-g -Wall")` 改为追加 `-g -Wall`。原写法丢弃 Fedora
  `%set_build_flags` 中的 PIC/PIE 参数，COPR 11177681 的 aarch64 链接失败。
  上游保留调用者 CMake flags 后可移除。
- `gxde-ocr` 2.0.1：在构建树的 `src/CMakeLists.txt`，将捆绑 OpenCV 和
  ncnn 静态库路径中的 `build/install/lib/` 改为 `build/install/lib64/`。
  Fedora 45 的 `GNUInstallDirs` 将它们安装到 `lib64`，COPR 11177694
  因此找不到 `libopencv_world.a`。上游使用 `CMAKE_INSTALL_LIBDIR` 而非
  写死 `lib` 后可移除。
- `dde-clipboard` 6.6.2：在构建树的根 `CMakeLists.txt` 将
  `/usr/lib/qt6/bin/qdbusxml2cpp` 改为 `/usr/bin/qdbusxml2cpp-qt6`。
  Fedora 45 的 `qt6-qtbase-devel` 提供后者；COPR 11177954 因前者
  不存在，未生成 `clipboard_adaptor.h`。7.0.1 已改用 Qt CMake 的
  `qt6_add_dbus_adaptor`，因此移除该替换。
- `gxde-log-viewer` 6.5.42：在构建树的
  `3rdparty/DocxFactory/include/DocxFactory/zip/FileInfo.h`、
  `3rdparty/DocxFactory/src/opc/OpcImageFile.cpp`、
  `3rdparty/DocxFactory/src/zip/UnzipFile.cpp`、
  `3rdparty/libxlsxwriter/include/xlsxwriter/packager.h` 中，
  将 `minizip/zip.h`、`minizip/unzip.h` 引用改为项目自带头文件。
  COPR 11177972 混用系统与捆绑 minizip 头文件导致类型重定义。
  上游在 6.5.45 改用自身的 ZipWriter、XlsxWriter 和 DocxWriter，
  已移除捆绑副本及对应的 RPM 构建阶段源码改写。

`gxde-reader` 6.6.2 的捆绑 PDFium 有多个头文件缺少 `<cstdint>`；
最初只修改 `annotation_flags.h`，COPR 11177947 暴露其他同类位置后已
撤回该构建树修改，改用 CMake 编译参数 `-include cstdint`，不再修改源码。

其他本轮调整只涉及 RPM 构建依赖和 qmake 参数：加入 `gio-qt6` 0.0.16
作为 Clipboard、Log Viewer 的依赖；修正 ICU、KF6 Syntax Highlighting、
Qt6 Multimedia/StateMachine、CUPS、libva、PyQt6、Wayland 私有头等 Fedora
开发包名称；Screen Recorder 通过 qmake 传入 Fedora FFmpeg 头文件目录。
这些没有修改上游源码。

`libimagevisualresult6` 也来自 `linuxdeepin/image-editor` 6.5.2 正式 tag；
以 RPM 生成的外层 CMake 包装工程构建 `libimagevisualresult` 子目录，
RPM 只保留 Qt6 库、头文件和数据。该子目录本身没有独立的
`cmake_minimum_required`，COPR 11178013 因此不能直接作为顶层工程配置。
其 CMake 规则覆盖 Fedora 的调试编译参数，COPR 11178040 生成空的
`debugsourcefiles.list`；RPM 对该辅助库关闭空调试包生成。
Fedora 45 当前没有提供该开发包（COPR 11177978），供 Camera 构建使用。
这不修改其上游源码。
