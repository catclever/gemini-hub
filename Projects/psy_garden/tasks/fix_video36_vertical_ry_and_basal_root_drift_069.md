---
id: fix_video36_vertical_ry_and_basal_root_drift_069
title: 修复视频转盘切片垂直浮动与基部枢轴漂移并全量重切 13 株草稿
status: completed
priority: high
tags:
- video36
- root-anchor
- botanist-studio
session: conversation://9d26d51e-f955-47d5-9543-cf820d764bd5
---

# 修复视频转盘切片垂直浮动与基部枢轴漂移并全量重切 13 株草稿

## 变更概述
针对熊童子 (plant_0184)、紫藤属 (plant_0126)、仙客来 (plant_0114)、南美三角酢浆草 (plant_0125)、含羞草 (plant_0130)、金琥 (plant_0050) 旋转中根部上下浮动与左右摆动问题，升级 build_video_turntable_atlas.py 将 fit_ry 锁为刚性平面常数 (harmonics=0) 并为高抖动非木本/球形植物引入 basal_core 保底，全量 13 株重切同步 PVE Studio。
## 验证结论
1. 单元测试：`Tests/test_phase3_v2_batch_infer.py`、`Tests/test_phase2_v2_lab.py` 与 `Tests/test_video36_batch_prep_and_flow_049.py` 切片回归测试全通。
2. 视觉与数值复核：`plant_0126` 紫藤属、`plant_0184` 熊童子 (`rx_amp=2.31, ry_err=3.89`)、`plant_0125` 南美三角酢浆草 (`rx_amp=0.0`)、`plant_0114` 仙客来 (`ch=376.0, ra=[220,411]`)、`plant_0130` 含羞草 (`rx_amp=0.0`)、`plant_0050` 金琥 (`rx_err=1.0, ry_err=0.33`) 在 36 帧接触图中均稳定贴合红色枢轴。
3. PVE 同步：Mutagen 已将新图集与元数据同步至 `/root/Projects/psy_garden/src/assets/turntable_lab/`，PVE Studio (`http://172.16.51.19:18087`) 实时生效。

## 验证结论
- [x] 核心逻辑已实现并通过验证
