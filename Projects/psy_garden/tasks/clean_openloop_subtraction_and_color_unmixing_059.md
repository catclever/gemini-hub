---
id: clean_openloop_subtraction_and_color_unmixing_059
title: 移除闭环跳步 hack 并升级白底物理色彩解混抠图
status: completed
priority: high
tags:
- video36
- openloop
- matting
- refactor
session: 5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 移除闭环跳步 hack 并升级白底物理色彩解混抠图

## 任务目标与背景
做减法移除闭环 avoid_mask 硬跳步 hack，恢复连续过渡帧采样；并将 pockets 白底抠图升级为基于到纯白欧氏距离（d_white）与物理白底色彩反混合（Color Unmixing）的连续半透边缘解算，零 API 成本重切 plant_0134 验证效果。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（Dual-Track · 2026-11-27 17:17）

### Track 1 · 质量与功能验收
- **代码减法与架构升级**（`tools/build_video_turntable_atlas.py`）：
  - 完全移除 `_sample_segment_indices()`、`_snap_indices_away_from_blur()` 与 `_cap_interior_index_gaps()` 中的闭环专属 `avoid_mask` 硬跳步（`w_use * 0.05` / `max_radius=5`），恢复通用连续采样。
  - 将 `key_white_background_rgba(..., key_mode="pockets")` 升级为基于 `#FFFFFF` 物理欧氏距离 `d_white = ||255 - RGB||_2` 的测地外缘透明区（`d_white < 38.0` 初值、8px 壳层 `d_white <= 54.0` 与低饱和度 `d_white <= 72.0 & chroma <= 22.0` 清理、`matte_band` 连续扩展至 `d_white <= 135.0`）及受非负约束的物理白底色彩反混合 `F = (C - (1 - a) * 255) / a`。
- **单元测试**：
  - `uv run --offline --with pillow --with numpy --with scipy --with 'imageio[ffmpeg]' python -m unittest Tests/test_video36_batch_prep_and_flow_049.py -v` -> **`Ran 11 tests in 21.376s · OK`**（含 `test_closure_sampling_preserves_continuous_frames_and_unmixes_tinted_halo`）。
- **`plant_0134` 银杏实产对比与指标**：
  - 跨种前景保护测算（`ref_000.png` 实心面积比）：`plant_0003` `1.0142`、`plant_0005` `1.0077`、`plant_0054` `0.9999`、`plant_0177` `0.9998`、`plant_0134` `1.0033`。
  - 闭环连续帧恢复：`closure_sampled_c = [0, 10, 17, 24, 29, 35, 39, 46, 50, 56, 62]`（恢复 `C#39` 作为 `F31` 平滑桥接 `F30` 与 `F32`）。
  - 全周 36 帧：`width_range = [148..151] px (spread = 3 px)`、`max_white_blob = 0 px (sum = 0)`、`max_pale_a30 = 4 (at F31)`（其余 35 帧为 `0 px`）、`IoU min = 0.863 (median = 0.916)`、`baseIoU min = 0.803`、`L1 max = 15.80`。
  - 已目视检查 `plant_0134_v31_5seg_unmix_contact_sheet.jpg`、`plant_0134_v31_5seg_unmix_magenta.jpg` 与 `scratch_unmix_f28_to_f03_strip.jpg` 确认零白边、过渡连贯。

### Track 2 · 交付与构建轨迹
- 修改文件：`tools/build_video_turntable_atlas.py`、`Tests/test_video36_batch_prep_and_flow_049.py`。
- 重切草稿资产（`published: false`，零 API 费用）：`src/assets/turntable_lab/plant_0134_video36/atlas_36.webp`（566,666 bytes）、`metadata.json`、`video_36_contact_sheet.jpg`。
- 视觉比对图：`/Users/kael/.gemini/antigravity/brain/5d790e93-04e6-43ef-b03b-bd7f64dac343/plant_0134_v31_5seg_unmix_contact_sheet.jpg`、`plant_0134_v31_5seg_unmix_magenta.jpg`、`scratch_unmix_f28_to_f03_strip.jpg`。
