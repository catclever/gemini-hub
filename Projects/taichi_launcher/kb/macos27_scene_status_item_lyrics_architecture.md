---
title: macOS 27+ NSSceneStatusItem 状态栏歌词架构与多屏零子视图规范
description: 更新 macOS 27+ NSSceneStatusItem 状态栏歌词规范，记录 8Hz (0.125s/2.5pt, 20pt/s)
  单次滚动到最右边即停住 (hasFinishedCurrentLyricScroll) 的 0Hz 节能逻辑与 advanceScroll 防错拍保护。
date: '2026-12-01'
---

# macOS 27+ `NSSceneStatusItem` 状态栏歌词架构与多屏零子视图规范

## 1. 宿主机制与多屏 Replicant 陷阱 (macOS 27.2.1 / Build 26B131 实证)

1. **`NSSceneStatusItem` 虚拟 Scene 窗口**：
   - macOS 27 起，`NSStatusBar.system.statusItem` 实际实例为私有子类 **`NSSceneStatusItem`**（由 **`MenuBarAgent`** 托管渲染），其 `button.window` 为虚拟代理窗口（`frame = (0, 0, w, 0)`），导致传统 `Floating Overlay NSPanel` 坐标脱屏至左下角屏幕外。
2. **单屏 vs 多屏的核心差异 (`_replicants`)**：
   - **单屏 (`_replicants == nil`)**：在 `statusItem.button` 内挂载 `NSTextField` 子视图跑 10Hz 滚动仅约 `1%` CPU，极易掩盖架构隐患；
   - **多屏 (`_replicants != nil`)**：外接显示器后，macOS 27 的 `NSSceneStatusItem` 依然启用传统 Replicant 快照引擎（`_updateReplicantsUnlessMenuIsTracking:` -> `_redrawReplicantSnapshot:sourceView:`）配合 `_variantScene` 为副屏生成菜单栏镜像。
   - 每次 `_redrawReplicantSnapshot` 会临时调用 `[sourceView setAppearance:]` 传入子视图 `NSTextField`，触发 `NSTextField.setNeedsDisplayInRect:` -> `NSStatusBarWindow._viewHierarchyDidUpdate` -> `NSStatusItem._windowNeedsReplicantUpdate:` 与 AutoLayout (`NSISEngine`) 重算，形成 **100% 主线程自激死循环**（实测 `TaiChi` 飙升至 `92.5% CPU`、`WindowServer 41.7%`、`MenuBarAgent 18.0%`）。
3. **`MediaRemoteAdapter` 状态澄清**：
   - macOS 27.2.1 下 `/usr/bin/perl mediaremote-adapter.pl ... stream` 与 `get` 通道均工作正常（`test` 退出码 0）。

---

## 2. 终极渲染架构规范 (`MenuBarLyricManager.swift`)

在 `createStatusItem()` 及 `updateOverlayPosition()` 中通过运行时探测 `detectSceneHostedStatusItem(_:)` 进行双模式分流：

### A. macOS 27+ Scene 托管模式 (`isSceneHostedStatusItem == true`) — 零子视图 Pre-Baked `CGImage` 模板条
1. **严禁任何子视图与几何监听**：
   - **禁止**向 `statusItem.button` 添加任何 `NSView` / `NSTextField` 子视图（保持 `button.subviews` 为空）；
   - **禁止**开启 `button.postsFrameChangedNotifications = true`；
   - **禁止**使用带懒加载 `drawingHandler` 的 `NSImage(size:flipped:drawingHandler:)`（否则 AppKit 会在每次 Replicant 快照时重新执行 CoreText 排版）。
2. **离屏预烘焙 CoreText `CGImage` + 单次匀速视口裁剪**：
   - 仅在切歌/切句（或屏幕缩放因子变更）时，用 CoreText (`CTLineCreateWithAttributedString` + `CTLineDraw`) 将完整歌词行以纯黑遮罩一次性光栅化到 2x 离屏 `CGContext` -> `CGImage`（关闭 LCD 次像素平滑 `setAllowsFontSmoothing(false)` 以免透明边缘灰边）；画布宽 `stripW = ceil(measuredWidth + pad * 2)`（无末尾循环空白）。
   - 通过 `button.imagePosition = .imageOnly` 将具体位图 `NSImage(cgImage:size:)` 设给 `button.image` 并标记 **`isTemplate = true`**，由系统在主屏 Scene 和副屏 Replicant 中原生自适应深/浅色壁纸明暗，零灰底且绝不脱屏；
   - 超长歌词采用**每句单次滚动**策略：起首停顿 `0.75s`（`scrollDwellDistance = 15.0pt`，通过 `lastRenderedCropX` 去重实现零赋值），随后以 **8Hz (`0.125s`, `2.5pt/tick`, 等效 `20pt/s`，2x Retina 下精确对应 `5px` 整数倍位移)** 对缓存 `CGImage` 执行纯内存 `cropping(to:)` 并赋值 `button.image`。
   - **到右端即停住 (`0Hz`)**：抵达 `cachedMaxScrollPt` 时对齐右侧边缘后即刻设置 `isScrolling = false` 与 `hasFinishedCurrentLyricScroll = true`，不再循环回滚；仅在切句、暂停或恢复时重置 `hasFinishedCurrentLyricScroll = false`（屏幕分辨率变化重烘焙亦尊重该状态保持停靠右侧）。
3. **事件驱动定时器与防错拍 (`scheduleNextTickIfNeeded` & `advanceScroll`)**：
   - **停止与暂停态**：均执行 `stopTimer()`（`0Hz`），隐藏歌词/悬浮窗并恢复原生静态音符 `"♪"`（保留单击播控面板与双击跳转播放器交互）；
   - **短歌词无需滚动 & 长歌词已滚至最右端停住**：均**关闭滚动定时器**（`0Hz`），仅调度一个指向 `lyrics[currentIndex + 1].time - 0.5` 的单次 `Timer`；
   - **长歌词单次滚动进行中**：开启 `8Hz` 定时器，主线程使用 `MainActor.assumeIsolated` 传入 `updateLyric(advanceScroll: true)`（零 `Task` 分配）；`elapsedTime` / `currentLyrics` 等观察者回调仅传默认 `advanceScroll: false`，防止非定时器事件混入导致滚屏跳帧或相位抖动。

### B. macOS 13–26 兼容模式 (`isSceneHostedStatusItem == false`)
- 完整保留 `Floating Overlay NSPanel` 架构（`level = mainMenu + 3`、`hidesOnDeactivate = false`、`canHide = false`、`NotchSpaceManager.shared.notchSpace`、`activeSpaceDidChange` +0.55s 防抖及 `effectiveAppearance` 自适应颜色），同步采用 `20pt/s`（`0.1s / 2.0pt`）与每句单次滚动停住，暂停与停止态同样隐藏悬浮窗并恢复 `"♪"`。

### C. 全局 Popover 事件监听防泄漏 & 红心按需同步
- `NSPopover` 必须设置 `delegate = self`，仅在 `show` 时按需注册 `popoverEventMonitor`，并在 `popoverDidClose(_:)` 及 `removeStatusItem()` 时立即 `NSEvent.removeMonitor` 清理。
- `MenuBarPlayerView` `.onAppear` 触发 `MediaObserver.shared.syncLikeStatusIfNeeded()`，确保重启后打开弹窗即可补齐红心状态。

---

## 3. macOS 27.2+ 构建工具链说明 (`SwiftUIMacros`)

- macOS 27.2 的 `CommandLineTools` SDK (`MacOSX27.2.sdk`) 未附带 `libSwiftUIMacros.dylib`，直接 `swift build` 会报 `plugin for module 'SwiftUIMacros' not found`。
- 构建脚本 `build_app.sh` 需优先导出完整 Xcode 工具链：`DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer`。
