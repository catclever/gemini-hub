---
id: fn_click_intent_grace_window_020
title: GlobalLinkPicker 新增 3s Fn+点击 意图宽限期以支持异步跳转应用
status: completed
priority: medium
tags:
- cgeventtap
- velja
- wecom
- grace-window
session: conversation://18ffe720-1cde-4d9b-a608-c2a0ffe9cec9
---

# GlobalLinkPicker 新增 3s Fn+点击 意图宽限期以支持异步跳转应用

## 任务目标与背景
Add a configurable 3-second one-shot Fn+Click intent grace window (intentGraceSeconds = 3.0) so asynchronous/delayed URL launches (e.g., WeCom workbench cards resolving SSO tickets before calling LaunchServices) trigger Velja's browser picker even after the user releases Fn immediately after clicking.
Targets:
- Sources/GlintCore/GlintConfig.swift (GlobalLinkPickerConfig.intentGraceSeconds default 3.0, backward-compatible decode/encode)
- Sources/GlintCore/GlobalLinkPickerPolicy.swift (normalizedIntentGraceSeconds, isClickIntentActive)
- Sources/Glint/GlobalLinkPickerMonitor.swift (record pendingClickIntent on eligible external modifier+click with no AX URL; clear on direct AX swallow/stop/disable; one-shot consumeActiveClickIntent)
- Sources/Glint/GlintApp.swift (routeIncomingURLs consumes active intent when !forcePeek and forwards to handoff.openInVeljaPrompt with normal-routing fallback)
- Tests/GlintTests/GlobalLinkPickerPolicyTests.swift & GlintConfigTests.swift
KB refs: global_link_picker.md, playbook.md, graveyard/appkit_cold_launch_weak_delegate.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - 复用 `dev` 隔离沙盒单次验证结果：`swift test --disable-sandbox` 退出码 `0`，`Build complete! (12.63s)`，**107 tests, 0 failures**（`GlintConfigTests` 14/14，`GlobalLinkPickerPolicyTests` 7/7）。
  - 桌面实测验证：企业微信工作台按住 `Fn` 点击确认会触发 Velja 选择器（异步 SSO 跳转延迟）；新增 3s 一次性消费宽限期支持松手后自动转弹 Velja 选择器。
- **交付与环境流向**：
  - 6 份 `_task_020` 草稿已合入主源码目录（备份于 `.drafts/backups/task_020/`，无残留草稿/备份文件）。
  - 已执行 `bash scripts/build_app.sh --release --install` 重新构建（`10.93s`）、使用 `'Glint Local Dev Signing'` 签名并安装至 `/Applications/Glint.app` 且完成 `lsregister -f` 注册。
