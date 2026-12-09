---
id: floating_hide_anchor_and_bundle_id_pin_021
title: 为悬浮应用隐藏补充同屏焦点锚定并支持 bundleID 钉住事件
status: completed
priority: high
tags:
- v3
- floating-apps
- taichi
session: conversation://2fd72e41-27f6-467d-b9b1-584d2f654c9c
---

# 为悬浮应用隐藏补充同屏焦点锚定并支持 bundleID 钉住事件

## 任务目标与背景
1. Sync `v3/actions/floating_action.lua` with `taichi_launcher`'s `hideAppIfOnScreen` same-space focus-anchoring logic, extract a shared helper `anchorFocusBeforeHide(app, appName, preferredScreenUUID)`, and apply it in both `hideApp` and `hideAppIfOnScreen` so hiding a frontmost floating app never causes macOS fallback focus to pull the user back to another Space.\n2. Update `v3/core/taichi_client/init.lua` so `togglePin` (`Ctrl+H`) reports both `bundleID = app:bundleID()` and `appName = app:name()`, and `hideApp` route handles optional `p.bundleID` with fallback to `p.appName`.\n3. KB references: `/Users/kael/.gemini/Projects/hammerspoon/kb/taichi_local_repo_and_integration.md`, `/Users/kael/.gemini/Projects/taichi_launcher/kb/macos_space_transition_gotchas.md`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 阶段性验证记录（已合并，待实机交互验收）
- 质量与语法验证：
  - `luajit .../test_floating_action_and_client.lua`：Exit 0，`Summary: 9 passed, 0 failed`（含 `assert(loadfile)` 编译、同屏 `setCurrentSpace(true)` 焦点锚定、PID 过滤、`desktop():focus()` 回退、`bundleID -> appName -> fallbackName` 解析与 `togglePin` 上报 `bundleID` 校验）。
  - `/opt/homebrew/bin/hs -c 'assert(loadfile("/Users/kael/Library/Services/hammerspoon/v3/actions/floating_action.lua")); assert(loadfile("/Users/kael/Library/Services/hammerspoon/v3/core/taichi_client/init.lua")); print("LUA_54_LOADFILE_OK")'`：Exit 0，`LUA_54_LOADFILE_OK`。
- 交付与同步状态：已合并至 `v3/actions/floating_action.lua` 与 `v3/core/taichi_client/init.lua`（备份 `.lua.bak`），并同步至 `/Users/kael/Projects/taichi_launcher/Sources/TaiChi/Resources/Hammerspoon/`（`cmp -s` 校验一致）。待公主手动重启 `TaiChi.app`（将自动触发 `hs.reload()`）并实机测试后归档 `completed`。

## 验证结论
- 质量与功能验证：
  - `luajit .../test_floating_action_and_client.lua`：Exit 0，`Summary: 9 passed, 0 failed`。
  - `/opt/homebrew/bin/hs -c 'assert(loadfile(...))'`：Exit 0，`LUA_54_LOADFILE_OK`。
  - 实机交互验收：用户实机重启 TaiChi 并测试后确认手感与隐藏/钉住联动符合预期。
- 交付与同步状态：已合入 `v3/actions/floating_action.lua` 与 `v3/core/taichi_client/init.lua`，并同步至 `/Users/kael/Projects/taichi_launcher/Sources/TaiChi/Resources/Hammerspoon/`（`cmp -s` 一致）。
