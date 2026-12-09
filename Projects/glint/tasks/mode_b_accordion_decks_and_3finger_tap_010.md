---
id: mode_b_accordion_decks_and_3finger_tap_010
title: 'Mode B UX: 平铺手风琴分组抽屉与三指轻拍关闭手势'
status: completed
priority: high
tags:
- mode-b
- ux
- gesture
- deck-accordion
session: 25790616-5d7d-4c49-98d2-aaae8b20f35d
---

# Mode B UX: 平铺手风琴分组抽屉与三指轻拍关闭手势

## 任务目标与背景
Mode B 体验打磨：
1. **平铺手风琴分组抽屉（Accordion Decks）**：将 `DeckSwitcherOverlayView` 从弱感知的顶部横条改为竖向平铺全部 7 个分组（醒目分组标题行 + 图标 + 工具计数 + 折叠态小图标预览 + 展开/收起箭头），默认仅展开当前活跃分组并自动收起其他分组，点击分组标题一键展开/切换并同步左侧 44pt 窄轨，同时持久化记忆上次停留的 `selectedDeckID`。
2. **触控板关闭手势升级为「三指轻拍（Three-Finger Tap）」**：新增 `GlintCore/ThreeFingerTapDetector.swift` 及完整单元测试，替换三指捏合触发逻辑；严格校验 `0 -> ... -> 3 -> ... -> 0` 完整抬起、短时长（<= 380ms / 总序列 <= 500ms）、极小位移（质心漂移 <= 0.06、跨度变化 <= 0.06），并在出现 4+ 指或滚动/缩放/拖拽事件时污染序列，杜绝误触且不干扰系统三指切桌面/调度中心与网页双指缩放。

## 目标产物
- `Sources/GlintCore/ThreeFingerTapDetector.swift` + `Tests/GlintTests/ThreeFingerTapDetectorTests.swift`
- `Sources/Glint/TrackpadPinchMonitor.swift`（切换为 `ThreeFingerTapDetector` + 滚动/缩放/拖拽事件污染防护 + `/tmp/glint_pinch.log` 诊断日志）
- `Sources/Glint/ToolWindowPanel.swift` & `Sources/Glint/PeekPanel.swift`（向 `TrackpadPinchMonitor` 透传 `.scrollWheel`/`.magnify`/`.swipe`/`.rotate`/`.leftMouseDragged` 污染信号）
- `Sources/Glint/ToolWindowController.swift`（平铺手风琴 7 分组 UI + 记忆上次分组 `glint.modeB.selectedDeckID`）

## 验证结论
（待定）

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（编译 + 单测 + 合入）
- **质量**：`dev` 子代理在独立沙盒复制树 `scratch/glint_010` 一次性完成编译与全套单测：
  - `swift build --disable-sandbox` → `Build complete! (14.49秒)`，0 错误 0 Swift 6 并发警告；
  - `swift test --disable-sandbox` → `Executed 68 tests, with 0 failures (0 unexpected)`（含新增 9 项 `ThreeFingerTapDetectorTests`）。
- **合入**：`merger` 子代理已将 `TrackpadPinchMonitor.swift`、`ToolWindowController.swift` 原版备份至 `.drafts/backups/`，并将全部 4 份 `_task_010` 草稿按 SHA-256 校验合入，源码目录零残留。
- **待实机验收**：即将打包 `build/Glint.app` 并拉起 Mode B 验证手风琴分组与三指轻拍关闭。

- **实机打包与在屏验证**：`bash scripts/build_app.sh` 编译打包成功（3.70s），`open -a build/Glint.app` + `CGWindowListCopyWindowInfo` 确认 Mode B 手风琴分组窗口在屏显示（`ON_SCREEN_GLINT_WINDOWS=1`, `layer=3`, `bounds=(1420, 115, 624x1135)`），已清空 `/tmp/glint_pinch.log` 待用户实测三指轻拍关闭。

### Rework Verification — Focus Activation & Indirect Touch Fix
- **Root Cause**: `ToolWindowPanel` carried `.nonactivatingPanel` in `styleMask` while custom views (`DeckAccordionHeaderView`, `DeckToolCardView`, `ToolRailItemView`) did not request activation; clicking back into Glint from another app left `isKeyWindow == false` so macOS routed trackpad `.gesture` events to the previous app. Dynamically created `ToolRailView` / `ToolSubTabBarView` subviews also lacked recursive `.indirect` touch opt-in.
- **Merged Changes (5 files)**:
  - `Sources/Glint/ToolWindowPanel.swift`: Removed `.nonactivatingPanel`; added `.leftMouseDown`/`.rightMouseDown` focus activation (`NSApp.activate(ignoringOtherApps: true)` + `makeKeyAndOrderFront(nil)`) in `sendEvent(_:)`.
  - `Sources/Glint/PeekPanel.swift`: Added `.leftMouseDown`/`.rightMouseDown` focus activation in `sendEvent(_:)` when `!NSApp.isActive || !isKeyWindow`.
  - `Sources/Glint/ToolRailView.swift` & `Sources/Glint/ToolSubTabBarView.swift`: Applied `TrackpadPinchMonitor.enableIndirectTouchesRecursively(on: self)` in `setupViews()` and `update(...)`.
  - `Sources/Glint/TrackpadPinchMonitor.swift`: Added `dur`/`total` duration metrics to `TAPPED_3F` and `REJECTED(...)` telemetry plus throttled `IGNORED_NOT_KEY` diagnostics in `/tmp/glint_pinch.log`.
- **Quality Evidence**:
  - `dev` sandboxed single-run `swift build`: EXIT 0 (`3.50s`, 0 errors, 0 Swift 6 warnings).
  - `dev` sandboxed single-run `swift test`: EXIT 0 (`68/68` tests passed, `0` failures in `0.028s`).
  - `merger` promoted all 5 drafts (backups in `.drafts/backups/task_010_rework/`); `find Sources Tests \( -name '*_task_*' -o -name '*.bak' \)` returned empty.
  - `scripts/build_app.sh`: EXIT 0 (`2.64s`), old Glint stopped, ad-hoc signed, LaunchServices re-registered.
