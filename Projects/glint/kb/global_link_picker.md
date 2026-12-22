---
title: 全局 Fn+点击抓链与本地固定代码签名规范 (GlobalLinkPickerMonitor)
description: Glint 全局 Fn+点击 CGEventTap + AX 抓链唤起 Velja 选择器、3s 意图宽限期、Mode B 对齐与本地固定代码签名
  TCC 持久化规范。
date: '2026-12-22'
---

## 1. 定位与架构分工
- **全局跨应用抓链（`GlobalLinkPickerMonitor`）**：基于 `CGEvent.tapCreate(tap: .cgSessionEventTap, place: .headInsertEventTap, options: .defaultTap, ...)` 监听 `.leftMouseDown` 与 `.leftMouseUp`，覆盖第三方浏览器（Chrome / Zen / Arc / Edge / Safari）及 Electron 应用内部未走系统 LaunchServices 的网页链接。
- **Glint 内部交互边界**：`GlobalLinkPickerPolicy.isEligibleTargetProcess` 严格跳过 Glint 自身 PID（`dev.local.glint`）与 Velja（`com.sindresorhus.Velja`）。Mode A（`PeekWindowController`）与 Mode B（`ToolWindowController`）继续走零权限、高精度的 `WKNavigationDelegate`（`decidePolicyFor` + `createWebViewWith`）触发 `BrowserHandoff.openInVeljaPrompt(_:)`（含 `URLRouter.sanitize` 去追踪与无 Velja 时的原生 `NSMenu` 降级）。

## 2. 配置规范（`~/.config/glint/config.json`）
在 `GlintConfig.globalLinkPicker`（`GlobalLinkPickerConfig`）提供向后兼容字段：
- `enabled` (`Bool`，默认 `true`)
- `modifier` (`String`，默认 `"fn"`；支持 `"fn"` / `"option"` / `"control"` / `"shift"` / `"command"` 及 `+` 组合)
- `sanitizeURL` (`Bool`，默认 `true`)
- `promptAccessibilityOnLaunch` (`Bool`，默认 `true`，仅在启用且未获辅助功能授权时每轮启动引导弹窗一次，未授权时安全降级并监听激活/定时轮询自动挂载 tap)
- `intentGraceSeconds` (`Double`，默认 `3.0`；省略或 `null` 时取 `3.0`，显式设 `0`/负数/`NaN`/`±inf` 归一化为 `0.0` 即禁用)

## 3. 3s `Fn+点击` 意图宽限期（异步跳转 / 企微工作台兼容）
- **背景**：企业微信工作台等应用卡片无静态 `AXURL`，点击后异步换取 SSO 票据再调 LaunchServices 打开外部链接，用户常在跳转前已松开 `Fn`。
- **机制**：
  1. `GlobalLinkPickerMonitor` 在外部合资格进程（非 Glint 自身、非 Velja）捕获匹配修饰键的 `.leftMouseDown`，若 AX 未提取到直达 URL（或 `AXUIElementCopyElementAtPosition` 未命中且前台应用合资格），记录 `pendingClickIntentInstant = ContinuousClock.now`；若 AX 成功抓链并吞掉点击、点击自身/Velja、配置禁用、`intentGraceSeconds <= 0` 或 `stop()`，则清空。
  2. `GlintAppDelegate.routeIncomingURLs(_:)` 收到非 `forcePeek` 的外部 URL 时，仅当 `isGlobalLinkPickerInitialized` 时调用 `consumeActiveClickIntent()`（**一次性消费**，立即清零）；在宽限期内且 `enabled` 时优先调用 `handoff.openInVeljaPrompt(pickerURL)`（返回 `.unavailable` 则降级常规路由）。
  3. 一次性消费确保用户在 Velja 选择器里再选中 Glint 时不会死循环。
  4. **前提说明**：需该来源应用的外部链接经过 Glint（例如在 Velja 中配置规则将企业微信来源链接指向 Glint）。

## 4. macOS 工程约束与稳定性规范
1. **WindowServer 响应保护与成对事件吞吐**：仅在命中目标修饰键时进入 AX 查询，设置 `AXUIElementSetMessagingTimeout`（`0.12s`）与最大父链深度（`12`）及 `CFEqual` 环检测；禁止将 `AXWebArea` / 输入框 / 非链接 `AXImage` 误判为链接；拦截 `.leftMouseDown` 后必须成对吞掉 `.leftMouseUp`（带 3s 超时重置），并异步在 `@MainActor` 调起 `BrowserHandoff.openInVeljaPrompt(_:)`；收到 `.tapDisabledByTimeout` / `.tapDisabledByUserInput` 时自动 `CGEvent.tapEnable` 恢复。
2. **异步预热浏览器无障碍树**：监听 `NSWorkspace.didActivateApplicationNotification`，异步对 Chromium/Electron 设置 `AXEnhancedUserInterface` + `AXManualAccessibility`，对 Gecko/Firefox/Zen 设置 `AXEnhancedUserInterface`，避免首次点击现场建树卡顿。
3. **固定本地签名保障 TCC 持久化**：`scripts/setup_codesign_cert.sh` 通过 `/usr/bin/openssl` 生成自签 `codeSigning` 证书 `"Glint Local Dev Signing"` 导入 `login.keychain-db` 并设为信任（`security add-trusted-cert -r trustRoot -p codeSign`）；`scripts/build_app.sh` 自动优先选用该身份签名（不加无 entitlement 的 `--options runtime`），使系统辅助功能权限绑定到证书叶哈希而不再随重编译失效。
