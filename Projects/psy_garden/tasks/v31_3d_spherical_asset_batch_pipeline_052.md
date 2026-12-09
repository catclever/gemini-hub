---
id: v31_3d_spherical_asset_batch_pipeline_052
title: 建立 V3.1 立体球冠批产管线并完成 3 株翻车物种 single360 翻盘验证
status: completed
priority: high
tags:
- v31
- video36
- pipeline
- botanist
session: 5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 建立 V3.1 立体球冠批产管线并完成 3 株翻车物种 single360 翻盘验证

## 变更概述
建立 V3.1「15° 微俯视立体球冠图」资产重绘与批产管线：更新 `.agents/skills/botanist/SKILL.md` 立体生图铁律，优化 `tools/plant_video36_pipeline.py` 的 `single360` 零 API 备图与 `V3.1` 原图优先级，新增可断点并发脚本 `tools/batch_regen_v31_3d.py`，修复 `tools/build_video_turntable_atlas.py::detect_turntable_frame_root()` 漏识冷灰褐树皮、误吸紫红叶的枢轴 Bug，并使用 `plant_0134` 银杏、`plant_0013` 王族海棠、`plant_0054` 鐵筷子屬完成全链路实测对比。

## 验证结论
- **质量与单测验证**：
  - `python3 -m py_compile tools/plant_video36_pipeline.py tools/batch_regen_v31_3d.py tools/build_video_turntable_atlas.py` 通过；
  - `uv run --with pillow --with numpy --with scipy python -m unittest Tests/test_video36_batch_prep_and_flow_049.py`：`Ran 4 tests in 3.442s · OK`；
  - `tools/batch_regen_v31_3d.py` 并发产出 3 株 `1024x1024` 纯白四角原图并顺延入库（`0134/03`、`0013/03`、`0054/02`），`src/assets/plants/manifest.json` 启用物种精确保持 `383`，`src/styles.css` 与 `tools/root_anchor_calibrator.py` 未被修改；
  - `plant_0013` 修复灰树皮识别后，`front_anchor_uv` 由 `[0.2481, 0.8182]` 恢复至 `[0.5124, 0.9852]`（零断根）。
- **V3.1 重绘前后 `single360` 实测对比（均已切为草稿态 `published=False` 供工坊审阅）**：
  - `plant_0013` 王族海棠：`min_width_ratio` `0.514 (扁片+鬼影)` → `0.813`（全周圆润、无鬼影、`cut=1.30`、`ry_err=0.16px`）；
  - `plant_0054` 鐵筷子屬：由半圈回摆+底端泥斑 → 真 360° 转至背面、`min_width_ratio=0.652`、`cut=1.27`、`ry_err=0.51px`，紫红底核验白花 0 破洞且根茎干净无泥块；
  - `plant_0134` 银杏：`min_width_ratio` `0.218 (刀锋纸片)` → `0.918`（饱满金叶球冠、`cut=1.25`、`ry_err=0.29px`，仅 `F27–F28` 外缘有轻微 2–3 帧叠影过渡）。

## 验证结论
- [x] 核心逻辑已实现并通过验证
