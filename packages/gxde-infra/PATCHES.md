# GXDE infra 源码补丁登记

当前新增源码补丁：**2 项**。

## Plasma 会话隔离

- K9 和 `gxde-config-after-desktop` 的自动启动仅用于 GXDE/Deepin 会话。
- Plasma 启动时，如果 Qt 主题继承了上一场 GXDE 会话的 `deepin`，在系统启动
  脚本中切回 KDE 平台主题。用户显式设置的其他 Qt 平台主题继续生效。
- 仅调整 RPM 安装的会话配置，无新增源码补丁。

## SDK 文件归属（Release 4）

- 按原安装路径将 `/usr/lib/pkgconfig`、旧 `/usr/lib` 下的开发链接、GIR 源描述和
  Vala 接口归入 `gxde-infra-devel`。保留运行时 typelib、版本化库及 Portal 的真实 ELF。
- 仅调整 RPM 文件归属，无新增源码补丁。

## 未版本化运行库误入 devel 的拆分修正（Release 6）

- `libxdg-desktop-portal-gxde-wayland.so` 是真实 ELF 共享库，不是指向带 SONAME
  文件的开发链接；运行时 `xdg-desktop-portal-gxde` 直接依赖它。
- 旧拆分规则仅按 `.so` 后缀判断，将它放入 `gxde-infra-devel`，导致安装
  `gxde-infra` 时 DNF 为满足 ELF 自动依赖而安装整个 devel 包及其 pkg-config
  依赖链。
- 新规则只有在 libdir 根目录的 `.so` **确实是符号链接**时才归入 devel；真实
  ELF `.so` 归运行包。属于 RPM 文件拆分修正，**没有新增源码 patch**。

## 0002-locale-helper-fedora-archive.patch（Release 5）

- 组件/tag：`gxde-api 4.0.6-arch2`，提交 `882473f93b6d`。
- 原因：上游 LocaleHelper 按 Debian locale 管理方式硬编码读取
  `/etc/locale.gen` 并调用 `locale-gen`。Fedora 使用 glibc locale archive，默认没有
  这两个文件/命令，因此即使 `locale -a` 已包含 `ja_JP.utf8`，切换到控制中心给出的
  `ja_JP.UTF-8` 仍会报 `invalid locale`。
- 修改：存在 `/etc/locale.gen` 时保留上游流程；否则从 `locale -a` 验证已编译的
  locale，规范化 `UTF-8`/`utf8` 拼写后比较，并跳过 Fedora 不需要且不存在的
  `locale-gen`。RPM 同时依赖 `glibc-all-langpacks`，保证控制中心列出的 locale 可用。
- 范围：通用 Fedora locale archive 适配，不硬编码日语，不改变语言列表。
- 移除条件：上游正式支持 Fedora/glibc locale archive 后删除。

已在此轮向用户报告。

## Deepin Qt 平台主题限定到 GXDE 会话（Release 3）

- 上游 `/etc/profile.d/gxde.sh` 无条件导出 `QT_QPA_PLATFORMTHEME=deepin`，导致只要
  安装了 `gxde-infra`，Plasma/KDE 会话中的所有 Qt 程序也会加载 Deepin 平台主题，
  覆盖 Plasma 自己的配色、控件和图标设置。
- RPM 安装阶段将该导出改为按会话判断：仅 `XDG_CURRENT_DESKTOP`、
  `XDG_SESSION_DESKTOP` 或 `DESKTOP_SESSION` 表明 GXDE/Deepin 时启用。GXDM 会在
  打开 PAM 会话前设置这些变量，因此 GXDE 与 FlakeWM 仍使用 Deepin 主题，KDE
  和其他桌面不会被影响。
- 这是安装配置适配，**没有新增上游源码 patch**。

## Fedora 全局 Qt 平台变量修正（Release 2）

- `gxde-desktop-base 2026.11.03` 安装的 `/etc/profile.d/gxde.sh` 全局设置
  `QT_QPA_PLATFORM=dxcb;xcb;dwayland;wayland`。Display Manager 的 Wayland greeter
  同样会读取该文件，Qt 因而在 `WAYLAND_DISPLAY` 已有、`DISPLAY` 尚未设置时优先加载
  XCB；Plasma Login Manager 的 greeter/wallpaper 随即在 `libQt6XcbQpa` 中段错误，
  GXDM 也无法稳定显示 greeter。
- RPM 在 `%install` 的 buildroot 中删除这一项，让 Qt 根据会话自动选择平台；
  `DTK2_XWAYLAND` 等其他 GXDE 设置不变。`QT_QPA_PLATFORMTHEME` 后续在 Release 3
  改为仅 GXDE 会话启用。
- 这是安装配置适配，**没有新增上游源码 patch**。已在 Fedora 45 测试机分别验证
  Plasma Login Manager 和 `GXDM + FlakeWM + gxdm-greeter-neo` 正常运行。

## xdg-desktop-portal-gxde 1.2.5 手动更新

- 从正式标签 `1.2.4` 更新到 `1.2.5`（提交 `c16a49325a5a`）；录屏 PipeWire 缓冲区标志修复已由上游提交 `58d31d2` 提供。
- 此次 **没有新增 RPM 源码补丁**；原有的 `0001-network-utils-lrelease-path.patch` 继续用于另一个组件。上游自带的 `patch_dmabuf_header.py` 在新标签中仍存在，不属于 RPM 补丁。

## 0001-network-utils-lrelease-path.patch

- 组件/tag：`gxde-network-utils-qt6 6.0.1-arch1`，提交 `2d3ecd17b03e`。
- 原因：上游 `translate_generation.sh` 将 Qt6 `lrelease` 固定为 `/usr/lib/qt6/bin/lrelease`；Fedora 45 的 `qt6-linguist` 提供 `/usr/bin/lrelease-qt6`，导致 COPR 11170578 的翻译生成失败。
- 修改：优先通过 `PATH` 查找 `lrelease-qt6`，其次查找 `lrelease`，缺失时明确报错。保留翻译生成，不触及 C++ 源码。
- 移除条件：GXDE 正式标签的脚本不再使用固定路径，且在 Fedora 45 完成构建验证。

已在此轮对用户报告。

- `xdg-desktop-portal-gxde` 的 `patch_dmabuf_header.py` 是上游 tag 自带的生成代码修正，未由 RPM 添加或修改。
- 上游仓库内已有的 `.pc`/`arch` 补丁或构建规则均保留在对应的锁定 commit 中，RPM 不额外应用。
- Fedora 缺少 `deepin-policy-ts-convert`；构建时直接调用 `deepin-gettext-tools` 正式标签所带脚本，保留 policy 翻译，无需修改 `gxde-api` 源码。
- Fedora 的 ALSA 头文件位于 `/usr/include/alsa/asoundlib.h`，而 GXDE Go 绑定使用 `<asoundlib.h>`；仅给 CGo 传入 `-I/usr/include/alsa`，不修改头文件或绑定源码。
- Qt6 网络库的 qmake 项目默认把库装在 `/usr/lib`，RPM 构建参数将其目标目录设为 Fedora 的 `%{_libdir}`，并让链接器搜索暂存的该目录；不修改项目文件。
- `gxde-movie-reborn` 自带测试可执行文件在 Fedora 默认 PIE 链接下需要位置无关对象；通过 CMake 的 `CMAKE_POSITION_INDEPENDENT_CODE=ON` 编译，不修改测试或播放器源码。
- RPM 安装阶段只筛选 Fedora 不适用的 Debian 配置路径与重复 schema，不修改编译源码。
- `gxde-api` 的 `.pkla` 文件仍被打包；其 `/var/lib/polkit-1` 父目录由 Fedora `polkit-pkla-compat` 提供并保持 `root:polkitd 0750`，RPM 不重复占有这些目录，同时依赖该兼容包解析规则。无需修改 `gxde-api` 源码。

若未来必须回补源码修复，先列出组件/tag、补丁内容、原因和移除条件，并向用户报告。
