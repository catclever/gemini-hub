---
id: v31_4quarter_optical_flow_turntable_053
title: 升级 V3.1 胖四视图 4quarter + 光流匀速抽帧 + 单段防反转门禁并实测银杏
status: completed
priority: high
tags:
- video36
- turntable
- optical-flow
- v3.1
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 升级 V3.1 胖四视图 4quarter + 光流匀速抽帧 + 单段防反转门禁并实测银杏

## 任务目标与背景
升级 V3.1 胖四视图 (4quarter: 0°→90°→180°→270°→0°) 管线：1) 90°/270° 胖侧冠宽度门禁 (right_width_ratio >= 0.68) 与自动重抽择优；2) 单段 3s 四分之一圆光流水平位移 (dx_curve) 防反转门禁与自动单段重试；3) build_video_turntable_atlas.py 基于前景水平旋转光流 |dx_i| 的等角弧长匀速抽帧（4×9=36 帧）；4) 银杏 (plant_0134) V3.1 4quarter 端到端实测与品红底 X-ray 验收。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证 (Quality & Functional Verification)**:
   - 语法与单元测试：`python3 -m py_compile tools/build_video_turntable_atlas.py tools/plant_video36_pipeline.py tools/botanist_studio.py Tests/test_video36_batch_prep_and_flow_049.py` (Exit 0)；`uv run --with pillow --with numpy --with scipy --with 'imageio[ffmpeg]' python -m unittest Tests/test_video36_batch_prep_and_flow_049.py -v` -> `Ran 6 tests in 4.345s · OK`（覆盖前景光流等角弧长抽帧抗静止叶噪、反向区间检测、胖侧冠宽度门禁自动重抽及 4quarter Flow 导出包）。
   - 银杏 (`plant_0134`) V3.1 4quarter 端到端实测：
     - **胖四视图 (`prep`)**：正背对称 `IoU = 0.9942`，侧冠宽度比 `right_width_ratio = 1.002` / `left_width_ratio = 1.002`，修复高色度秋叶干扰后四向树干根锚点锁定 `0.5036 / 0.5023 / 0.4964 / 0.4977`。
     - **四段视频与防反转/防叠化门禁 (`video`)**：Q0~Q3 四段 `min_width_ratio = 0.978 / 0.923 / 0.955 / 0.912`（零侧扁），`reversal_windows = 0 / 0 / 0 / 0`（零反向），首段叠化模糊由清晰度门禁拦截重抽后 `blur_frames` 从 `8` 降至 `1`（尾跳自动裁切 `2.55 -> 1.41`）。
     - **36F 图集 (`atlas --draft` + 品红底 X-ray)**：`selected_motion_profile` 12 窗全部单调负向 `[-42.97 .. -50.49]`（`net_dx = -397.57px`, `reversal_windows = 0`, `stall_windows = 0`, `speed_cv = 0.369`）；`woody_shaft = 36/36`（`rx_amp_px = 1.79px`, `ry_med_err_px = 0.24px`）；36 格清晰度最低 `23.05`（中位数 `25.8`），品红底复查零白边重影、零穿孔。
2. **交付与环境流向 (Delivery & Environment Trace)**:
   - 草稿产物写入 `src/assets/turntable_lab/plant_0134_video36/atlas_36.webp`（`published: false`，不影响线上已发布 4 株索引），通过 Mutagen 自动同步至 PVE `172.16.51.19:18087` 供人工转盘验货。
