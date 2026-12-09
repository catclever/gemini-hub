---
title: WebKit 本地代理穿透与可见期动态全局 Esc 热键规范
description: Glint 基于 WKWebsiteDataStore.proxyConfigurations 的本地代理探测与 TUN Fake-IP
  规避规范、SafeBrowsing XPC 规避与基于 Carbon RegisterEventHotKey 的可见期动态全局 Esc 键盘秒退机制。
date: '2026-11-25'
---

## 1. WebKit 独立网络进程本地代理穿透 (`ProxySettings`)
- **背景**：macOS `WKWebView` 的网络请求运行在独立的 `com.apple.WebKit.Networking` XPC 进程中，默认仅读取 macOS 系统级代理（`scutil --proxy`），完全忽略终端 `.zshrc` 导出的 `http_proxy` / `https_proxy` 环境变量，且经由 Velja / Finder / `launchd` 启动时无终端环境变量。
- **实现机制**（`Sources/GlintCore/ProxySettings.swift`）：
  1. 优先读取 `~/.config/glint/config.json` 顶层的 `"proxyUrl"`（设为 `"direct"` / `"none"` / `"off"` / `"false"` 时强制直连）；
  2. 其次读取进程代理环境变量，并过滤 IDE 内部代理注入（精确匹配 `RPC_PROXY_DEST_OVERRIDE` 指向的 `host:port`、历史 `65050`，以及带 `RPC_PROXY_HEADER_AS_EXTENSION` 标记的高位动态回环端口）；
  3. 若 macOS 系统代理（`CFNetworkCopySystemProxySettings`）已启用 **或** 检测到活跃的代理 TUN 虚拟网卡（`isMacOSProxyTUNActive()` 通过 POSIX `getifaddrs` 检查 `utun`/`tun` 接口的 `IFF_UP | IFF_RUNNING` 状态，匹配 Fake-IP/TUN 网段 `198.18.0.0/15`、`28.0.0.0/8`、`172.19.0.0/16` 及 IPv6 `fdfe:dcba:9876::/48`，同时严格排除 Tailscale CGNAT `100.64.0.0/10`、常规内网与 `fe80::`），则直接返回 `.direct`，严禁在 TUN 增强模式下反向挂载 TCP-only `httpCONNECTProxy` 架空 Fake-IP 与 UDP/QUIC 通路；
  4. 仅当系统代理与代理 TUN 均未启用时，对 `127.0.0.1` 常见本地代理端口 `[7898, 7890, 7897, 6152, 10808]` 执行 25ms 非阻塞 TCP 连通探测，并通过 macOS 14+ `Network.ProxyConfiguration(httpCONNECTProxy:tlsOptions:)` / `ProxyConfiguration(socksv5Proxy:)` 挂载至 `WKWebsiteDataStore.proxyConfigurations`；
  5. Mode B（`ToolWindowController`）按 `UUID` 缓存持久化 `WKWebsiteDataStore` 并节流刷新代理配置，解析为 `.direct` 时显式清空 `dataStore.proxyConfigurations = []`，且禁用 `WKPreferences.isFraudulentWebsiteWarningEnabled`（`= false`）消除不走 WebKit 代理的 `SafeBrowsing.Service` XPC 子帧阻塞。

## 2. 窗口可见期动态全局 `Esc` 键盘监听 (`EscapeHotKeyMonitor`)
- **背景**：Mode A 悬浮窗采用 `.canJoinAllSpaces` + `.floating` 置顶显示且无鼠标关闭按钮；当用户焦点切至背后其他应用时，普通窗口内 `NSEvent.addLocalMonitorForEvents` 无法收到 `Esc`。
- **实现机制**（`Sources/Glint/EscapeHotKeyMonitor.swift`）：
  - 使用无需辅助功能（TCC）授权的 `Carbon.HIToolbox.RegisterEventHotKey(UInt32(kVK_Escape), 0, ...)`；
  - **严格生命周期边界**：仅在 `PeekWindowController.present(url:)` 面板上屏时调用 `register()`，在 `dismiss()`、`windowWillClose`、`applicationWillTerminate` 中立即调用 `unregister()` 释放，确保面板隐藏期间绝不拦截 Vim / 终端 / IDE 的 `Esc` 键；
  - **智能焦点保持**：按 `Esc` 收起面板时，仅当 Glint 自身处于前台激活态才回切 `previousApp`；若用户已在操作背后的其他应用，仅静默 `orderOut` 面板而不抢夺当前应用焦点。
