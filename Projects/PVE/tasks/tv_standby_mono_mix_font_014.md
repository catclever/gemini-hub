---
id: tv_standby_mono_mix_font_014
title: 待机界面除时间外改回等宽字体并同步知识库
status: completed
priority: low
tags:
- sway
- gtk4
- ui
session: conversation://31ac6a8d-2738-4346-b7d1-b43dbdc63fbe
---

# 待机界面除时间外改回等宽字体并同步知识库

## 变更概述
将 /root/.config/sway/tv_standby.py 中除超大时间（136px 无衬线矢量字）以外的日期+英文星期（36px）、绿色状态（20px）与底部双按键提示（13px）全部切换为等宽字体（DejaVu Sans Mono / Liberation Mono / Noto Sans Mono CJK SC），并实时重启电视待机窗口且同步更新 kb/tv_cast_sway.md。

## 验证结论
- 样式更新：`FONT_UPDATED_OK`。
- 实机状态：重启 `"PVE-TV Standby"` 窗口后 `swaymsg -t get_tree` 确认 `workspace tv` 下 `"PVE-TV Standby"` 处于 `focused: true, visible: true`。
- 知识库已同步更新至 `kb/tv_cast_sway.md`。

## 验证结论
- [x] 核心逻辑已实现并通过验证
