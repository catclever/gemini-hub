---
id: v31_openloop_closure_seamless_turntable_055
title: 实现 openloop 开环一镜到底+原生帧短弧闭环管线并实测银杏零重置转盘
status: completed
priority: high
tags:
- video36
- openloop
- turntable
- v3.1
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 实现 openloop 开环一镜到底+原生帧短弧闭环管线并实测银杏零重置转盘

## 任务目标与背景
实现 --mode openloop「开环真三维一镜到底 + 原生帧短弧闭环」管线并实测银杏 (plant_0134)：1) Stage A 仅传 --first-frame ref_000.png (零 --last-frame) 生成 6s 连续旋转视频，消除假 180° 背图导致的半圈重置与段中硬切；2) Stage B 自动检测若 360° 自然贴合 ref_000 则单视频直切，否则抽取 ~270° 处原生视频帧 F_270 生成 3s F_270->ref_000 同源闭环，按光流总位移比例动态分配帧数 (如 27+9=36) 匀速拼接；3) 完成银杏实测、36 帧过渡与半圈非重复度核验及单元测试。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证 (Quality & Functional Verification)**:
   - 语法与单元测试：`python3 -m py_compile tools/build_video_turntable_atlas.py tools/plant_video36_pipeline.py tools/botanist_studio.py Tests/test_video36_batch_prep_and_flow_049.py` (Exit 0)；`uv run --with pillow --with numpy --with scipy --with 'imageio[ffmpeg]' python -m unittest Tests/test_video36_batch_prep_and_flow_049.py -v` -> `Ran 7 tests in 7.558s · OK`（含新增 `test_openloop_proportional_stitch_atlas`）。
   - 银杏 (`plant_0134`) `--mode openloop` 开环真三维推进 + 测地线同源闭环实测：
     - **零生图 API 成本**：仅凭单张 V3.1 `0°` 正图 (`ref_000.png`) 递进推进过 `200.7 px` (~250°)，自然演化出背部深橄榄绿树冠包裹主干分叉的真三维背面（彻底消除 `2half` 假 `180°` 图导致的“半圈重置感”），再经株高/锚点/锐度对齐做 `<110°` 顺时针短弧收尾。
     - **视频质量与防杂枝门禁**：四段视频 `cut_spike_ratio = 1.15 / 1.11 / 1.13 / 1.08`（全场零硬切），三段开环 `blur_frames = 0 / 0 / 0`，最大前景宽度门禁（`max_width_px <= 1.22 * front_w`）成功拦截杂枝掠镜。
     - **36F 图集硬指标 (`atlas --draft`)**：`selected_motion_profile` 12 窗单调顺时针 `[-20.31 ~ -39.77]`（`net_dx = -385.73px`, `reversal_windows = 0`, `stall_windows = 0`, **`speed_cv = 0.179`**）；三处衔接差值 `seam_diffs = [9.846, 9.156, 9.247]`，闭环 `loop_seam_diff = 11.829`；`woody_shaft = 36/36`（`rx_med_err_px = 0.87px`, `ry_med_err_px = 0.34px`）。
2. **交付与环境流向 (Delivery & Environment Trace)**:
   - 草稿图集覆盖写入 `src/assets/turntable_lab/plant_0134_video36/atlas_36.webp`（`published: false`），经 Mutagen 自动同步至 PVE `172.16.51.19:18087` 供人工转盘复验。
