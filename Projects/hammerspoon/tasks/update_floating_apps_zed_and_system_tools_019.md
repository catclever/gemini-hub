---
id: update_floating_apps_zed_and_system_tools_019
title: Remove Zed and add System Settings & Activity Monitor to floatingApps
status: completed
priority: medium
tags:
- taichi
- floating_apps
- space
session: 2fd72e41-27f6-467d-b9b1-584d2f654c9c
---

# Remove Zed and add System Settings & Activity Monitor to floatingApps

## 变更概述
从 TaiChi 的 floatingApps（悬浮应用列表）中移出 Zed（/Applications/Zed.app），并注入 macOS 系统设置（/System/Applications/System Settings.app）与活动监视器（/System/Applications/Utilities/Activity Monitor.app）。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证**：执行 `defaults export com.kael.taichi` 解析 `floatingApps` JSON 数据，确认 `dev.zed.Zed` 已移除，且新增 `com.apple.systempreferences` (`System Settings`) 与 `com.apple.ActivityMonitor` (`Activity Monitor`)，当前列表共 4 项（Ghostty, Ferdium, System Settings, Activity Monitor）。
- **交付追溯**：通过 TaiChi 本地 HTTP 配置接口 (`POST http://127.0.0.1:9216/api/config/list/floatingApps`) 完成热更新并持久化写入 macOS UserDefaults (`com.kael.taichi`)，无源码文件改动。
