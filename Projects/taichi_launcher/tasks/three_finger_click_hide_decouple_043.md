---
id: three_finger_click_hide_decouple_043
title: 重构悬浮应用交互为三指物理按压直接隐藏并与钉住解耦
status: completed
completed_at: 2026-12-07T06:12:44.313Z
priority: high
tags:
- floating-apps
- gesture
- refactor
session: conversation://2fd72e41-27f6-467d-b9b1-584d2f654c9c
---

# 重构悬浮应用交互为三指物理按压直接隐藏并与钉住解耦

## 任务目标与背景
Refactor 3-finger floating app gesture based on user feedback to eliminate false triggers and decouple Pin from Hide:\n1. Replace bare 3-finger tap recognition in `Sources/TaiChi/TrackpadGestureManager.swift` with physical 3-finger click (`CGEventTap` on dedicated thread intercepting `.leftMouseDown`/`.leftMouseDragged`/`.leftMouseUp` using `Unmanaged.passUnretained(event)` on pass-through, and swallowing the entire down/drag/up sequence ONLY when `MultitouchSupport` reports 3 active touching fingers AND synchronous hover check finds a floating app directly under the cursor).\n2. Remove Focus Fallback completely (strictly hover-only over floating window; cursor on non-floating windows or empty desktop passes click through untouched).\n3. Decouple Hide from Pin in `Sources/TaiChi/BrainManager.swift`: replace `handleThreeFingerTap()` with `hideFloatingAppFromGesture(_:)`, which clears any existing pin on that app and hides it immediately (`🙈 已隐藏 <name>` or `📍 已解钉并隐藏 <name>`). Keep `Ctrl+H` (`togglePin`) independent.\n4. Sync `TaiChiSettings` (`floatingApps`, `isFloatingFeatureEnabled`, `NSScreen.screens` quartz/cocoa frames) into `TrackpadGestureManager` lock-protected snapshot via Combine/NotificationCenter (zero polling), and sync `isSpaceTransitioning` from `BrainManager`.\n5. Build `TaiChi.app` via `bash build_app.sh` (without auto-killing/restarting).\n6. KB references: `/Users/kael/.gemini/Projects/taichi_launcher/kb/power_optimization_architecture.md`, `/Users/kael/.gemini/Projects/taichi_launcher/kb/macos_space_transition_gotchas.md`, `/Users/kael/.gemini/Projects/taichi_launcher/kb/playbook.md`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 阶段性验证记录（已构建 TaiChi.app，待实机交互验收）
- 质量与功能验证：
  - `swiftc -swift-version 6` 沙盒单元测试 (`TestHarness.swift`)：Exit 0，`📊 Test Results: 65 passed, 0 failed`（验证 1/2/4 指拒绝、无物理按压不触发、0.04s 3->2 容错边界、修饰键放行、`.leftMouseDown`/`.leftMouseDragged`/`.leftMouseUp` 完整吞并、tap disabled 复位、0.25s 冷却、严格 Hover Only 遮挡检测无 Focus Fallback、`hideFloatingAppFromGesture` 自动清钉隐藏与 `togglePin` 解耦、切屏锁同步）。
  - `bash build_app.sh`（`/Users/kael/Projects/taichi_launcher`）：Exit 0，`Build complete! (4.11秒)`，`codesign --verify --deep --strict TaiChi.app` 通过。
- 交付产物：`/Users/kael/Projects/taichi_launcher/TaiChi.app`（及备份 `.swift.bak`；遵循规则未自动 kill 或重启进程）。待用户手动重启 `TaiChi.app` 实机测试后归档 `completed`。
