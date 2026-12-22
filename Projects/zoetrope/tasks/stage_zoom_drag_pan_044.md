---
id: stage_zoom_drag_pan_044
title: 舞台放大支持拖动平移（Live 抓手/空格平移 + 2D 灯筒滚轮缩放与平移）
status: completed
priority: medium
tags:
- ux
- stage-pan
- zoom
- live-2.0
session: conversation://38cb688f-3a20-4694-90f0-fc79d0dd7280
---

# 舞台放大支持拖动平移（Live 抓手/空格平移 + 2D 灯筒滚轮缩放与平移）

## 任务目标与背景
为 Zoetrope 统一舞台补齐放大后的拖动平移（Zoom & Drag-Pan）交互支持：
1. Live 2.0 模式：在舞台工具栏新增「✋ 平移」抓手切换按钮（#stage-pan-toggle-btn，与画笔/战损/凹造型互斥，开启后左键直接拖拽平移），并常驻支持 Space+左键 / Shift+左键 / 右键 / 中键拖拽平移；放宽 LiveCamera 缩放至 0.6x–4.0x 及 panX/panY 行程覆盖全身细节；联动 Live 下 #quick-zoom-btn 到 liveCamera 面部特写缩放/复位。
2. 2D 离线灯筒模式：补齐滚轮缩放（1.0x–4.0x）与放大后拖拽平移（reelViewZoom / reelPanOffset 叠加至 currentViewCenter 并按 zoom 自动边界 clamp），普通动作灯筒放大时直接左键拖拽平移，360° 转盘支持抓手/Space/Shift/右键/中键平移；确保 2D 放大平移下舞台直画笔与战损点击拾取坐标零偏移。
3. 补充对应光标状态（grab / grabbing）、复位联动及自动化单测验证。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - 沙盒语法与功能校验：`node --check`（5 个 JS 草稿）+ `py_compile` + `verify_task_044.py`（21/21 断言通过）；
   - 合并后单测实测（唯一一次运行）：`.venv/bin/python -m unittest Tests/test_stage_consolidation.py Tests/test_live_zoetrope_028.py Tests/test_live_zoetrope_032.py Tests/test_anime_head_3d_web_033.py -v` -> **Ran 30 tests in 2.779s — OK (30/30 passed)**。
2. **交付与环境流向**：本地 `/Users/kael/Projects/zoetrope` 已合并更新 `web/live_gbuffer.js`、`web/index.html`、`web/styles.css`、`web/player.js`、`web/ui_bindings.js`、`web/damage_controller.js`、`web/head_expression_controller.js` 与 `Tests/test_stage_consolidation.py`（原文件备份于 `/tmp/zoetrope_bak_044/`）。
