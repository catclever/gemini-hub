---
id: window_level_hide_hibernation_and_release_bundle_014
title: 优化 Glint 隐藏保活休眠、普通层级全 Space 常驻并打包 Release 安装
status: completed
completed_at: 2026-12-30T07:58:11.550Z
priority: high
tags:
- mode-a
- mode-b
- hibernation
- window-level
- release
session: d25f347a-2455-4c3e-9789-ebf7f850452b
---

# 优化 Glint 隐藏保活休眠、普通层级全 Space 常驻并打包 Release 安装

## 任务目标与背景
优化 Glint 窗口层级、隐藏保活休眠机制并打包发布 Release 版本至 `/Applications/Glint.app`：
1. 保持 `LSUIElement = true` 与 `.accessory` 策略，确认无 macOS Dock 图标（保留 Mode B 左侧窄轨 `deckButton`）。
2. Mode B 三指轻拍仅 `orderOut` 隐藏窗口并归还焦点（若无同级可见窗口则 `NSApp.hide(nil)`），修改 `HibernationPolicy.requiresAppNapSuppression` 使所有 `.active` 工具在正常 `hibernateAfterMinutes` 休眠周期前维持 App Nap 抑制、全部休眠后再释放，且 `presentFromLauncher()` 优先直达上次仍活跃的工具页。
3. 将 `ToolWindowPanel`、`PeekPanel`（移除 `.nonactivatingPanel`）、`OAuthPopupPanel` 全部改为 `isFloatingPanel = false` + `level = .normal` + `hidesOnDeactivate = false` + `canJoinAllSpaces`，使窗口可被其他 App 压住同时在每个 Space 存在；`PeekWindowController` 的全局 `Esc` Carbon 热键限定仅在 `windowDidBecomeKey` 时注册、`windowDidResignKey` 时注销。
4. 通过 `scripts/build_app.sh --release --install` 编译、签名、安装 `/Applications/Glint.app` 并执行 `lsappinfo` 与 `CGWindowListCopyWindowInfo` 在屏验收。

参考知识文档：
- `/Users/kael/.gemini/Projects/glint/kb/architecture_spec.md`
- `/Users/kael/.gemini/Projects/glint/kb/webkit_proxy_and_hotkey.md`
- `/Users/kael/.gemini/Projects/glint/kb/graveyard/appkit_cold_launch_weak_delegate.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量验收（单元测试与 Release 构建/签名）**：
   - `dev` 在隔离验证目录执行 `swift test`：`Executed 85 tests, with 0 failures (0 unexpected) in 0.034 (0.045) seconds`（含 `HibernationPolicyTests.testRequiresAppNapSuppressionWhileAnyToolIsActive` 等 5 项测试全部通过）；按单次执行准则直接复用该结果。
   - Release 打包与安装：`bash scripts/build_app.sh --release --install` 退出码 `0`（`Build complete! (34.85秒)`），完成 `/Users/kael/Projects/glint/build/Glint.app` 与 `/Applications/Glint.app` 组装、ad-hoc 签名及 `lsregister -f` 注册。
   - 签名与无 Dock 校验：`codesign --verify --deep --strict /Applications/Glint.app` 返回 `codesign_verify=OK`；`PlistBuddy` 读取 `LSUIElement` 为 `true`；运行时 `NSRunningApplication.activationPolicy` 实测 `pid=17562 activationPolicy=1 (accessory=1)`。
   - 在屏窗口层级实测（`CGWindowListCopyWindowInfo([.optionOnScreenOnly], kCGNullWindowID)`）：
     - Mode B（`open -a /Applications/Glint.app`）：`number=29605 pid=17562 layer=0 onscreen=true alpha=1.0 bounds={X=420, Y=177, Width=1245, Height=834}`。
     - Mode A（`open -a /Applications/Glint.app "https://example.com"`）：`number=29611 pid=17562 layer=0 onscreen=true alpha=1.0 bounds={X=-974, Y=-110, Width=800, Height=540}`，Mode B 与 Mode A 均处于普通窗口层级（`layer=0`）。
2. **交付追踪（本地打包状态）**：
   - 已安装至 `/Applications/Glint.app` 并由 LaunchServices 注册完成，当前运行进程 PID `17562`。
   - 当前看板置为 `in_review`，待公主手动体验三指轻拍隐藏保活、跨 Space 跟随及普通层级压盖表现后验收；开发子代理保留挂起以备微调。
