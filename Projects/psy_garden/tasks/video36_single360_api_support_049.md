---
id: video36_single360_api_support_049
title: 支持 single360 直出 360° 视频管线并实测曼陀罗对比
status: completed
priority: medium
tags:
- video36
- studio
- pipeline
session: 5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 支持 single360 直出 360° 视频管线并实测曼陀罗对比

## 变更概述
在 `tools/plant_video36_pipeline.py` 与 `tools/botanist_studio.py` 中补齐 `--mode single360` 的原生 Gemini API 视频直出支持，强化 `single_360` 反纸片 3D 体积提示词，并使用 `plant_0177`（曼陀罗 / Datura）实测生成 4 秒直出 360° 转盘与切片上线。

## 验证结论
- **质量与单测验证**：
  - `python3 -m py_compile tools/plant_video36_pipeline.py tools/botanist_studio.py` 通过；
  - `uv run --with pillow --with numpy --with scipy python -m unittest Tests/test_video36_batch_prep_and_flow_049.py`：`Ran 4 tests in 5.362s · OK`。
- **实际运行与视觉验收（`plant_0177` 曼陀罗 `single360`, 4s, 96 frames）**：
  - `cut_spike_ratio = 1.45`、`loop_seam_diff = 8.556`、`webp_bytes = 679750`、`published = true`、`rx_amp_px = 21.75`、`ry_med_err_px = 0.78`；
  - 肉眼核验 `raw_preview_36.jpg` 与 `atlas_36.webp`：单方向完整 360° 顺时针旋转、无半圈反转/回摆，白花在 `strict_pockets` 下完整保留；但在 `90°`/`270°` 正侧面时因 `ref_000.png` 原始平面构图限制仍偏薄（`min_width_ratio = 0.185`, `105px`）。
  - 产物已写入 `src/assets/turntable_lab/plant_0177_video36/atlas_36.webp` 与 `src/assets/turntable_lab/video36_index.json`（本地工坊及 PVE 预览就绪，未执行 Git commit/push）。

## 验证结论
- [x] 核心逻辑已实现并通过验证
