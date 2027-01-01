---
name: gxde-copr-update-skill
description: 在 gxde-copr 仓库添加或更新 GXDE Fedora RPM、核对上游标签、诊断 COPR 构建及安装失败，或按授权手动发布包。一般 GXDE 上游开发与其他发行版打包不适用。
---

# GXDE Fedora 打包与 COPR 发布

下文路径和命令以仓库根目录为起点。接手已有变更或构建时，读 [Agent 交接说明](../../../docs/AGENT_HANDOFF.md)。操作前用 `git status --short --branch` 和当前锁文件核对状态。

按 [AGENTS.md](../../../AGENTS.md) 的交接规则，记录在途构建 ID，并在每个任务结束前更新 `docs/AGENT_HANDOFF.md` 的「当前交接」。

## 定位包和来源

1. 从 `packages/<包组>/upstream-lock.json`、相应的 `scripts/*-sources.py`、spec 模板及 `PATCHES.md` 追到上游。包归属沿用现有拆分。移植 AUR 包时参考 `PKGBUILD` 的组件、运行依赖和兼容链接，并按 Fedora 的包名和文件归属验证。
2. 先确认项目实际采用的上游，再找其最新适用正式标签。已有分支来源规则的组件沿用该规则。记录标签、解析到的提交、按提交下载的源包 URL 和 SHA256。若标签和默认分支有差异，核对提交关系，报告关键修复是否已进入标签。已发布标签被移动时先确认上游变更。同意采用分支快照时记录实际提交及原因。
3. 检查该标签是否已包含上游补丁或有自带补丁系列，确认上游构建是否已经应用。升级时删掉已合入的本地补丁。确有需要时保留最小本地补丁，并在组内 `PATCHES.md` 记录适用版本、原因、来源和验证。
4. 用对应脚本的 `--help` 确认范围。有针对单包的更新入口就使用它。脚本只能刷新整个组时，可按 [手动更新示例](../../../docs/MANUAL_UPDATE.zh.md)只修改目标组件的锁。检查生成的 RPM 版本和 Release 相对已发布版本递增，构建重试在修复导致产物变化时也要检查。

## 修改打包与验证

- 改 `packages/`、生成器和它们的输入。生成的 spec、源码缓存、SRPM 和 RPM 放在已忽略的 `build/` 下。
- Core 的拆包入口在 `packages/gxde-core/groups/`，元包由 `gxde-core.spec.in` 定义。Extra 在 `manifest.json` 登记应用，`aur` 表示实际对应的 AUR 包，无 AUR 对应项可用 `include_in_meta: true` 明确纳入元包。成员变化时检查元包 Release。构建辅助依赖按实际需要单独引入。
- 用 `BuildRequires` 声明构建依赖。SDK 头文件、CMake/pkg-config 文件和链接开发文件按各组 `split-files.py` 的规则放进 `-devel`。结合 `rpm -qp -l`、`rpm -qp -R` 和干净 RPM 数据库的 DNF 安装预演，确认运行包和元包不会拉入开发包。保留兼容 SONAME 等运行时文件。
- 对会话组件验证 GXDE Wayland 的入口和自启动，再用同一用户切到 Plasma 核对环境、主题和自启动。结合实际 RPM、会话环境和进程状态验证。
- 先跑 `python3 -m unittest discover -s tests` 和 `git diff --check`。改过 shell 脚本时用 `bash -n`。能在 Fedora 容器或授权测试机验证时，使用仓库已有的构建和 smoke test 脚本。

## 手动送构建与发布

只有当前任务授权发布时才提交 COPR。当前目标为 Fedora 45 的 x86_64 和 aarch64，实际提交前核对项目与 chroot。用本机 COPR CLI 配置，日志中只保留构建信息。

以下命令以 Extra 单包为例，变量用实际值。Core 使用 `scripts/gxde-core-sources.py prepare --group`。

```bash
package=gxde-mail
python3 scripts/gxde-extra-sources.py prepare --package "$package"
topdir="$PWD/build/${package}-rpmbuild"
rpmbuild -bs --define "_topdir $topdir" "$topdir/SPECS/$package.spec"
```

读取 `rpmbuild` 的输出，使用本次写出的确切 SRPM 路径。按依赖顺序提交，等依赖项目在所需 chroot 可用后再构建下游；先发布元包新增成员，再发布元包。

```bash
copr-cli build --nowait --chroot fedora-45-x86_64 --chroot fedora-45-aarch64 \
  charofstring/gxde-extra "$srpm"
copr-cli watch-build "$build_id"
```

- 用构建 ID 分别检查两个 chroot、实际二进制 RPM 和仓库可见性。跨 COPR 依赖要分别检查构建附加仓库和客户端安装所需仓库。
- 构建失败时读取对应 chroot 完整日志，定位首个实际错误并保留失败与重试 ID。区分源码构建、RPM 文件检查、自动依赖和仓库问题。对同一错误先查原因再重试。
- COPR 发布、推送 Git 和更新测试机分别按本轮任务的授权执行。手动发布配套的提交沿用 `[skip ci]`。汇报包名、上游标签、RPM 版本、两架构状态、构建链接、补丁和实际验证范围。
