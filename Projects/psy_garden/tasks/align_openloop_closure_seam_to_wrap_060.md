---
id: align_openloop_closure_seam_to_wrap_060
title: 将闭环段反向前置帧移至 F00 之前对齐循环接缝
status: completed
priority: high
tags:
- video36
- openloop
- atlas
session: 5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 将闭环段反向前置帧移至 F00 之前对齐循环接缝

## 任务目标与背景
在 build_video_atlas (harmonize_openloop=True) 中，基于闭环段最小轮廓 IoU 自动定位双向生成接缝（如 F31->F32），将接缝后由 0° 倒推生成的预备帧（F32..F35）循环前置到 F00 之前，使全图集接缝严格对齐 35->0 循环边界。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（Dual-Track · 2026-11-27 22:02）

### Track 1 · 质量与功能验收
- **无魔法数循环接缝对齐**（`tools/build_video_turntable_atlas.py`）：
  - 在先对原始 `0°` 参考帧（`processed_rgba[0]`）完成 Lab 色锁、宽锁与单格像素渲染后，在闭环段跨度 `range(max(1, frame_count - k_close), frame_count)` 上求相邻单格掩膜重合度最小值 `seam_step = min(cand_steps, key=_step_iou)`；当其小于原末尾 `35->00` 步时，自动将 `seam_step+1 .. 35`（由 `0°` 反向合成的前置帧）循环平移至原 `F00` 之前，使全图集唯一的闭环接缝对齐到 `F35 -> F00` 循环边界，并在 `metadata.json` 记录 `phase_shift_frames` 与 `front_0deg_frame`。
- **`plant_0134` 银杏实测结果**：
  - 自动解出 `phase_shift_frames = 4`、`front_0deg_frame = 4`，`sampled_indices = [263, 267, 273, 279, 0, 20, ..., 256]`（原最后 4 帧 `263..279` 已前置至原 `0` 帧之前）。
  - 内部全段 `00->01 .. 34->35` 轮廓重合度 `IoU min = 0.865, median = 0.916`，闭环接缝精确落在 `35->00`（`IoU = 0.863`，`loop_seam_diff = 12.035`）。
  - 已目视核验 `plant_0134_v31_phase_aligned_contact_sheet.jpg`，`F00` 至 `F35` 整张滑块全段连续无中途归零跳变。
- **单元测试**：
  - `uv run --offline --with pillow --with numpy --with scipy --with 'imageio[ffmpeg]' python -m unittest Tests/test_video36_batch_prep_and_flow_049.py -v` -> **`Ran 11 tests in 20.694s · OK`**。

### Track 2 · 交付与构建轨迹
- 代码修改：`tools/build_video_turntable_atlas.py`、`Tests/test_video36_batch_prep_and_flow_049.py`。
- 生成草稿产物（`published: false`）：`src/assets/turntable_lab/plant_0134_video36/atlas_36.webp`（566,488 bytes）、`metadata.json`、`video_36_contact_sheet.jpg`，对照图 `/Users/kael/.gemini/antigravity/brain/5d790e93-04e6-43ef-b03b-bd7f64dac343/plant_0134_v31_phase_aligned_contact_sheet.jpg`。
