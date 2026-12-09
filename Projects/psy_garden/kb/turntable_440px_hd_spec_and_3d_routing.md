---
title: 植物 360° 转盘统一 440px 高清规格与双轨路由规范
description: 定义植物 360° 转盘统一 440px（2640×2640、crown_h=376、root_anchor=[220,424]）高清规格，确立
  Openloop Video 36F 为细叶手绘植物主路线、Hunyuan3D-2.1 仅限紧凑球体备选，并记录 3D 实验脚本归档位置。
date: '2026-12-01'
---

# 植物 360° 转盘统一 440px 高清规格与双轨路由规范

- **生效日期**: 2026-12-01
- **适用范围**: `tools/build_video_turntable_atlas.py`, `tools/plant_video36_pipeline.py`, `src/assets/turntable_lab/`

## 1. 统一 440px Retina 高清图集规范
所有 `36F` 转盘雪碧图集（无论视频切片或可选 3D 渲染）统一升级为 `440px` 单格规格，与 `plant_0050_video36` 及 Botanist Studio Retina 画布保持一致：
- **网格布局**: `6 × 6`（共 `36` 帧，顺时针 `10°/帧`）
- **单格尺寸**: `cell_w = cell_h = 440`（总图集 `2640 × 2640` RGBA WebP）
- **标准树冠高度**: `target_crown_h = 376.0`（相对旧 `220px` 规格 `188.0` 等比 `2×` 放大）
- **等比边距与默认根锚点**:
  - `scale_unit = cell_size / 220.0`（`440px` 下为 `2.0`）
  - `edge_pad = 8`、`bottom_margin = 16`
  - 默认锚点 `root_anchor_px = [220, 424]`、`root_uv_y = 0.9636`（垂叶物种按 `below_ratio` 自适应上移，上限锁定 `[0.76, 1 - bottom_margin/cell_size]`）
- **CLI 可覆写参数**: `tools/plant_video36_pipeline.py` 与 `tools/build_video_turntable_atlas.py` 均默认 `--cell-size 440`，如需回退旧规格可显式传 `--cell-size 220`（`--crown-h` 未指定时自动按 `188.0 * (cell_size / 220.0)` 缩放）。

## 2. 生产路线路由结论
- **主生产管线（全品类特别是细叶乔木/草本/手绘线稿植物）**: `Openloop Video 36F`（`440px` 高清图集），完整保留手绘描边、自然枝叶通透感与无叠影闭环。
- **可选备选管线（仅限实心紧凑球根/仙人掌/多肉）**: **`Hunyuan3D-2.1`**（无 DINOv3 门禁，可通过 Blender PyPI 源安装 `bpy==4.0.0`，并在 Colab L4 24GB 上通过「先批量 Shape `7.6GB` → 释放显存 → 6 视角 512px Paint `13.7GB`」稳定跑通）。
- **实验脚本归档**: 3D GLB 实验渲染与 Colab 盲测脚本已归档至 `tools/legacy_scripts/3d_glb_experiments/`。
