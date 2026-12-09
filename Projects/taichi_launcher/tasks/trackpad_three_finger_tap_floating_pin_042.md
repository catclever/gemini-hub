---
id: trackpad_three_finger_tap_floating_pin_042
title: 为悬浮应用增加三指轻拍触控板钉住与解钉隐藏手势
status: completed
priority: high
tags:
- floating-apps
- gesture
- trackpad
session: conversation://2fd72e41-27f6-467d-b9b1-584d2f654c9c
---

# 为悬浮应用增加三指轻拍触控板钉住与解钉隐藏手势

## 任务目标与背景
1. Add `Sources/TaiChi/TrackpadGestureManager.swift` using `dlopen`/`dlsym` on `MultitouchSupport.framework` (`MTDeviceCreateList`, `MTRegisterContactFrameCallback`, `MTUnregisterContactFrameCallback`, `MTDeviceStart`, `MTDeviceStop`, `MTDeviceRelease`) to detect strict 3-finger taps on trackpad (zero polling, peak == 3 active fingers, short duration & low displacement threshold, cooldown, safe teardown with >=50ms sleep before `MTDeviceStop`, and `NSWorkspace.didWakeNotification` re-registration). Wire `start()`/`stop()` in `TaiChi.swift` (`AppDelegate`).\n2. Update `Sources/TaiChi/ServerManager.swift` (`handleHSEventRequest`) to parse `bundleID`/`bundleId` and pass it to `BrainManager.shared.handleEvent`.\n3. Update `Sources/TaiChi/BrainManager.swift`: unify `pinnedApps` matching to prioritize `FloatingApp.id` (`bundleIdentifier`) with `app.name` fallback; add `handleThreeFingerTap()` guarded by `isSpaceTransitioning` and `isFloatingFeatureEnabled` with two-tier target lookup (top-most visible window under `CGEvent(source: nil)?.location` matching `floatingApps`, falling back to `NSWorkspace.shared.frontmostApplication` matching `floatingApps`). First tap pins (`📌 已钉住 <name>`); second tap unpins and sends `hideApp` (`📍 已解钉并隐藏 <name>`).\n4. Sync `Sources/TaiChi/Resources/Hammerspoon/actions/floating_action.lua` and `taichi_client_init.lua` with `hammerspoon/v3`.\n5. Build with `bash build_app.sh` (without auto-killing/restarting TaiChi).\n6. KB references: `/Users/kael/.gemini/Projects/taichi_launcher/kb/macos_space_transition_gotchas.md`, `kb/power_optimization_architecture.md`, `kb/playbook.md`, `/Users/kael/.gemini/Projects/hammerspoon/kb/taichi_local_repo_and_integration.md`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 阶段性验证记录（已构建 TaiChi.app，待实机手势验收）
- 质量与功能验证：
  - `swiftc -swift-version 6` 沙盒单元测试 (`TestHarness.swift` + `TrackpadGestureManager` + `BrainManager`)：Exit 0，`ALL_TESTS_PASSED`（校验 `MTTouch` 96B ABI 布局、三指轻拍检测、四指/二指拒绝、位移 > 0.05 与长按 > 0.35s 拒绝、0.25s 防抖、`BrainManager` 统一 `bundleID` 钉住状态与切屏锁防护）。
  - `bash build_app.sh`（`/Users/kael/Projects/taichi_launcher`）：Exit 0，`Build complete! (3.12秒)`，`codesign --verify --deep --strict TaiChi.app` 通过（无新增警告/错误）。
- 交付产物：`/Users/kael/Projects/taichi_launcher/TaiChi.app`（遵循规则未自动 kill 或重启进程）。待公主手动重启 `TaiChi.app` 实机测试三指轻拍后归档 `completed`。

## 验证结论
- 质量与功能验证：
  - `swiftc -swift-version 6` 沙盒单元测试 (`TestHarness.swift`)：Exit 0，`ALL_TESTS_PASSED`。
  - `bash build_app.sh`（`/Users/kael/Projects/taichi_launcher`）：Exit 0，`Build complete! (3.12秒)`，`codesign --verify --deep --strict TaiChi.app` 通过。
  - 实机交互验收：用户在 macOS 27.2.1 (`26B131`) 重启 `TaiChi.app` 实机测试三指轻拍，反馈“手感可以的”。
- 交付产物：`/Users/kael/Projects/taichi_launcher/TaiChi.app`（及备份 `.swift.bak`）。
