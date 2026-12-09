---
id: godot_video36_reusable_pipeline_and_gallery_045
title: 封装可复用两段式 360° 视频雪碧图生产管线并完成 3 株异构植物实测与多株展览舱上线
status: completed
priority: high
tags:
- pipeline
- godot
- video
- turntable
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 封装可复用两段式 360° 视频雪碧图生产管线并完成 3 株异构植物实测与多株展览舱上线

## 任务目标与背景
封装可复用两段式 360° 视频转盘生产管线 tools/plant_video36_pipeline.py（支持自动黑/白底提取、180° 背视图生成/接入、串行前后半圈 3s 无中间图视频生成、防摆锤与硬切体检、白花安全等弧长 WebP 图集切片与多物种索引），并用 3 株不同生态型植物（plant_0005 羅漢松、plant_0003 虞美人、plant_0177 曼陀罗）实测且上线多株 Video 36F Gallery。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
### 1. 质量验证（Empirical Verification）
- **四物种 36F 雪碧图实测与目检**：
  - `plant_0000` 孔雀竹芋（`2half`）：`IoU = 0.929`、`cut_spike_ratio = 1.27× / 1.38×`、`min_width_ratio = 0.602`、`pockets`、`atlas_36.webp = 542,210 B`。
  - `plant_0177` 曼陀罗（`4quarter` 自愈串联）：`cut_spike_ratio = 1.26× / 1.51× / 1.23× / 1.69×`（Q0 自动切尾 `2.71→1.26`）、`min_width_ratio = 0.401–0.476`、`strict_pockets`（白花冠实色零破洞）、`atlas_36.webp = 680,042 B`。
  - `plant_0003` 虞美人（`2half` 镜像锁）：`mirror_silhouette_iou = 0.8137`、`cut_spike_ratio = 1.31× / 1.29×`、`min_width_ratio = 0.552 / 0.589`、`pockets`、`crown_h = 159.24`（全域边距缩放零裁切）、`atlas_36.webp = 549,354 B`。
  - `plant_0005` 羅漢松（`2half` 严格轮廓锁）：`mirror_silhouette_iou = 0.9751`、`cut_spike_ratio = 1.54× / 1.17×`、`min_width_ratio = 0.618 / 0.703`、`pockets`、`crown_h = 135.15`、`atlas_36.webp = 457,096 B`。
- **端到端单测与 Web 打包验证（PVE）**：
  - `tools/.venv/bin/python -m unittest -v Tests/test_godot_video_turntable_043.py Tests/test_godot_turntable_lab_042.py Tests/test_godot_courtyard_camera_038.py Tests/test_godot_perspective_depth_037.py`（10 项核心回归用例）与修复缓存版本号断言后的 `Tests/test_godot_video_gallery_045.py`（3 tests，含 Headless Godot `enter_video_gallery()` 同步 36F 旋转、`BtnVideoGallery` 排布、模式互斥及恢复 36 株）全部通过。
  - `godot4 --headless --path /root/Projects/psy_garden/godot --export-pack Web /root/Projects/psy_garden/src/godot_web/index.pck` 导出成功，更新 `src/godot_web/index.html` 中 `"index.pck":872208`；PVE `http://127.0.0.1:18088/` 实测 `light_demo.html`、`godot_web/index.pck`、`video36_index.json?v=045` 及 4 份 `atlas_36.webp?v=045` 均返回 HTTP `200`；`src/styles.css` 与 `src/assets/plants/manifest.json` 零改动。

### 2. 交付追踪（Delivery Trace）
- PVE 规范仓（`/root/Projects/psy_garden`）分支 `main` 已提交：`a74d2a7` (`a74d2a795fed7690ebd74cd6f95b76881e2e3d15`, `feat(video36): add reusable 360 video turntable pipeline and 4-species gallery`, 17 files changed)，未包含任何 `tools/candidates/` 原始视频/中间图二进制。
- Mutagen `psy-garden` 已双向 flush 同步至 Mac 本地工作区，`/Users/kael/.gemini/Projects/psy_garden/git_status.md` 与 `kb/video36_reusable_pipeline_and_iou_lock.md` 已同步更新。
- 实测预览入口：`http://172.16.51.19:18088/light_demo.html?lab=video_gallery`（可按 Q/E 或右键拖拽 360° 同步检验 4 物种转盘与动态影子）。
