---
id: add_native_menubar_collapser_for_non_notched_screens_032
title: 实现兼容 macOS 27 刘海屏原生收起的非刘海屏极简菜单栏收起器
status: completed
priority: high
tags:
- menubar
- macos27
- collapser
- feature
session: 1bd62f7b-6920-4281-92a4-42d24fcc45ca
---

## 背景与需求
macOS 27 (`26B131`) 的 `MenuBarAgent` 仅在带刘海屏幕因 `exclusionArea` 触发原生 `«` 收起，在非刘海屏（如外接显示器 `2490W1`）仍会全部铺开；而本机安装的 Thaw `3.0.0-alpha.15` 因 `SystemExtraStandIn` 替身接管与 `NSSceneStatusItem` 排序限制存在双图标和部分图标无法移动的问题。

## 实现方案
在 TaiChi 中内置纯原生、零系统对抗的菜单栏极简收起器，并自动兼容刘海屏原生收起：
1. 新增 `Sources/TaiChi/Island/MenuBarCollapserManager.swift`：
   - 仅使用 TaiChi 自有的一对原生 `NSStatusItem`（`toggleItem` 22pt `‹/›` + 左侧 `spacerItem` 隔离条），依赖用户原生 `⌘ + 拖动` 分区，不做替身/截屏/模拟拖拽；
   - 支持两种收起方式：`fullHide`（5000pt 全宽隐藏左侧图标）与 `virtualNotch`（300–1400pt 模拟刘海宽度触发系统原生 `«`）；
   - 刘海屏自动让位（`collapserYieldToNotch`）：纯刘海屏拓扑下完全隐藏两个图标；混合双屏下依据活跃屏幕动态切换，活跃屏为刘海屏时隐藏 `spacerItem` 让位给系统原生 `«`，切至非刘海屏自动接管收起；
   - 支持展开后自动重新收起定时器（仅展开态生效，零常驻 CPU）与右键快捷菜单。
2. 在 `Sources/TaiChi/Models.swift` 新增 6 项 `UserDefaults` 持久化设置（默认启用且自动对刘海屏让位）。
3. 在 `Sources/TaiChi/TaiChi.swift` 启动期初始化 `MenuBarCollapserManager.shared`，并在 `Sources/TaiChi/SettingsView.swift` 新增「菜单栏极简收起器 (MenuBar Collapser)」配置面板。

## 验证结论
- **质量与构建验证**：
  - 执行 `bash build_app.sh`（自动识别 `/Applications/Xcode.app/Contents/Developer`）编译打包并签名成功：`Build complete! (14.30秒)`，退出码 `0`；
  - `MenuBarCollapserManager.swift`、`Models.swift`、`SettingsView.swift` 零警告零错误，`TaiChi.app/Contents/MacOS/TaiChi` 已更新；
  - 遵循 Playbook 规范未强行 kill 或自动重启 `TaiChi.app`，待用户重启后实机验证（并建议退出 Thaw 以避免同时存在两个菜单栏管理工具）。
- **交付跟踪**：
  - 新增：`Sources/TaiChi/Island/MenuBarCollapserManager.swift`
  - 修改：`Sources/TaiChi/Models.swift`、`Sources/TaiChi/TaiChi.swift`、`Sources/TaiChi/SettingsView.swift`
  - 知识库：`menubar_collapser_non_notched_architecture.md`
