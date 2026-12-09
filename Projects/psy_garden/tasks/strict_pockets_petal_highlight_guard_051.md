---
id: strict_pockets_petal_highlight_guard_051
title: 修复 strict_pockets 白花高光误穿孔并重切曼陀罗 36F 图集
status: completed
priority: medium
tags:
- video36
- keying
- postprocess
- datura
session: 5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 修复 strict_pockets 白花高光误穿孔并重切曼陀罗 36F 图集

## 变更概述
定位并修复白花旋转时花瓣表面出现“随旋转游走的小斑点”根因：原 `key_white_background_rgba(..., key_mode="strict_pockets")` 会将白色花瓣内部的纯白高光块 (`r_min>=249 & chroma<=5`) 误判为枝叶镂空挖成透明孔洞，透出底层深色背景。在 `tools/build_video_turntable_atlas.py` 中新增 3px 外环亮度与非绿花瓣像素占比护盾 (`ring_luma < 178.0 and ring_petal_ratio < 0.35`)，并免费重切上线 `plant_0177` 曼陀罗 36F 图集。

## 验证结论
- **质量与单测验证**：
  - `python3 -m py_compile tools/build_video_turntable_atlas.py` 通过；
  - `uv run --with pillow --with numpy --with scipy python -m unittest Tests/test_video36_batch_prep_and_flow_049.py`：`Ran 4 tests in 3.484s · OK`。
- **视觉与孔洞统计验证（`plant_0177` 曼陀罗 36 帧紫红底透底对比）**：
  - 修复前全部花瓣高光穿孔（第 0–5 帧及第 24–35 帧中央白花内部大块透底）已 **100% 清零**，同时完整保留 `324` 处真实枝叶间背景镂空；
  - `src/assets/turntable_lab/plant_0177_video36/atlas_36.webp`（`webp_bytes = 702358`，`published = true`）已原地更新落盘。

## 验证结论
- [x] 核心逻辑已实现并通过验证
