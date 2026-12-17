---
id: menubar_lyric_right_click_activate_app_053
title: 菜单栏歌词右键点击打开播放器
status: completed
priority: low
tags:
- menubar-lyrics
- ux
session: conversation://38fe1cf2-7445-47f6-a140-f2e532cda7ae
---

# 菜单栏歌词右键点击打开播放器

## 任务目标与背景
为菜单栏歌词 NSStatusItem 增加右键点击（含 Control+左键）唤醒/打开当前播放器的功能，保留原有左键单击弹出播控弹窗与双击打开播放器行为。

涉及文件：
- Sources/TaiChi/Island/MenuBarLyricManager.swift：`createStatusItem()` 配置 `button.sendAction(on: [.leftMouseUp, .rightMouseUp])`（零子视图）；`handleStatusItemClick()` 识别右键或 Control+左键后关闭弹窗并调用 `MediaObserver.shared.activateMediaApp()`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：`bash build_app.sh` 增量编译打包退出码 `0`（`Build complete! 4.41s`，0 errors，已使用 `TaiChi Self-Signed` 完成自签名）。
- **交付与环境流向**：本地应用产物 `/Users/kael/Projects/taichi_launcher/TaiChi.app`（遵循铁律未自动强杀/重启进程）。
