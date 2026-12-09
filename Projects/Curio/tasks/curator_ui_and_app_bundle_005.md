---
id: curator_ui_and_app_bundle_005
title: 'Task 4: 实现 Curio 原生主界面、轻量画廊与 Curio.app 打包'
status: in_review
priority: high
tags:
- phase1
- ui
- swiftui
- packaging
session: null
---

# Task 4: 实现 Curio 原生主界面、轻量画廊与 Curio.app 打包

## 变更概述
- 实现莫兰迪暖灰与烟熏雾底主题系统 `CurioTheme`（`#C87D65`、`#7E9A8B`、`#B85C5C`、`#1C191D` @ 82% + `.hudWindow`）与 `CurioImageCache`。
- 实现 `@MainActor CurioAppState` 串联本地 `GRDB` 数据库、`CaptureServiceActor`、`SyncQueueActor`（`AsyncStream` 实时状态订阅）、`LRUOriginalsCache` 与 `BrowserSessionManager`（默认加载 `https://www.1688.com`），并接通 `⌘S` 盲收 + 2 秒 `Tab`/`⌘⇧S` 心动备忘 Toast 与 `specsHint` 落库。
- 实现原生界面与快捷键：`CurioRootScene`（`AppDelegate` `.regular` 前台激活 + `⌘S`/`⌘⇧S`/`⌘1`/`⌘2`/`⌘3`/`⌘L`/`⌘T`/`⌘W`/`⌘R`）、`CurioMainView`（含 `Sage Mist` 解毒省钱药丸）、`BrowserWorkspaceView`、`GalleryView`、`ItemDetailSheet`、`ShopStreetView`、`SettingsSheet`，并完成 `CurioApp.swift` 主入口合并。
- 编写并执行 `scripts/build_app.sh` 组装非 App Sandbox 的 Release 版 `dist/Curio.app`。

## 验证结论
- **质量与功能验证**（复用 `dev` 沙盒单测与构建，未重复重跑）：
  - `DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer" swift build`：`Build complete! (3.24秒)`，退出码 `0`，零错误零警告。
  - `DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer" swift test`：`Test run with 30 tests in 3 suites passed after 0.221 seconds.`（30/30 通过）。
  - `bash scripts/build_app.sh`：Release 构建 `Build complete! (44.56秒)`，`codesign --verify --verbose=2 dist/Curio.app` 通过（`valid on disk`、`satisfies its Designated Requirement`），`codesign -d --entitlements -` 确认无 App Sandbox 限制，`plutil -p Info.plist` 校验 `CFBundleIdentifier == "dev.local.curio"`。
  - `open /Users/kael/Projects/Curio/dist/Curio.app` 退出码 `0`，进程实机拉起成功。
- **交付与环境流向**：
  - 本地仓库 `/Users/kael/Projects/Curio`（`main` 分支）：Commit `7772a591368585b159847d61876bd2d4a6daab61`（`feat: implement Curio Phase 1 browser, WebDAV sync, and gallery app`，35 files changed, 16352 insertions(+)）。
  - 应用产物：`/Users/kael/Projects/Curio/dist/Curio.app`（Arm64 Mach-O `11,561,696` 字节）。
  - 构建与打包配方已沉淀至 `kb/playbook.md`。
