---
title: TaiChi Launcher 本地源码位置与双端集成架构
description: 记录 TaiChi Launcher 本地自研源码仓库（~/Projects/taichi_launcher）路径、与 Hammerspoon
  v3 的双端通信/部署机制及 floatingApps 控制边界。
date: '2026-11-27'
---

# TaiChi Launcher 本地源码位置与双端集成架构

## 1. 源码与元数据定位
- **TaiChi Launcher（`com.kael.taichi`）为当前用户的自研 Swift 6.3 原生项目**，并非闭源第三方软件。
- **本地源码仓库**：`/Users/kael/Projects/taichi_launcher`
  - 核心入口与大脑：`Sources/TaiChi/BrainManager.swift`、`Sources/TaiChi/ServerManager.swift`、`Sources/TaiChi/Models.swift`、`Sources/TaiChi/SettingsView.swift`
  - Hammerspoon 托管与部署：`Sources/TaiChi/HSManager.swift`、`Sources/TaiChi/HSDeployer.swift`
  - 托管 Lua 模板目录：`Sources/TaiChi/Resources/Hammerspoon/`
  - 构建脚本：`build_app.sh`（产物 `TaiChi.app`，构建/打包后严禁自动 kill 或重启进程）
- **集中式元数据目录**：`/Users/kael/.gemini/Projects/taichi_launcher`

## 2. Hammerspoon <-> TaiChi 双端同步机制
- `~/.hammerspoon` 是指向 `/Users/kael/Library/Services/hammerspoon` 的软链接，TaiChi 配置 `hsConfigPath` 指向 `/Users/kael/.hammerspoon/v3`。
- TaiChi 运行 HTTP 服务（默认端口 `9216`），Hammerspoon HTTP Bus 监听端口 `9999`，双方通过 `taichi_env.lua` 中的 `security_token` 鉴权通信。
- `HSManager.swift` 会在初始化时动态重写 `~/.hammerspoon/taichi_env.lua`（注入端口、令牌、`hotkeys`、`wallpaper_channels`）并通过 AppleScript 触发 `hs.reload()`。
- **脚本部署边界**：`HSDeployer.deployScripts(to:)` 会将 `Sources/TaiChi/Resources/Hammerspoon/` 下的 Lua 脚本复制覆盖到 `v3/`（包括 `taichi_client_init.lua`、`inspector.lua`、`paper_client.lua`、`floating_action.lua`、`wallpaper_action.lua`、`http_bus.lua`、`event_watcher.lua`），但仅在 TaiChi Settings 界面点击“确认并应用配置”/“保存并重载”时执行，不会在日常启动时覆盖本地手改脚本（因此修改公共链路脚本时需注意同步两边）。

## 3. 悬浮应用（`floatingApps`）控制边界
- `BrainManager.swift` 维护内存集合 `pinnedApps`（通过 `togglePin` 切换），并在收到 `spaceChanged` 事件（500ms 切屏锁防抖后）对未钉住的 `floatingApps` 向 Hammerspoon 下发 `hideAppIfOnScreen`。
- **窗口层级边界**：无论是 TaiChi Swift 侧还是 Hammerspoon `v3/actions/floating_action.lua`，均**不修改**外部悬浮应用窗口的 `NSWindow.level` / `CGWindowLevel`（源码中 `.floating` 与 `mainMenu + 3` 仅作用于 TaiChi 自身的灵动岛、状态栏歌词与 `ServiceHUDWindowManager` 面板）。
