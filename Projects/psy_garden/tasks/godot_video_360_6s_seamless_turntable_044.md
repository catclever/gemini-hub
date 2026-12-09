---
id: godot_video_360_6s_seamless_turntable_044
title: 基于无时间戳 6s 连续 360° 视频与等弧长均匀重采样升级零跳变 36 帧雪碧图集
status: completed
priority: high
tags:
- godot
- video
- turntable
- calathea
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 基于无时间戳 6s 连续 360° 视频与等弧长均匀重采样升级零跳变 36 帧雪碧图集

## 任务目标与背景
以方案 B 用 Gemini Omni 1.2 Flash（去掉所有分镜时间戳）生成 6s 720p 无硬切 360° 旋转视频，并增加帧间运动等弧长均匀重采样切片（36 帧 RGBA WebP）与浏览器缓存穿透，解决从正面到侧面的跳变问题。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (Dual-Track)
- **质量验证 (Quality Verification)**:
  - **对比实验归因与零硬切半圈拼接验证**:
    - 方案 B（`multi6` 6s 无时间戳但传多张中间参考图）：144 帧中仍因额外多图触发 2 次硬切（第 55→56 帧 `18.20`、第 95→96 帧 `15.29`，`cut_spike_ratio = 14.39x`，且居中停顿在 `ref_180` 约 1.6s）。
    - **方案 2（`opt2_half` 无任何中间参考图，仅 `0°` 首帧 + `180°` 尾帧 3s 纯插值）**：实测 72 帧 `median_frame_diff = 3.197`、`max_frame_diff = 4.047`、**`cut_spike_ratio = 1.27x`**，顺时针旋转方向与首版零硬切后半圈（`48..95` 帧，`1.38x`）完全同向；经 `build_video_turntable_atlas.py` 等弧长重采样（`arclength`）无缝拼接后，`stitch_seam_diff = 5.778`、`loop_seam_diff = 7.699`、全片综合 `cut_spike_ratio = 1.38x`，产出的 [atlas_36.webp](file:///Users/kael/Projects/psy_garden/src/assets/turntable_lab/plant_0000_video36/atlas_36.webp)（`1320x1320` RGBA，`542,210B`）与 [video_36_opt2_contact_sheet.jpg](file:///Users/kael/.gemini/antigravity/brain/5d790e93-04e6-43ef-b03b-bd7f64dac343/video_36_opt2_contact_sheet.jpg) 通过目视门控（枝叶夹角纯白空洞全清、乳白条纹完整、36 帧红点锚定 `(110, 212)` 零抖动）。
    - 方案 1（`opt1_solo` 单图闭环）在并发代理请求下遭遇客户端 `APITimeoutError (ReadTimeout ~640s)`，遵循成本门控未擅自重复计费重试。
  - **PVE 单元测试（Single-Run）**：执行 `tools/.venv/bin/python -m unittest -v Tests/test_godot_video_turntable_043.py Tests/test_godot_turntable_lab_042.py Tests/test_godot_courtyard_camera_038.py Tests/test_godot_perspective_depth_037.py`，**`Ran 10 tests in 4.981s — OK`**。
  - **Web 打包、缓存穿透与 HTTP 200 校验**：`Garden.gd` 与 `light_demo.html` 全面升级 `v=044` 资源缓存版本号；`--export-pack Web` 重打包 `src/godot_web/index.pck` 为 `870,432B` 并同步 `src/godot_web/index.html`；PVE `http://127.0.0.1:18088/` 实测 `light_demo.html` (`200`, `3093B`)、`godot_web/index.pck` (`200`, `870432B`)、`assets/turntable_lab/plant_0000_video36/atlas_36.webp?v=044` (`200`, `542210B`)、`assets/turntable_lab/plant_0000_video36/metadata.json?v=044` (`200`, `1416B`)。
- **交付链路 (Delivery Trace)**:
  - PVE Canonical `main` 提交 SHA：`a494c2f`（commit: `feat(godot): upgrade video turntable atlas to zero-cut stitched 36-frame loop`，暂未推送 GitHub `origin/main`）；Mutagen 双向同步已 flush 回 Mac；线上对比入口：`http://172.16.51.19:18088/light_demo.html?lab=video36`。
