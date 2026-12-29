---
id: tv_standby_gtk4_vector_ui_013
title: 升级电视待机界面为原生 GTK4 平滑矢量字体
status: completed
priority: low
tags:
- sway
- gtk4
- ui
session: conversation://31ac6a8d-2738-4346-b7d1-b43dbdc63fbe
---

# 升级电视待机界面为原生 GTK4 平滑矢量字体

## 变更概述
将电视待机界面由终端方块字升级为原生 Wayland GTK4 + CSS 平滑矢量界面（/root/.config/sway/tv_standby.py，安装轻量 gir1.2-gtk-4.0）：时间 136px 轻盈无衬线大字，日期与英文星期（2026-12-29  Tuesday）36px 同行同字号，绿色状态 20px，底部两项暗灰按键提示 13px，双缓冲零闪烁；同步更新 swaybridge_cast.sh 窗口去重检测为 "name": "PVE-TV Standby"。

## 验证结论
- 依赖安装：`gir1.2-gtk-4.0` 安装成功，无额外浏览器依赖。
- 实机验证：`swaymsg -t get_tree` 确认 `workspace tv` 下 `"name": "PVE-TV Standby"` 已 `focused: true, visible: true`，进程 `python3 /root/.config/sway/tv_standby.py` 运行正常。
- 防重复启动：`swaybridge_cast.sh` 已匹配 `"name": "PVE-TV Standby"`。

## 验证结论
- [x] 核心逻辑已实现并通过验证
