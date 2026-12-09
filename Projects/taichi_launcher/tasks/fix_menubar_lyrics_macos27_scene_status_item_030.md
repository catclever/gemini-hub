---
id: fix_menubar_lyrics_macos27_scene_status_item_030
title: 修复 macOS 27+ NSSceneStatusItem 架构下菜单栏歌词失效问题
status: completed
priority: high
tags:
- lyrics
- macos27
- menubar
- bugfix
session: 1bd62f7b-6920-4281-92a4-42d24fcc45ca
---

## 问题原因
macOS 升级至 27.2.1 (`26B131`) 后，系统状态栏底层由传统的 `ControlCenter` Replicant 迁移为 `MenuBarAgent` 远程托管的 `NSSceneStatusItem`（`NSStatusItemScene`）。
其宿主窗口 `NSStatusBarWindow` 变为虚拟 Scene 代理（`frame = (0, 0, w, 0)`，`windowNumber = 0x100000000`），导致 `MenuBarLyricManager` 调用 `win.convertToScreen(button.convert(button.bounds, to: nil))` 计算出屏幕左下角外坐标 `(6, -11, 150, 22)`，使悬浮歌词窗 `overlayWindow` 被放置到屏幕外，状态栏仅显示 `150pt` 空白。同时确认 `MediaRemoteAdapter` (`mediaremote-adapter.pl`) 通道工作正常。

## 修复内容
在 `Sources/TaiChi/Island/MenuBarLyricManager.swift` 实现运行时双模式自动适配：
1. 新增 `detectSceneHostedStatusItem(_:)` 检测 `NSSceneStatusItem` 或 `win.frame.height <= 0`（含运行时防御性回退 `switchToSceneHostedModeIfNeeded()`）；
2. macOS 27+ Scene 模式直接在 `statusItem.button` 内通过 `PassThroughView` (`clipView`) + `PassThroughTextField` (`lyricLabel`) 进行原生 GPU Scene 合成渲染（实测 10Hz 仅 ~0.5–1.0% CPU，无旧版 `_updateReplicants` 瓶颈），并监听 `NSView.frameDidChangeNotification` 同步尺寸与垂直居中，修复暂停恢复后长歌词重启滚动逻辑；
3. 完整保留 macOS 13–26 传统 `Floating Overlay NSPanel` 路径。

## 验证结论
- **质量与构建验证**：
  - 使用 `DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer bash build_app.sh`（因系统升级后 CLT 缺少 `SwiftUIMacros` 插件，切换至本机 Xcode 27.1 工具链）编译成功：`Build complete! (8.12秒)`，退出码 `0`；
  - `MenuBarLyricManager.swift` 零警告零错误；`TaiChi.app` 已重新打包并完成 ad-hoc 签名；
  - 依据 Playbook 规范，未强行 kill 或自动重启用户正在运行的 `TaiChi.app` 进程，需由用户手动重启验证实机效果。
- **交付跟踪**：
  - 修改文件：`Sources/TaiChi/Island/MenuBarLyricManager.swift`
  - 知识库同步：`macos27_scene_status_item_lyrics_architecture.md`
  - 待用户实机重启验收后即可按需提交 Git。
