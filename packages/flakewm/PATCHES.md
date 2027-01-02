# flakewm 源码补丁登记

当前新增源码补丁：**0 项**。

## 3.1.0-gxde6 上游修复

- 正式 tag `3.1.0-gxde6`（`f5c99a653ce4`）已包含 Qt5/Qt6 DTK 的 `/usr/lib64` 检测。
- Fedora 的 DTK 库位于 `/usr/lib64`；旧版未找到库时会回退到 0.5.8 协议布局，导致使用新版布局的桌面组件报 Wayland 协议错误并退出。
- RPM 直接更新上游源码锁，无需本地补丁，也不强制设置协议布局环境变量。

## 构建适配（非源码补丁）

以下调整均通过构建参数实现，不修改上游源码：

- **CMake 参数**：与 AUR 完全一致——`-DWLCOM_EXAMPLES=OFF`、`-DWLCOM_UKUI_THEME=ON`、`-DWLCOM_WLROOTS_RENDERERS=gles2,vulkan`。
- **安装路径**：`CMAKE_INSTALL_LIBDIR` 使用 Fedora 的 `%{_libdir}`（`lib64`），AUR 用 `lib`。
- FlakeWM 客户端头文件、pkg-config 元数据和链接器符号链接归 `flakewm-devel`。

若未来必须回补源码修复，先列出组件/tag、补丁内容、原因和移除条件，并向用户报告。
