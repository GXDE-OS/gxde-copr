# gxde-gxtk7 源码修改登记

当前不使用任何源码补丁，也不使用正式 tag 之后的 Git 提交。

Fedora 适配仅包含 RPM 依赖、安装目录、关闭示例程序和包拆分规则。

- GXTK7 `0.1.5-1` 新增菜单翻译。首轮 COPR `11635540` 的 CMake 配置缺少 Qt LinguistTools，因此 Release 2 增加 `qt6-qttools-devel` 和 `qt6-linguist` 构建依赖。
