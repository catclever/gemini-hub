---
title: 'Zoetrope 实验方案 #033：日式 3D 精模头 + 条带发嫁接架构'
description: Experimental Route B Japanese anime 3D head and ribbon hair graft onto
  hm08 body with 1-click live head-mode toggle and WebGL2 neck/dummy-texture contracts.
date: '2026-12-17'
---

# Zoetrope 实验架构 #033：Anime 3D 精模头与 3D 条带发型嫁接

## 1. 架构目标与路线选择（Route B）
在完整保留现有 `hm08` 身体比例、18 层分层服装（`.glb` + 形变）与 52 骨骼动作的前提下，为 Live Zoetrope 舞台新增独立的 `✨ 3D 精模头 (实验)` 分支，并与现有 `2D 精绘头`（#032）及 `3D 原生回退` 实现零刷新一键切换对比。

## 2. 关键资产与管线设计
- **参数化日式二次元 3D 头部 (`garments/build_anime_head_3d.py` -> `anime_head_3d.glb`)**：
  - 按预设精确对齐 `body_base` 颈圈（`z_neck_weld` 处零间隙贴合，下颌喉桥向颈柱内收形成利落 V 字下巴与下颌轮廓）。
  - 9 个 Morph Targets：`expr_blink`, `expr_smile`（保持睁眼弧度）, `expr_surprised`, `expr_shy`, `expr_regal`, `gaze_left`, `gaze_right`, `gaze_up`, `gaze_down`。
  - 使用各预设现成的 `head_2d_spec.json` 肤色 + `assets/expressions/<char>/iris.png` 生成 `anime_head_sheet.png` 与 `anime_head_surf.png`（`R=16` 全皮肤材质 ID，避免赛璐璐阶梯误伤眼白/虹膜亮度）。
- **低成本 3D 条带发型 (`anime_hair_3d.glb`)**：
  - 直接复用现有 `assets/sheets_hd/<char>/hair_sheet_hd.png`，零额外 2D 美术成本。
  - 小安（`xiaoan`）采用沿球形颅顶弧面（`theta_start=0.36` 顺滑过渡至 `pi/2`）起枝的 22 束外翘短发条带 + 狐耳；卡琳娜（`kaelina`）采用收敛颅顶束带 + 高马尾瀑布条带。
- **WebGL2 G-Buffer 避坑要点**：
  1. `player.js` 内的 `createDummyWhiteTexture` 实际填充 `[128, 0, 0, 255]` 红色（供 Reverse-Z 占位），绝不可绑定到 `anime_head_3d` 的涂鸦/战损采样器，必须使用 `createDummyTransparentTexture`（`[0, 0, 0, 0]`）。
  2. `web/shaders.js` 中的 `inNeckCap` 字符串受回归测试 `test_turntable_and_multi_action_web.py` 精确匹配约束，需在原行之后追加 `if (u_head2dNeckMode >= 1.5) { inNeckCap = false; }`（由 `player.js` 在 3D 头部模式下传入 `2.0`），以消除 `hm08` 原生头部残余或横切颈台。
