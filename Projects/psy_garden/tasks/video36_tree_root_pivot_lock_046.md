---
id: video36_tree_root_pivot_lock_046
title: 锁定大型木本 360° 树干旋转轴心并稳定全物种 36F 根锚点
status: completed
priority: high
tags:
- video36
- godot
- pipeline
- root-anchor
session: 5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 锁定大型木本 360° 树干旋转轴心并稳定全物种 36F 根锚点

## 变更概述
修复大树（plant_0005 羅漢松等木本）在 360° 视频转盘旋转时根锚点随低垂前景绿枝漂移的问题，升级 Stage 1 与 Stage 3 为严格褐色木质主干检测 + 一阶周期 Huber-IRLS 刚体枢轴拟合 + 动态 cell_anchor_y 防底缘裁切，并重建图集刷新 Godot Web 缓存版本（046）。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证**：
  - `python3 -m py_compile tools/build_video_turntable_atlas.py tools/plant_video36_pipeline.py Tests/test_godot_video_gallery_045.py` 退出码 `0`。
  - 离线零 API 调用重建三大图集并经 `read_file` 目视核验拼版：
    - `plant_0005`（羅漢松 `tree`）：`woody_shaft=36/36` 帧全命中，`rx_med_err_px=3.06`、`ry_med_err_px=5.01`，`root_anchor_px=[110.0, 198.0]`，`crown_h=164.3`（原 `135.15`），`220×220` 格底行零像素裁切。
    - `plant_0003`（虞美人 `flower`）：`root_anchor_px=[110.0, 206.0]`，`crown_h=165.54`（原 `159.24`），`rx_med_err_px=17.62`、`ry_med_err_px=1.13`。
    - `plant_0177`（曼陀罗 `flower`）：`rx_med_err_px=2.65`、`ry_med_err_px=1.39`，`root_anchor_px=[110.0, 212.0]`，`crown_h=188.0`。
  - PVE 单次运行全量相关测试：`tools/.venv/bin/python -m unittest Tests/test_godot_video_gallery_045.py Tests/test_godot_video_turntable_043.py Tests/test_godot_turntable_lab_042.py Tests/test_godot_courtyard_camera_038.py Tests/test_godot_perspective_depth_037.py` -> `Ran 13 tests in 4.692s - OK`（0 失败 / 0 跳过）。
  - PVE Web 服务 `http://127.0.0.1:18088/` 实测 `light_demo.html`、`godot_web/index.pck`、`assets/turntable_lab/video36_index.json?v=046`、`assets/turntable_lab/plant_0005_video36/atlas_36.webp?v=046` 全部返回 HTTP `200`。
- **交付记录**：
  - PVE 执行 `godot4 --headless --path /root/Projects/psy_garden/godot --export-pack Web /root/Projects/psy_garden/src/godot_web/index.pck` 刷新打包（`872208` 字节，缓存版本 `LAB_ASSET_VER = "046"`）。
  - PVE `main` 提交 `4df7080`（`fix(video36): lock woody trunk pivot and stabilize 36F root anchors`，16 个文件变更；`src/styles.css`、`src/assets/plants/manifest.json`、`tools/root_anchor_calibrator.py` 均零改动，未纳入 `tools/candidates/` 原始文件）。
  - Mutagen 双向同步已刷新回 Mac，已同步更新 `git_status.md` 与 `kb/video36_reusable_pipeline_and_iou_lock.md`。
