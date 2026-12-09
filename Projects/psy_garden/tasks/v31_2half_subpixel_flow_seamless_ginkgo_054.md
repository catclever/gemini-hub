---
id: v31_2half_subpixel_flow_seamless_ginkgo_054
title: 修复亚像素光流死区并实测银杏 V3.1 2half 零跳变转盘图集
status: completed
priority: high
tags:
- video36
- 2half
- optical-flow
- v3.1
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 修复亚像素光流死区并实测银杏 V3.1 2half 零跳变转盘图集

## 任务目标与背景
针对银杏 (plant_0134) 4quarter 段中跳变问题：1) 修复 _estimate_horizontal_flow_step 在零移位邻域跳过抛物线亚像素插值导致的慢起死区跳帧，并将 _snap_indices_away_from_blur 限幅为 ±1 帧；2) 为 _run_2half_video_stage 接入光流防反转/防硬切/防叠化单段重抽门禁；3) 基于 V3.1 球冠 0° 与 IoU=0.9942 镜像 180° 底图跑通 plant_0134 2half + 光流匀速抽帧，逐帧核验 36 个相邻过渡零跳变。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证 (Quality & Functional Verification)**:
   - 语法与单元测试：`python3 -m py_compile tools/build_video_turntable_atlas.py tools/plant_video36_pipeline.py` (Exit 0)；`uv run --with pillow --with numpy --with scipy --with 'imageio[ffmpeg]' python -m unittest Tests/test_video36_batch_prep_and_flow_049.py -v` -> `Ran 6 tests in 4.522s · OK`。
   - 银杏 (`plant_0134`) 高斯归一化卷积重打光 `2half` 端到端实测：
     - **光源一致正背双图 (`prep`)**：`_make_relit_mirrored_guide()` 消除水平镜像导致的主光源左右翻转，`mirror_silhouette_iou = 0.9907`。
     - **两段 3s 半圈视频 (`video`)**：Half A (`cut_spike_ratio = 2.0`, `min_width_ratio = 0.953`, `blur_frames = 1`, `net_dx = -148.56px`, `reversal_windows = 0`)；Half B (`cut_spike_ratio = 1.30`, `min_width_ratio = 0.912`, `net_dx = -131.54px`, `reversal_windows = 0`)。
     - **36 个相邻帧过渡逐对审计 (`atlas --draft`)**：36 个帧对 `dx` 100% 严格负向（`-0.81 ~ -5.10 px`，彻底消除旧版 `-10.63 / -10.45 / +3.95 px` 跳变）；`selected_motion_profile.speed_cv = 0.216`（旧版 `0.369`）；`180°` 接缝 `F17->F18` `IoU = 0.954`（`stitch_seam_diff = 10.795`），闭环接缝 `F35->F00` `IoU = 0.938`；全图集最小轮廓 `IoU` 从 `0.818` 提升至 `0.865`（34/36 对 `IoU >= 0.938`），最低清晰度 `21.48`，品红底零白边零穿孔。
2. **交付与环境流向 (Delivery & Environment Trace)**:
   - 草稿图集更新至 `src/assets/turntable_lab/plant_0134_video36/atlas_36.webp`（`published: false`），经 Mutagen 自动同步至 PVE `172.16.51.19:18087` 供人工转盘复验。
