---
title: Glint 核心架构与工程规格 (SwiftPM + AppBundle)
description: Glint 双模网页容器核心架构规格、窗口空间穿透机制、无痕/常驻沙盒策略及 SwiftPM + .app 打包工程结构规范。
date: '2026-11-17'
---

## 1. 系统定位与协同拓扑
- **定位**：基于 macOS 14.0+ 原生 `Swift 6 + AppKit + WKWebView` 构建的零 Electron 轻量双模网页容器（Bundle ID: `dev.local.glint`）。
- **外部协同**：
  - 上游分流器：**Velja**（识别 `Glint.app` 的 `http`/`https` Viewer 声明并将外部野生链接路由至 Glint，或调用 `glint://peek?url=<encoded_url>`）。
  - 下游主力台：**Zen Browser**（默认 Bundle ID `app.zen-browser.zen`，承接 `⌘O` 晋升链接、`⌘+点击` 链接及 `directToMainBrowserDomains` 白名单域名）。

## 2. 双模核心规格
### Mode A · 瞬态预览窗（Little Arc 模式）
- **窗口承载**：无标题栏 `NSPanel`（`.titled`, `.fullSizeContentView`, `titleVisibility = .hidden`, `.closable`, `.resizable`），`14pt` 连续圆角，深空雾灰毛玻璃（`#0F172A` @ 78% + `.hudWindow`）配 `1pt` 电弧青微光描边（`#2DD4BF` @ 35%）。
- **全屏空间穿透**：`collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary, .transient]`，在全屏终端/IDE 正上方直接弹出，严禁触发 macOS Space 横滑切换。默认 `960×720` 居中偏上，支持尺寸拖拽记忆。
- **顶栏**：`28pt` 极简顶栏，居中显示安全锁与主域名（hover 展示完整 URL），底部 `1.5pt` 电弧青加载进度线（完成后淡出）。
- **无痕沙盒与销毁**：`WKWebsiteDataStore.nonPersistent()` 纯内存隔离；按 `Esc` / `⌘W`（及可选失焦关闭）时停止加载、解绑 ScriptHandler、销毁 `WKWebView` 释放 `WebContent` 进程，并将键盘焦点无缝归还唤起前的活跃应用（记录唤起前的 `NSWorkspace.shared.frontmostApplication` 并 `activate` 或 `NSApp.hide(nil)`）。
- **核心交互**：
  - `⌘O` / `⌘Return`：取当前最终 URL 移交 Zen Browser 打开并自毁当前预览窗。
  - `⌘⇧C`：复制剥离追踪参数后的干净 URL 并顶栏轻提示 `Copied`。
  - `⌘[` / `⌘]` / `⌘R` / `⌘F`：后退、前进、刷新、右上角页内搜索。
  - 页内 `target="_blank"` 原地跳转；页内 `⌘ + 左键点击` 投递后台 Zen Browser。

### Mode B · 常驻工具抽屉（Keep-Alive 模式）
- **形态与呼出**：全局热键（默认 `⌥Space` 切换显隐，`⌥1`~`⌥6` 直达工具）贴屏幕右/左侧垂直居中悬浮；含 `44pt` 侧边毛玻璃图标窄轨（琥珀金 `#F59E0B` 激活/保活指示，珊瑚红 `#EF4444` 未读角标）+ 单工具独立记忆宽度视口。
- **四重真保活（0ms 瞬切）**：
  1. `ProcessInfo.processInfo.beginActivity(options: [.userInitiatedAllowingIdleSystemSleep], reason: "Glint Keep-Alive WebViews")` 防 App Nap。
  2. 同宿主容器挂载全部常驻 `WKWebView`，仅切换 `isHidden`，严禁 `removeFromSuperview()` 丢 GPU 纹理。
  3. 收起仅调用 `panel.orderOut(nil)`。
  4. `webViewWebContentProcessDidTerminate(_:)` 自动静默 `reload()`。
- **存储池与路由**：基于 `WKWebsiteDataStore(forIdentifier: UUID)` 默认共享 `sharedStoreUUID`，支持单工具 `isolatedProfileUUID` 多账号隔离；抽屉内普通点击跨域外链拉起自身 **Mode A 瞬态窗**，`⌘+点击` 或命中白名单移交 **Zen Browser**。

## 3. 工程与构建架构（方案 A：SwiftPM + App Bundle 脚本）
- **源码结构**：
  - `Package.swift`（macOS `.v14`，Swift 6 executable target `Glint` + test target `GlintTests`）
  - `Sources/Glint/`（App 生命周期、URL 路由与清洗、Mode A Panel、WebKit 容器、配置与主力浏览器桥接）
  - `Resources/Info.plist`（配置 `LSUIElement = true` 隐藏 Dock 图标防抢空间、`CFBundleURLTypes` 注册 `http`/`https` Viewer 与 `glint` scheme）
  - `scripts/build_app.sh`（执行 `swift build`、组装 `build/Glint.app/Contents/{MacOS,Resources,Info.plist}`、`codesign --force --deep -s -` 签名，支持 `--install` 同步至 `/Applications/Glint.app` 并刷新 `lsregister`）
- **配置文件注意**：`~/.config/glint/config.json` 中的 `tools[].url` 必须为纯 URL 字符串（如 `"https://mail.google.com"`），注意规避 `idea.md` 中 Markdown 自动转义的方括号格式。
