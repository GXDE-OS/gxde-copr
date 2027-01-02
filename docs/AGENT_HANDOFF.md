# GXDE Fedora 打包交接

新会话先读仓库的 [维护规则](../GEMINI.md) 和 [GXDE Copr skill](../skill/gxde-copr-update-skill/SKILL.md)。Agent 可直接读取这些文件。接到新任务后，先核对工作区、分支、最新提交和相关 COPR 构建，避免重复提交还在排队或已经发布的版本。

## 当前交接

<!-- ROUND2_UPDATE_STATUS -->
- gxde-infra: [11650027](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-infra/build/11650027/) running {"fedora-45-x86_64": "running", "fedora-45-aarch64": "succeeded"}
- gxde-gxtk7: [11650028](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-gxtk7/build/11650028/) succeeded {"fedora-45-x86_64": "succeeded", "fedora-45-aarch64": "succeeded"}
<!-- /ROUND2_UPDATE_STATUS -->

- **第二轮全面更新**。用户再次授权全面检查并发布 COPR。当前 `main` 基线 `e0d92ce`，保留上一轮未提交变更。10 个更新脚本全部成功，快照和日志在 `build/full-update-round2/`。
- **新版本**。Infra `2026.12.27-7`（network-utils 6.0.3、movie 4.0.11）；GXTK7 `0.1.7.1-1`；libs `6.0.3-1`；daemon `4.0.30-2`（startgxde 4.0.26）；Polkit `1.0.5-1`；Dock Neo `1.0.6.gxde4-1`；file-manager `6.4.49-1`；Core `6.1.36-2`。Settings 保持上轮已发布的 PackageKit 配置，其他包无更新。
- **验证和发布计划**。八个 SRPM 已生成，GXTK7 标签测试期望从 0.1.6-1 更新为 0.1.7-1 后，83 项单测和 diff 检查通过。无新增源码补丁，原有补丁仍适用。先 Infra/GXTK7，再 libs，再四个功能包，最后元包。发布结果见下方动态状态及 `build/full-update-round2/publish-state.json`。需完成实际 RPM、仓库和安装依赖检查。未升级本机、未提交或推送 Git。

## 上一轮全面更新

- **本轮全面更新**。用户授权检查所有包并手动发布 COPR（Fedora 45 x86_64/aarch64）。工作副本现位于 `Desktop/Repository/GXDE/Packaging/gxde-copr`，当前 `main`，基线 `e0d92ce`；保留既有未提交变更。10 个来源更新脚本全部成功，日志和原始锁快照在 `build/full-update-20270101/`。
- **发布范围**。Infra `2026.12.27-6`（golang-gxde-dev 1.0.7）；daemon `4.0.30-1`（含 startgxde 4.0.25）；经典 Dock `6.0.55-1`；Dock Neo `1.0.6.gxde3-1`；Settings `6.1.36-1`（启用 PackageKit）；session-ui `5.2.1-1`；Core 元包 `6.1.36-1`。其他包无新适用版本，FlakeWM 11640300 不重复提交。本轮无新增源码补丁，既有补丁保留，Settings 是构建参数和依赖适配。
- **验证与下一步**。七个 SRPM 已生成，83 项单测、shell 语法和 diff 检查通过。`build/full-update-20270101/publish-plan.json` 记录确切 SRPM；`publish-state.json` 记录在途构建。先发布 Infra，成功后发布五个 Core 功能包，最后发布元包。七个包的两个架构均已成功，14 个实际 RPM 与仓库 primary 元数据均已核对，运行依赖无 `-devel`。Settings 两架构的实际 RPM 均链接 PackageKit Qt6 并依赖 PackageKit 服务。无 Git 提交、推送或本机软件升级授权，均未执行。

<!-- FULL_UPDATE_STATUS -->
- gxde-infra: [11647443](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-infra/build/11647443/) succeeded {"fedora-45-x86_64": "succeeded", "fedora-45-aarch64": "succeeded"}
- gxde-daemon: [11647661](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-core/build/11647661/) succeeded {"fedora-45-aarch64": "succeeded", "fedora-45-x86_64": "succeeded"}
- gxde-dock: [11647662](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-core/build/11647662/) succeeded {"fedora-45-aarch64": "succeeded", "fedora-45-x86_64": "succeeded"}
- gxde-dock-neo: [11647663](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-core/build/11647663/) succeeded {"fedora-45-aarch64": "succeeded", "fedora-45-x86_64": "succeeded"}
- gxde-control-center: [11647664](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-core/build/11647664/) succeeded {"fedora-45-aarch64": "succeeded", "fedora-45-x86_64": "succeeded"}
- gxde-session-ui: [11647666](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-core/build/11647666/) succeeded {"fedora-45-aarch64": "succeeded", "fedora-45-x86_64": "succeeded"}
- gxde-core: [11647740](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-core/build/11647740/) succeeded {"fedora-45-aarch64": "succeeded", "fedora-45-x86_64": "succeeded"}
<!-- /FULL_UPDATE_STATUS -->

- **全面更新完成**。全部七个包、两个架构成功；没有失败重试。最终状态见 `build/full-update-20270101/publish-state.json`，14 项实际产物检查见 `verification.json`、`verification.log`。83 项单测、shell 语法及 diff 检查通过。
- **安装解析验证**。通过 `dnf --installroot=/tmp/gxde-full-clean-root --use-host-config --releasever=45 download --resolve --url gxde-core-6.1.36-1.fc45` 在空 RPM 数据库解析 1412 个运行包 URL，确认选中新版 Core、Settings、daemon、Dock Neo 和 Infra，未引入 `-devel`、gcc、cmake 或 ninja 编译工具。仅解析 URL，无系统安装或 RPM 下载。日志 `clean-dnf.log`、结果 `clean-dnf-result.json`。运行支持包 `libgcc` 与 `cmake-filesystem` 不属于编译工具。
- **验证边界与待办**。COPR 发布无待办。未进行真实桌面切换、Settings 实际更新交易或 aarch64 图形运行验证。此次未升级本机软件，未提交或推送 Git；打包改动留在工作区。


## 上一轮 FlakeWM 与桌面诊断

- **任务**。用户授权将新 FlakeWM tag 更新到 COPR。当前分支 `main`，基线 `e0d92ce`；本轮未提交、未推送。
- **已完成**。`packages/flakewm/upstream-lock.json` 已更新至 `3.1.0-gxde6`（`f5c99a653ce4e557428082957e6e6dfdc3803e8e`），RPM `3.1.0.gxde6-1`。按提交下载并校验 SHA256，确认正式源包包含 Qt5/Qt6 DTK 的 `/usr/lib64` 检测修复。无新增或移除本地源码补丁，上游修复已记录于 `packages/flakewm/PATCHES.md`。
- **验证与产物**。83 项单测通过，`git diff --check` 通过。已生成 `build/flakewm-rpmbuild/SRPMS/flakewm-3.1.0.gxde6-1.src.rpm`。发布工具下载、解包到忽略目录 `build/publish-tools/`，`rpmbuild` 与 `copr-cli --help` 已验证可运行，不安装系统软件。运行 COPR CLI 需设置 `PYTHONPATH="$PWD/build/publish-tools/root/usr/lib/python3.15/site-packages:$PWD/build/publish-tools/root/usr/lib64/python3.15/site-packages"`，命令为 `build/publish-tools/root/usr/bin/copr-cli`。
- **已发布**。用户完成 Fedora 登录后已按授权保存本机 COPR 配置（权限 0600，认证用户 `charofstring`）；未生成新 token。[构建 11640300](https://copr.fedorainfracloud.org/coprs/charofstring/flakewm/build/11640300/) 在 Fedora 45 x86_64/aarch64 均成功，两个仓库的 primary 元数据均已确认包含 `flakewm-3.1.0.gxde6-1.fc45`。提交日志 `build/flakewm-rpmbuild/copr-gxde6-submit.log`，状态 `build/flakewm-rpmbuild/copr-gxde6-status.json`。
- **实际 RPM 验证**。两个架构运行 RPM 已下载至 `build/flakewm-rpmbuild/verify-gxde6/`，版本与架构正确，运行依赖未包含 `-devel`。x86_64 二进制无缺失共享库，独立 D-Bus/临时配置/无头会话验证了不强制布局时会探测 `/usr/lib64` 的四条 DTK 路径并选择 0.5.9；`gxde-desktop-panel` 持续运行至测试结束。aarch64 未执行运行时图形验证。
- **工作区与后续**。本轮锁文件、`packages/flakewm/PATCHES.md` 和本交接文档未提交、未推送。COPR 发布无待办。本机已安装 FlakeWM 未替换，先前 `~/.profile` 临时协议设置仍保留；真实登录验证待系统升级后进行。

- **同时报告的 Mail 崩溃**。本机 `gxde-mail-1.0.4.1-2.fc45` 在 Plasma 启动报 `QWidget: Cannot create a QWidget without QApplication`。现有 coredump（PID 37225）主线程栈为 Qt Labs Platform 托盘 → KDEPlatformSystemTrayIcon → KStatusNotifierItem → QMenu → QWidget abort。已核对源码入口仅构造 `QGuiApplication`；源码修复应改用 `QApplication` 并链接 Qt Widgets。本轮仅定位，未修改或发布 Mail。

- **Settings PackageKit 适配（本轮新增）**。按用户说明，为 `gxde-control-center` 构建补充 `-DDCC_UPDATE_USE_PACKAGEKIT=YES`；Fedora repoquery 确认 Qt6 CMake 依赖由 `PackageKit-Qt6-devel` 提供，已加入 BuildRequires，并显式依赖运行服务 `PackageKit`。只提高该组 Release 至 `6.1.35-2`，未改上游源码；变更记录在 `packages/gxde-core/PATCHES.md`。生成的 spec 和 build.sh 已核对，83 项单测、shell 语法和 diff 检查通过。已准备 SRPM，尚未提交该包的 COPR 构建或进行实际更新交易验证。
- **Launcher 全屏模糊排查**。FlakeWM blur 已启用；全屏 Launcher 依赖 ImageBlur 壁纸缓存，最初选中的 `/usr/share/backgrounds/default_background.jpg` 在本机不存在，触发空 Pixmap。后来观察到用户设置已变为实际存在的 PNG，ImageBlur 返回其有效缓存。尚待用户确认当前视觉效果，未修改其壁纸设置或发布 Launcher 修复。

## 上一轮 GXTK7 与 Dock Neo 发布

- **任务**。在 `main`（基线 `a8962fa`）上滚动更新 Fedora 45 的 x86_64 和 aarch64。按各包的上游选择规则检查 125 条锁定记录，并核对 AI 包发布资产。符合更新条件的是 GXTK7 `0.1.5-1` 和 Dock Neo `1.0.6-gxde2`。
- **已发布**。GXTK7 `0.1.5.1-2`、Dock Neo `1.0.6.gxde2-1` 和提高 Dock Neo 依赖下限的元包 `gxde-core-6.1.35-4` 均在两个架构构建成功。GXTK7 首轮 `11635540` 缺少 Qt LinguistTools，重试时补齐 RPM 构建依赖。本轮无新增源码补丁。 [GXTK7 11635543](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-gxtk7/build/11635543/) · [Dock Neo 11635544](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-core/build/11635544/) · [元包 11635551](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-core/build/11635551/)
- **验证**。83 项本地单测通过。已核对两架构 RPM 及依赖，Fedora 45 干净安装预演选中全部三个新版，未引入开发包或编译工具链。x86_64 测试机的 Dock 和 GXTK7 插件通过动态链接检查，未做图形会话交互验证。
- **工作区与后续**。本轮打包和文档改动留在工作区，未提交或推送。已按仓库现有目录修正维护规则、skill 和交接说明的相互链接。发布无待办。上一批 Arch 差异补齐已进入 Git 历史，见 `b6f25b1`。

## 上一批 Arch 差异补齐
- **最近的打包结果**。Fedora 45 的 x86_64 和 aarch64 已发布 11 个新增运行包。Deepin Home 纳入 `gxde-extra-1-4`。Liferaft、Fcitx5 Deepin 主题、Gettext 工具、AI Core 与 AI See 可单装。DTK Multimedia、OCR、表格识别及 Qt5/Qt6 图像库的开发文件已拆分。Core 的屏保 RPM 已接入 Fedora XScreenSaver 模块。 [Extra 构建列表](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-extra/builds/) · [屏保构建 11635261](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-core/build/11635261/)
- **关键构建**。Extra 元包 `11635281`、AI See `11635274`、DTK Multimedia `11635294`、Qt5 图像库 `11635308`、Qt6 图像库 `11635309`。已核对两架构 RPM。Fedora 测试机干净安装预演覆盖 11 个新包，未引入开发包或编译工具链。83 项本地单测通过。
- **用户决定**。Fedora 停止提供 `gxde-wlcom` 和 `gxde-wlcom-client`，会话继续使用 FlakeWM。源码补丁和打包调整见 [Core 补丁记录](../packages/gxde-core/PATCHES.md)与 [Extra 补丁记录](../packages/gxde-extra/PATCHES.md)。

## 包组与入口

| 范围 | 入口 | 放置约定 |
| --- | --- | --- |
| DTK5、DTK6、DTK2、DTK2 Qt6 | `packages/gxde-dtk*/`、`scripts/dtk*-sources.py` | 各包组发布到对应 COPR。DTK2 保留 AUR 兼容链接 `libdtkcore.so.2 → libdtkcore.so.5`。 |
| Infra | `packages/gxde-infra/`、`scripts/infra-sources.py` | 通用基础组件，包括 `xdg-desktop-portal-gxde`。Infra 主版本跟随 `gxde-desktop-base`。 |
| FlakeWM、GXDM | `packages/flakewm/`、`packages/gxde-display-manager/` | 分别进入 `charofstring/flakewm` 和 `charofstring/gxde-display-manager`。FlakeWM 采用 [GXDE-OS/flake-wm](https://github.com/GXDE-OS/flake-wm)。 |
| GXTK7、Bernese | `packages/gxde-gxtk7/`、`scripts/gxde-gxtk7-sources.py` | 两者都进入 `charofstring/gxde-gxtk7`。 |
| Core | `packages/gxde-core/`、`scripts/gxde-core-sources.py` | 桌面会话与必要组件进入 `charofstring/gxde-core`，包括 Dock Neo、锁屏、壁纸选择器。 |
| Extra | `packages/gxde-extra/`、`scripts/gxde-extra-sources.py` | 独立应用进入 `charofstring/gxde-extra`，例如 Mail。应用可单装，元包安装清单里的应用。 |

## 接手时值得复查的细节

- **系统与发布**。已停止维护 Fedora 44。Fedora 45 保留 x86_64 和 aarch64。仓库的远端在已有工作副本里分别叫 `origin`（GitHub）和 `gitee`（Gitee）。发布前核对远端、项目、构建依赖与运行依赖。测试机地址和凭据从本轮授权环境或维护者处取得。验证升级时可先刷新目标 COPR 的 DNF 元数据，再看实际候选版本和交易。
- **Wayland 协议**。DTK5、DTK6 和 Infra 当前共用 Treeland 上游标签 `0.9.1`。升级时比较各组锁里的 tag、commit 和哈希，遇到客户端与合成器行为不同步时也查这几处。维护者指定 dwayland 打包采用 Treeland 上游协议和 [GXDE-OS/deepin-wayland-protocols](https://github.com/GXDE-OS/deepin-wayland-protocols)，着手时核对相应版本的源码与实际构建。
- **会话边界**。Fedora GXDE 会话使用 Wayland 上的 FlakeWM。维护者已停止提供旧版 wlroots 上的 `gxde-wlcom` 和 `gxde-wlcom-client`。GXDE 专用自启动限定在 GXDE/Deepin。Infra 的 [Plasma 环境脚本](../packages/gxde-infra/gxde-plasma-environment.sh)装在 `/etc/xdg/plasma-workspace/env/10-gxde-theme.sh`。当 Plasma 启动环境已经是 `deepin`，或变量为空且用户级 systemd 仍留着 `deepin` 时，它为当前 Plasma 启动导出 `kde`。如果切回 Plasma 又被 GXDE 样式覆盖，检查这个脚本是否装入当前 RPM，再对照 Plasma 进程环境和 `systemctl --user show-environment`。
- **运行依赖**。遇到桌面安装带上 gcc、cmake 或 `-devel`，用干净的 DNF 安装预演捕捉交易，再逐项追踪已发布 RPM 的 Requires 和文件归属。已有开发环境的已安装包会影响所看到的结果。

## Mail 发布记录

此处是以打包提交 `7963d8e` 为基准的交接快照。后续版本以实时锁文件和 COPR 为准。

- `gxde-mail` 采用上游标签 `1.0.4-1`，RPM 为 `1.0.4.1-2`。两架构发布成功，系统 GXTK7 由 COPR 运行依赖提供。 [Mail 构建 11634935](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-extra/build/11634935/)
- `gxde-extra-1-3` 加入 Mail，两架构发布成功。Fedora 45 测试机上，单独安装 Mail 和安装 Extra 的干净 DNF 交易均选中 Mail，均无 `-devel`。 [元包构建 11634949](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-extra/build/11634949/)
- Mail 无上游源码补丁。打包移除了 MailSync 的构建路径，限制邮件守护进程的自启动范围。测试机已验证 MailSync 可加载 Fedora 的 `libtidy` 并运行 `--help`。实际邮件账号登录与同步尚未验证。细节见 [Extra 补丁记录](../packages/gxde-extra/PATCHES.md)。
- `7963d8e` 已推送至 GitHub 和 Gitee。当时全部 83 项本地单测通过。
