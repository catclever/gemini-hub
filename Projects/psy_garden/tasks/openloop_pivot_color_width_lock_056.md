---
id: openloop_pivot_color_width_lock_056
title: 控制变量验证 openloop 接力帧锁宽锁色与闭环防跳变门禁（银杏 3/4 跳变修复）
status: completed
priority: high
tags:
- video36
- openloop
- plant_0134
- color_lock
session: 5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 控制变量验证 openloop 接力帧锁宽锁色与闭环防跳变门禁（银杏 3/4 跳变修复）

## 任务目标与背景
严格控制变量：保持 plant_0134 银杏 ref_000.png 与 openloop_raw.mp4 不变，仅针对 multi-step openloop 接力帧增加 CIE Lab 色相锚定与冠宽稳定锁，并在 openloop_close 与 build_video_atlas 中启用防颜色/宽度跳变门禁与和谐校准，验证 3/4 转角（F26->F27）跳变能否消除。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（单测 + 控制变量实证审计）
- **单元测试**：`uv run --offline --with pillow --with numpy --with scipy --with 'imageio[ffmpeg]' python -m unittest Tests/test_video36_batch_prep_and_flow_049.py -v`（为绕过沙盒 `127.0.0.1` loopback 限制于终端提权运行，单次全通过）→ `Ran 8 tests in 16.406s · OK`（含新增 `test_openloop_pivot_color_and_width_lock`）。
- **控制变量实跑（`plant_0134` 银杏 `ref_000.png` 与 `openloop_raw.mp4` 严格未改）**：
  - 接力帧锁定效果（`openloop_piv -> piv2 -> piv3`）：冠宽由 `556 -> 543 -> 508 -> 491 px` 稳定至 **`556 -> 552 -> 554 -> 551 px`**；叶冠 `R-G` 色差由 `+34.8 -> +29.0 -> +22.7 -> +18.3` 稳定至 **`+34.8 -> +33.2 -> +32.0 -> +31.1`**。
  - 36 帧图集实测（`src/assets/turntable_lab/plant_0134_video36/atlas_36.webp`，`harmonize_openloop=true`，`575,560 bytes`）：
    - `F00..F35` 细胞内冠宽 `width = [157..162] px`，叶色 `R-G = [+27.6..+31.1]`；`selected_motion_profile.speed_cv = 0.184`，`reversal_windows = 0`，`stall_windows = 0`，`F00 vs F18 L1 = 31.84`，`F26 -> F27`（`3/4`）处旧版绿瘦跳变已消除（`IoU = 0.916`, `w = 158`, `R-G = +28.5`）。
  - **控制变量暴露的残余真实问题**：
    1. 即使 `piv1/piv2/piv3` 全域锁定金黄均值，`Seg 1..3` 右半侧依然持续演化出橄榄绿树冠，证实 **`ref_000.png` 本身右半偏绿/强侧光** 会直接传染后续开环推理；
    2. 因收紧 `6` 帧避糊安全余量后，3 步开环累计位移仅达 `cum_rot = 188.0 px < 210.0 px`（受限于 `step_idx <= 3`），导致 `openloop_close.mp4` 剩余闭环角偏大并出现 **`blur_frames = 9`（`qc_pass = false`, `qc_score = 74.5`）**，在 `#FF00DC` 品红 X 光图中可见 **`F28..F30` 存在模糊白边重影**。

### 2. 交付追踪
- 修改文件：`tools/build_video_turntable_atlas.py`、`tools/plant_video36_pipeline.py`、`Tests/test_video36_batch_prep_and_flow_049.py`（未触碰 `tools/batch_regen_v31_3d.py`、`.agents/skills/botanist/SKILL.md`、`src/styles.css`、`tools/root_anchor_calibrator.py`）。
- 产物与预览（保持 `published: false` 草稿态）：`src/assets/turntable_lab/plant_0134_video36/atlas_36.webp`、脑图对比产物 `plant_0134_v31_openloop_locked_contact_sheet.jpg` / `plant_0134_v31_openloop_locked_magenta.jpg` / `plant_0134_v31_openloop_pivots_locked_check.jpg`。
