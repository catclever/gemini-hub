---
title: AppKit 无界面应用冷启动弱引用 Delegate 释放与协议唤起静默失效反模式
description: 禁止将栈局部 NSApplicationDelegate 赋给 weak app.delegate、禁止跳过本地 build/Glint.app
  的 lsregister 注册，以及禁止在 CLI 冷启动场景仅依赖协作式 NSApp.activate()。
date: '2026-11-17'
---

## 故障现象
通过终端执行 `open -a build/Glint.app "https://example.com/..."` 冷启动无 Dock（`LSUIElement = true`）AppKit 应用时，桌面无任何悬浮窗弹出，但后台残留无响应的 `Glint` 进程。

## 根因剖析（反模式警示）
1. **反模式一：将局部 `NSApplicationDelegate` 实例直接赋给 `NSApplication.shared.delegate`**
   - AppKit 中 `NSApplication.delegate` 是 **`weak` 弱引用**（与 iOS `UIApplication` 不同）。在 `@main static func main()` 中写 `let delegate = GlintAppDelegate(); app.delegate = delegate; app.run()`，Swift 6 词法生命周期优化会在 `app.run()` 阻塞前立即释放 `delegate`，导致进程沦为无 delegate 僵尸，丢弃所有 URL 事件。
2. **反模式二：未对本地构建目录 `build/Glint.app` 执行 `lsregister` 即使用 `open -a` 传 URL**
   - LaunchServices 未索引该 `.app` 的 `CFBundleURLTypes` 前，无法识别其支持 `http/https/glint` 协议；且旧后台 `LSUIElement` 僵尸进程若未 `pkill` 清理，会持续劫持后续 `open -a` 调用。
3. **反模式三：在 macOS 14+ CLI 冷启动场景仅调用无参 `NSApp.activate()`**
   - macOS 14+ 无参 `NSApp.activate()` 为协作式激活（Cooperative Activation），终端 `open` 命令不传递前台激活令牌时会静默失效。

## 标准规避准则
- `GlintAppDelegate` 必须由 `@MainActor private static let sharedDelegate` 静态强持有并配合 `withExtendedLifetime(sharedDelegate) { app.run() }`；
- 在 `applicationWillFinishLaunching` 显式注册 `kInternetEventClass` / `kAEGetURL` AppleEvent；
- 悬浮窗展示时先 `panel.orderFrontRegardless()` 挂载至当前活跃全屏/桌面空间，再调用 `makeKeyAndOrderFront(nil)` 与 `NSApp.activate(ignoringOtherApps: true)`；
- `scripts/build_app.sh` 每次重新打包前必须终止旧 `Glint` 实例，并在 `codesign` 后无条件执行 `lsregister -f build/Glint.app`。
