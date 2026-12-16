---
id: remove_zed_from_floating_apps_022
title: 从 TaiChi 悬浮应用列表中移除 Zed
status: completed
priority: low
tags:
- floating-apps
- taichi
- config
session: conversation://2fd72e41-27f6-467d-b9b1-584d2f654c9c
---

# 从 TaiChi 悬浮应用列表中移除 Zed

## 变更概述
Remove Zed (`/Applications/Zed.app`, `dev.zed.Zed`) from TaiChi `floatingApps` via `POST http://127.0.0.1:9216/api/config/list/floatingApps` (`action: "delete"`). Verified persisted list in `com.kael.taichi` now contains Ghostty, Ferdium, System Settings, Activity Monitor, and Zen.

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- API 执行：`POST http://127.0.0.1:9216/api/config/list/floatingApps` (`{"action": "delete", "payload": "/Applications/Zed.app"}`) → Exit 0，`{"status":"ok","message":"List floatingApps updated with action delete"}`。
- 持久化校验：`defaults export com.kael.taichi -` 解析 `floatingApps` → Exit 0，确认已移除 `Zed` (`dev.zed.Zed`)，当前剩余 5 项：`Ghostty`、`Ferdium`、`System Settings`、`Activity Monitor`、`Zen`。
