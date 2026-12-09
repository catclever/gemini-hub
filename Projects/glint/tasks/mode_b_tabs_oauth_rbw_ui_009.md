---
id: mode_b_tabs_oauth_rbw_ui_009
title: 'Mode B 进阶 UI: 动态子标签、OAuth 弹窗、Bitwarden ⌘⇧L 与 7 分组 Deck 横滚'
status: completed
priority: high
tags:
- mode-b
- ui
- bitwarden
- subtabs
- oauth
session: 25790616-5d7d-4c49-98d2-aaae8b20f35d
---

# Mode B 进阶 UI: 动态子标签、OAuth 弹窗、Bitwarden ⌘⇧L 与 7 分组 Deck 横滚

## 任务目标与背景
Mode B 进阶 UI（Task 2）：实现工具内动态多标签栏（方案 A）、保留 `window.opener` 的 OAuth 子弹窗、Bitwarden `rbw` (`⌘⇧L`) 原生自动填充与 `pinentry-mac` 自动解锁、Mode A `⌘⇧A` 借用 Mode B 共享登录态重载、Deck 栏横向滚动支持 7 分组及跨 Deck 共享工具（`Excalidraw`）停留原分组修复。

## 目标产物
- `Sources/Glint/BitwardenService.swift`（`rbw` CLI 进程桥接、`pinentry-mac` 解锁、匹配与选单、JS 注入、TOTP 剪贴板）
- `Sources/Glint/ToolSubTabBarView.swift`（动态 `28pt` 极简多标签栏，单页自动隐藏）
- `Sources/Glint/OAuthPopupController.swift`（真 `WKWebView` 子窗，`window.opener` & `webViewDidClose` 支持）
- `Sources/Glint/ToolWindowController.swift`（多标签栈、`⌘W` 优先关子标签、OAuth 弹窗、`⌘⇧L` 填充、7 分组横向滚动、跨 Deck 同 ID 停留当前 Deck、`data:text/html` 加载）
- `Sources/Glint/PeekHeaderView.swift` & `Sources/Glint/PeekWindowController.swift` & `Sources/Glint/GlintApp.swift`（`⌘⇧A` 共享登录态重开、`⌘⇧L` 自动填充、Toast 轻提示、authenticated Peek 接入）

## 验证结论
（待定）

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（编译 + 单测 + 合入）
- **质量**：`dev` 子代理在独立沙盒复制树 `scratch/glint_009` 中使用 Xcode 工具链执行完整编译与单测：
  - `swift build --disable-sandbox` → `Build complete! (2.33s)`，0 错误 0 Swift 6 并发警告；
  - `swift test --disable-sandbox` → `Executed 59 tests, with 0 failures (0 unexpected)`。
- **合入**：`merger` 子代理已将 4 份旧版文件备份至 `.drafts/backups/`，并将全部 7 份 `_task_009` 草稿按 SHA-256 校验合入 `Sources/Glint/`，源码目录零残留。
- **环境配置与迁移**：已安装 `pinentry-mac (1.3.1.1)`、配置 `rbw` 指向 `/opt/homebrew/bin/pinentry-mac`，并从 Ferdium 本地缓存导出全部 7 个分组（25 条工具项 / 24 个独立工具，含 `Icon Fetcher Pro`）及 21 张自定义 PNG 图标至 `~/.config/glint/config.json` 与 `~/Library/Caches/dev.local.glint/favicons/`。
- **待实机验收**：即将打包 `build/Glint.app` 并执行在屏实机回归验证。

- **实机打包与在屏验证**：
  - `bash scripts/build_app.sh` 编译打包成功（8.17s）并注册 LaunchServices；
  - `file ~/Library/Caches/dev.local.glint/favicons/*.png` 确认全部 21 张 Ferdium 自定义 PNG 图标完好无损，`~/.config/glint/config.json` 正确包含 7 个分组（`Daily` / `mail-box` / `On Cloud` / `工作` / `Designer` / `Tools` / `Musician`）与 `Icon Fetcher Pro`（`data:text/html`）；
  - `verify_mode_b.sh` 全部通过（百度冷启动仅弹 Mode A `layer=4`，无 URL 启动弹 Mode B `layer=3`，Mode B 开着时 Google 外链弹 Mode A `layer=4` 浮于上层），最终保持 Mode B 停靠在屏待用户实机体验。
