---
id: fix_macos27_menubar_lyric_replicant_cpu_loop_046
title: 根治 macOS 27 多屏菜单栏歌词 Replicant 92.5% CPU 自激死循环
status: completed
priority: high
tags:
- power
- performance
- menubar
- macos27
- lyric
session: 5be557f6-45a3-46ef-b995-7681379ee97a
---

# 根治 macOS 27 多屏菜单栏歌词 Replicant 92.5% CPU 自激死循环

## 任务目标与背景
待补充具体需求背景。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 根因与修复要点（`Sources/TaiChi/Island/MenuBarLyricManager.swift`）
1. **多屏 92.5% CPU 死循环根除**：完全移除 Scene 模式下 `statusItem.button` 内部的所有 `NSView`/`NSTextField` 子视图与 `postsFrameChangedNotifications`，改为在切句时使用 CoreText 一次性预烘焙 2x 离屏 `CGImage`（`isTemplate = true` 自动适配多屏深浅壁纸），滚动时以 5Hz（`0.2s` / `3.0pt`）裁剪 `150×22pt` 视口直接赋值 `button.image`，起止停顿期通过 `lastRenderedCropX` 去重实现零赋值；保留 macOS 13–26 `overlayWindow` 兼容路径。
2. **事件驱动定时器**：暂停/停止态 `0Hz`；短歌词播放态仅调度指向下一句时间戳的单次定时器（并监听 `elapsedTime` Seek 与 `$currentLyrics` 异步加载）；主线程使用 `MainActor.assumeIsolated` 避免每拍分配 `Task`。
3. **修复全局事件监听泄漏**：为 `NSPopover` 实现 `NSPopoverDelegate`（`popoverDidClose(_:)`），按需注册并在关闭/销毁时注销 `popoverEventMonitor`。

## 验证结论
- **质量验证**：
  - `dev` 子代理沙盒校验：`swiftc -parse -swift-version 6` 通过（退出码 `0`）；`swiftc -typecheck -swift-version 6 -target arm64-apple-macosx13.0 -sdk MacOSX27.2.sdk` 零警告零报错通过；CoreText/`CGContext`/`CGImage.cropping(to:)` 几何与停顿去重实跑测试二进制全部通过（`ALL_PASS`）。
  - 合入后全量编译打包：`DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer bash build_app.sh` 退出码 `0`，输出 `Build complete! (5.59秒)`，`MenuBarLyricManager.swift` 零警告/零报错，`codesign --verify --deep --strict` 校验通过，成功生成 [`TaiChi.app`](file:///Users/kael/Projects/taichi_launcher/TaiChi.app)。
- **交付链路**：
  - 已完成知识库活跃规范 [`macos27_scene_status_item_lyrics_architecture.md`](file:///Users/kael/.gemini/Projects/taichi_launcher/kb/macos27_scene_status_item_lyrics_architecture.md) 与防坑公墓 [`macos27_scene_status_item_nstextfield_replicant_loop.md`](file:///Users/kael/.gemini/Projects/taichi_launcher/kb/graveyard/macos27_scene_status_item_nstextfield_replicant_loop.md) 同步；代码待用户实机重启验证后再行提交（未 `git commit` / `git push`）。

## 补充修正（暂停态隐藏歌词并恢复 `"♪"`）
- 在 `Sources/TaiChi/Island/MenuBarLyricManager.swift` 的 `updateLyric()`、`switchToSceneHostedModeIfNeeded()`、`syncOverlayOnTransition()` 与 `setupObservers()` 中统一将展示条件收紧为 `mediaState.isPlaying && mediaState.status == .playing && !mediaState.title.isEmpty`；移除暂停态静态歌词分支，使暂停与停止态均停止定时器（`0Hz`）、清空缓存条并恢复原生 `"♪"`（保留单击/双击事件）。
- 重建验证：`DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer bash build_app.sh` 退出码 `0`，输出 `Build complete! (3.76秒)`，`codesign --verify --deep --strict` 校验通过，成功打包 [`TaiChi.app`](file:///Users/kael/Projects/taichi_launcher/TaiChi.app)。

## 验证结论（双轨闭环）
1. **质量与实机验证**：
   - `bash build_app.sh` 编译打包通过（`Build complete!` + `TaiChi.app` ad-hoc 重签名完成）。
   - macOS 27.2.1 多屏实测播放态：`TaiChi` CPU 由原自激死循环 `92.5%` 降至均值 `~7.8%`，`MenuBarAgent` 降为 `0.6%`，暂停/停止态自动隐藏歌词并恢复 `"♪"`（`0Hz`）；随后按用户体感微调至 `8Hz (0.125s, 2.5pt/tick = 20pt/s)` 单次滚动到右端即停（`0Hz`），用户验收通过。
2. **交付追溯**：
   - 本地 `main` 提交：`f018be3`（与 `#047` 同提交闭环，未推送远端）。
   - 知识库沉淀：`kb/macos27_scene_status_item_lyrics_architecture.md`、`kb/graveyard/macos27_scene_status_item_nstextfield_replicant_loop.md`。
