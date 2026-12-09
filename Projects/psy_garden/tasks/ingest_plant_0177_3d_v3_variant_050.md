---
id: ingest_plant_0177_3d_v3_variant_050
title: 将新版球形立体曼陀罗切片入库为 plant_0177/03 并同步索引
status: completed
priority: medium
tags:
- asset
- datura
- v3
- manifest
session: 5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 将新版球形立体曼陀罗切片入库为 plant_0177/03 并同步索引

## 变更概述
将新版球形立体 0° 曼陀罗 (`tools/candidates/processed/candidate_plant_0177_曼陀罗_3d_v2.jpg`) 正式切片入库为 `src/assets/plants/plant_0177/03`，软禁用旧版平面变体 `plant_0177/02`（`enabled: false`），清理重复备选图并重建 `manifest.json` 与 `video36_index.json`。

## 验证结论
- **质量与入库验证**：
  - `uv run --with pillow python tools/build_plant_asset.py ... plant_0177 03 "曼陀罗 (植物)" --no-css` 生成 `layer_red.png` / `layer_green.png` / `layer_blue.png`（`257x250`，`root_anchor=[0.5024, 0.996]`，`root_width=85`，`ground_ellipse=[85, 47]`）。
  - `python3 tools/generate_plant_manifest.py` 重建 `src/assets/plants/manifest.json`，启用物种总数保持 `383`，`plant_0177` 指向 `assets/plants/plant_0177/03` 并完整继承 `ai_analysis`。
  - `src/styles.css` 与 `tools/root_anchor_calibrator.py` 均未改动。
  - 已与 `single360` 球形 36F 图集对齐索引（本地落盘与 Mutagen 同步，未执行 Git commit/push）。

## 验证结论
- [x] 核心逻辑已实现并通过验证
