---
id: tv_standby_font_hierarchy_012
title: 微调电视待机界面时间与日期视觉比例
status: completed
priority: low
tags:
- sway
- ui
session: conversation://31ac6a8d-2738-4346-b7d1-b43dbdc63fbe
---

# 微调电视待机界面时间与日期视觉比例

## 变更概述
调整 Sway 电视待机界面 /root/.config/sway/tv_standby.sh 字体视觉层级：时间由 7 行改为更紧凑利落的 5 行数字，日期升级为 3 行精致块状数字并配中文星期，绿色状态行与底部 2 个暗色按键提示保持较小层级；同时将 swaybridge_cast.sh 的窗口存在检测从 pgrep -f 改为查询 Sway tree app_id 避免误匹配。

## 验证结论
- 实测预览：5 行时钟 + 3 行日期 (`2026-12-29` + `星期二`) + 绿色状态 + 底部双按键提示渲染居中整齐、零闪烁。
- 实机状态：`swaymsg -t get_tree` 确认 `workspace tv` 下 `app_id: "tv-standby"` 已 `focused: true, visible: true`。
- 防误判修复：`swaybridge_cast.sh` 已改为 `swaymsg -t get_tree | grep -q '"app_id": "tv-standby"'`。

## 验证结论
- [x] 核心逻辑已实现并通过验证
