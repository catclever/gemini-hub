---
id: global_fn_click_link_picker_018
title: 集成全局 Fn+点击 抓取链接唤起 Velja 选择器并补齐 Mode B 支持
status: completed
priority: high
tags:
- cgeventtap
- accessibility
- velja
- mode-b
session: conversation://18ffe720-1cde-4d9b-a608-c2a0ffe9cec9
---

# 集成全局 Fn+点击 抓取链接唤起 Velja 选择器并补齐 Mode B 支持

## 任务目标与背景
Integrate global modifier+click (default Fn+Click) link interception via CGEventTap + AXUIElementCopyElementAtPosition -> Velja selector into Glint, and add Fn+Click Velja picker parity in Mode B ToolWindowController.
Targets:
- Sources/GlintCore/GlintConfig.swift (GlobalLinkPickerConfig: enabled=true, modifier=.fn, sanitizeURL=true, promptAccessibilityOnLaunch=true, PartialProxyFallback compat)
- Sources/GlintCore/GlobalLinkPickerPolicy.swift (modifier matching, http/https validation, self/Velja PID exclusion, Chromium/Electron/Gecko AX prewarm bundle matching)
- Sources/Glint/GlobalLinkPickerMonitor.swift (CGEvent.tapCreate .headInsertEventTap .defaultTap on leftMouseDown/leftMouseUp, tap-disabled recovery, NSWorkspace activate AXEnhancedUserInterface prewarm, bounded kAXParentAttribute/kAXURLAttribute traversal with short AX timeout, paired down/up swallow, async BrowserHandoff.openInVeljaPrompt)
- Sources/Glint/GlintApp.swift (lazy/lifecycle wiring in GlintAppDelegate, strong retention)
- Sources/Glint/ToolWindowController.swift (Mode B Fn+Click Velja picker in decidePolicyFor and createWebViewWith)
- Tests/GlintTests/GlobalLinkPickerPolicyTests.swift & GlintConfigTests.swift
KB refs: architecture_spec.md, webkit_proxy_and_hotkey.md, velja_browser_discovery_plist.md, graveyard/appkit_cold_launch_weak_delegate.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 验证证据（Dev 沙盒单次执行复用）
- **验证命令**：`DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer CLANG_MODULE_CACHE_PATH="$PWD/.module-cache" SWIFT_MODULECACHE_PATH="$PWD/.module-cache" swift test --disable-sandbox`（于隔离沙盒副本以规范文件名执行）
- **测试结果**：Swift 6 编译零报错（`Build complete! (24.94s)`），`GlintTests.xctest` **105 tests executed, 0 failures**（含 `GlintConfigTests` 13/13、`GlobalLinkPickerPolicyTests` 6/6）。
- **合并状态**：7 份 `_task_018` 草稿已全部合入主源码目录，旧文件已备份至 `.drafts/backups/task_018/`，且确认 `Sources/` 与 `Tests/` 无残留草稿/备份文件。

## 最终验收归档
- **桌面实测确认**：用户实机确认全局 `Fn+点击`（含企业微信按住 `Fn` 触发 Velja 选择器）工作正常，并已通过 `fn_click_intent_grace_window_020` 补充 3s 一次性意图宽限期。
- **归档状态**：主版本已使用 `'Glint Local Dev Signing'` 签名安装至 `/Applications/Glint.app`（`lsregister -f` 已刷新），正式归档关闭。
