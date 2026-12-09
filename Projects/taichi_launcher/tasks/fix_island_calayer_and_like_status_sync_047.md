---
id: fix_island_calayer_and_like_status_sync_047
title: 灵动岛纯GPU CALayer动画重构、红心状态竞态修复与状态栏3Hz降频
status: completed
priority: high
tags:
- power
- performance
- island
- media
- menubar
session: 5be557f6-45a3-46ef-b995-7681379ee97a
---

# 灵动岛纯GPU CALayer动画重构、红心状态竞态修复与状态栏3Hz降频

## 任务目标与背景
待补充具体需求背景。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 改动摘要（5 个 Swift 文件 + 2 个 MusicFree 注入脚本）
1. **灵动岛纯 GPU `CALayer` 动画重构（[`IslandView.swift`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/Island/IslandView.swift)）**：
   - 将 [`SpinningRecord`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/Island/IslandView.swift) 与 [`WaveformView`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/Island/IslandView.swift) 从 SwiftUI `.drawingGroup()` + `.frame(height:)` 动画重构为无事件拦截（`hitTest` 返回 `nil`）的 `NSViewRepresentable` + 纯原生 `CALayer` `CABasicAnimation`（`transform.rotation.z` 与 `transform.scale.y`），彻底消除 120fps `RenderBox` Metal 纹理同步提交与 `NSHostingView.layout()` 风暴。
2. **红心状态竞态与重注/弹窗补推修复**：
   - 注入端 [`media_controls.js`](file:///Users/kael/Library/Services/taichi/apps/fun.upup.musicfree/web/media_controls.js) 与 [`worker/index.js`](file:///Users/kael/Library/Services/taichi/apps/fun.upup.musicfree/worker/index.js)：上报 `/api/media/like_status` 附带 `title` 并暴露 `window.__xiaoanForcePushLikeStatus`；已注入场景触发重新注入时主动补推状态而非静默跳过。
   - App 端 [`ServerManager.swift`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/ServerManager.swift)、[`MediaObserver.swift`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/Island/MediaObserver.swift)、[`MenuBarLyricManager.swift`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/Island/MenuBarLyricManager.swift) 与 [`ExpandedPanelView.swift`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/Island/ExpandedPanelView.swift)：`MediaObserver.updateLikeStatus(_:title:)` 记录最近推送的红心状态与歌名，阻止 `parseJSON` 首次收到 `MediaRemote` 歌名时误将提前上报的 `isLiked` 置 `nil`；新增节流式 `syncLikeStatusIfNeeded()`（基于 `CFBooleanGetTypeID()` 严格判布尔）在切歌缺失或打开菜单栏/灵动岛播控面板时按需实时补齐。
3. **状态栏跑马灯降频至 3Hz（[`MenuBarLyricManager.swift`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/Island/MenuBarLyricManager.swift)）**：
   - 将 Scene 模式滚屏间隔由 `0.2s`（5Hz / `3.0pt`）调为 `1.0 / 3.0s`（3Hz / `5.0pt`），维持同等 `15pt/s` 阅读速度与 `1.0s` 停顿，同时再压低约 40% 多屏 Replicant 快照底噪。

## 验证结论
- **质量验证**：
  - `dev` 子代理沙盒校验：`swiftc -parse -swift-version 6` 全部 5 份草稿通过；独立编译验证脚本 `verify_047.swift` 运行通过（`ALL_VERIFY_047_CHECKS_PASSED`）。
  - 合入后全量编译打包：`DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer bash build_app.sh` 退出码 `0`，输出 `Build complete! (14.44秒)`，`codesign --verify --deep --strict` 校验通过，成功生成 [`TaiChi.app`](file:///Users/kael/Projects/taichi_launcher/TaiChi.app)。
- **交付链路**：
  - 已更新知识库 [`power_optimization_architecture.md`](file:///Users/kael/.gemini/Projects/taichi_launcher/kb/power_optimization_architecture.md) 与 [`macos27_scene_status_item_lyrics_architecture.md`](file:///Users/kael/.gemini/Projects/taichi_launcher/kb/macos27_scene_status_item_lyrics_architecture.md)；工作区暂未 `git commit` / `git push`，待实机验证后统一提交。

### 2026-12-01 补充调优：状态栏歌词滚屏调频至 8Hz + 非定时器防跳步
- 用户实测 `3Hz` 存在明显卡顿并选定 **8Hz 丝滑均衡方案**。
- 修改 `Sources/TaiChi/Island/MenuBarLyricManager.swift`：
  - `sceneScrollInterval`: `1.0 / 3.0` -> `0.125` (8Hz)
  - `sceneScrollStep`: `5.0` -> `2.0` (`16pt/sec`，在 2x Retina 下精确对应 `4px` 整数像素步长)
  - `scrollDwellDistance`: `15.0` -> `16.0` (8 拍 = `1.0s` 起止停顿)
  - 新增 `updateLyric(advanceScroll: Bool = false)`：仅 `scheduleNextTickIfNeeded` 的滚动定时器传入 `advanceScroll: true`，`elapsedTime` / `currentLyrics` 等 Combine 观察者调用不再误推进 `scrollOffset`，消除错拍跳顿。
- 构建验证：`bash build_app.sh` (`DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer`) -> `Build complete! (3.83秒)`，完成 `TaiChi.app` 重签名（待重启实测确认后闭环提交）。

### 2026-12-01 补充调优 #2：提速至 20pt/s + 每句单次滚动到最右停住
- 根据用户反馈，调整 [Sources/TaiChi/Island/MenuBarLyricManager.swift](Sources/TaiChi/Island/MenuBarLyricManager.swift)：
  - 保持 **8Hz (`0.125s`)** 顺滑帧率与多屏 XPC 节流，将 `sceneScrollStep` 提升至 `2.5pt`（**`20pt/s`**，2x Retina 下精确对应 `5px` 整数步长），`legacyScrollStep` 同步调为 `2.0pt`（`0.1s` = `20pt/s`），`scrollDwellDistance = 15.0pt`（句首停顿 `0.75s`）。
  - 去掉 `bakeSceneLyricImage` 尾部多余的循环留白（`stripW = ceil(measuredWidth + pad * 2)`），使句尾可干净对齐右边界。
  - 新增 `hasFinishedCurrentLyricScroll` 状态位：单句到达 `cachedMaxScrollPt`（及兼容模式 `maxDistance`）后停在最右侧并置 `isScrolling = false`、`hasFinishedCurrentLyricScroll = true`，由 `scheduleNextTickIfNeeded` 立即切换至 `0Hz` 单次定时器，不再触发第二次循环（仅在切句、暂停或重新播放时重置）；同时阻止 `needsRebake` 中的 `!isScrolling` 误触发二次重绘。
- 构建验证：`bash build_app.sh` -> `Build complete! (3.09秒)`，完成 `TaiChi.app` 重签名（待重启确认后本地提交并闭环）。

## 验证结论（双轨闭环）
1. **质量与实机验证**：
   - `bash build_app.sh` 终版构建通过（`Build complete! (3.09秒)` + `TaiChi.app` 重签名完成）。
   - 实机 `sample` 验证主线程 `RenderBox` / `RBLayer` 占用 `0/2122 (0.0%)`，主线程 `86.2%` 处于休眠态；状态栏 `8Hz / 20pt/s` 单句单次滚动至右端停住及 MusicFree 红心状态同步（`title` 防抹除 + 重注补推 + `.onAppear` 节流同步）经用户验收通过。
2. **交付追溯**：
   - 本地 `main` 提交：`f018be3`（含 `ExpandedPanelView.swift`、`IslandView.swift`、`MediaObserver.swift`、`MenuBarLyricManager.swift`、`ServerManager.swift`，共 5 个 Swift 文件，未推送远端）。
   - 知识库沉淀：`kb/power_optimization_architecture.md`、`kb/macos27_scene_status_item_lyrics_architecture.md`。
