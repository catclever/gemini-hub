---
id: smart_routing_zen_pinned_and_mode_b_017
title: 智能分流：Zen Pinned/Essentials 直达 Zen 与 Mode B 服务默认在 Mode B 打开
status: completed
completed_at: 2026-12-30T07:58:27.666Z
priority: medium
tags:
- routing
- zen-browser
- mode-b
session: 8ad8473f-58ed-41d8-b358-8c8a89205025
---

## 需求背景
实现 Glint 智能 URL 分流路由：
1. Zen Browser 侧边栏固定（Pinned）及 Essentials（Favorites）与 `directToMainBrowserDomains` 匹配的链接在触发 Mode A 入口时自动直达 Zen Browser，不弹 Mode A。
2. Mode B 已注册工具对应的链接在外部唤起或 Mode B 跨工具弹窗时默认在 Mode B 对应工具中打开。

## 实现内容
- 新增 [ZenPinnedStore.swift](file:///Users/kael/Projects/glint/Sources/GlintCore/ZenPinnedStore.swift)：实现纯 Swift `MozLZ4` 解压器与 Zen Profile 自动发现（优先 `[Install*]` 节点，读取 `zen-sessions.jsonlz4` 与 `recovery.jsonlz4`，带 `mtime + size` 缓存失效，并过滤 auth/SSO 跳转域名）。
- 新增 [IncomingURLRoutingPolicy.swift](file:///Users/kael/Projects/glint/Sources/GlintCore/IncomingURLRoutingPolicy.swift)：实现标准化 `host + non-default port`（含 `www.` 归一化）、路径前缀特异度匹配、短链域名严格前缀保护（`share.google` 等）、同域名碰撞仲裁（更具体路径胜出，同分优先 Mode B）及深链 Sub-Tab 判定。
- 扩展 [GlintConfig.swift](file:///Users/kael/Projects/glint/Sources/GlintCore/GlintConfig.swift)、[URLRouter.swift](file:///Users/kael/Projects/glint/Sources/GlintCore/URLRouter.swift) 与 [DrawerLinkPolicy.swift](file:///Users/kael/Projects/glint/Sources/GlintCore/DrawerLinkPolicy.swift)：新增 `routeZenPinnedToMainBrowser` / `routeRegisteredToolsToModeB` 配置开关（默认 `true`）、`glint://peek?...&force=peek` 强制预览逃生通道及 `.openInTool` 跨工具路由。
- 接入 [GlintApp.swift](file:///Users/kael/Projects/glint/Sources/Glint/GlintApp.swift) 与 [ToolWindowController.swift](file:///Users/kael/Projects/glint/Sources/Glint/ToolWindowController.swift)：外部链接直达 Mode B / Zen Browser，保留未激活工具直载深链及已激活工具深链开 Sub-Tab 逻辑。
- 新增单元测试 [SmartRoutingTests.swift](file:///Users/kael/Projects/glint/Tests/GlintTests/SmartRoutingTests.swift) 并更新 [GlintConfigTests.swift](file:///Users/kael/Projects/glint/Tests/GlintTests/GlintConfigTests.swift)。

## 验证结论
- **质量验证**：`DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer CLANG_MODULE_CACHE_PATH=/tmp/glint-clang-cache SWIFT_DRIVER_CLANG_MODULE_CACHE_PATH=/tmp/glint-clang-cache swift test --disable-sandbox --package-path /Users/kael/Projects/glint` 全部通过（97 个测试用例，0 失败，包含新增 8 个 `SmartRoutingTests` 与更新后的 `GlintConfigTests`）。
- **交付状态**：已通过 `DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer bash /Users/kael/Projects/glint/scripts/build_app.sh --release --install` 完成 Release 编译、Ad-hoc 签名、安装至 `/Applications/Glint.app` 并刷新 LaunchServices 注册（`lsregister -f`）。
