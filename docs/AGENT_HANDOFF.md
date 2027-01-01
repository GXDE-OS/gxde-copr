# GXDE Fedora 打包交接

新会话先读仓库的 [维护规则](../GEMINI.md) 和 [GXDE Copr skill](../skill/gxde-copr-update-skill/SKILL.md)。Agent 可直接读取这些文件。接到新任务后，先核对工作区、分支、最新提交和相关 COPR 构建，避免重复提交还在排队或已经发布的版本。

## 当前交接

- **任务**。从 `main` 基线 `a8962fa` 和上一轮未提交改动继续滚动更新。按各包组规则复查 125 条上游锁定记录以及 AI 包发布资产，并对照两个架构的 COPR 元数据。上一轮锁定的 134 个包与架构组合均已发布。本轮只有 GXTK7 出现适用新标签 `0.1.6-1`。
- **已发布**。`gxde-gxtk7-0.1.6.1-1` 已在 Fedora 45 x86_64 和 aarch64 构建成功。源码锁定到 `860ebd5eff3c`，复用已有 Qt LinguistTools 依赖，无新增补丁。 [构建 11635590](https://copr.fedorainfracloud.org/coprs/charofstring/gxde-gxtk7/build/11635590/)
- **验证**。83 项单测通过。两架构 RPM 均导出 `GXModeTabBar` 和 `GXTabbedWindow`。Fedora 45 测试机离屏验证了新分页窗口能创建两个标签并切换到第二页。干净的 DNF 安装预演选中新版，未拉入开发包或编译工具链。
- **工作区与后续**。本轮更新 GXTK7 源码锁和版本测试，保留上一轮未提交变更。本轮未提交或推送，发布无待办。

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
