---
id: fix_turntable_atlas_below_root_shrink_deadzone_067
title: 修复视频切片器根下余量缩放死区以统一 440px 株高
status: completed
priority: medium
tags:
- turntable
- atlas-slicer
- bugfix
session: 9d26d51e-f955-47d5-9543-cf820d764bd5
---

## 根因与修改内容
1. [build_video_turntable_atlas.py](file:///Users/kael/Projects/psy_garden/tools/build_video_turntable_atlas.py#L766-L795): 抽离并修复 `_resolve_cell_anchor_y()`，消除了 `default_below_cap (8 px)` 与原抬升阈值 `6.0 * scale_unit (12 px)` 之间的收缩死区——当 `est_below_px > bottom_margin - edge_pad` 时即刻上抬 `cell_anchor_y`（`est_above_px + est_below_px <= avail_h` 时取 `ceil(est_below_px) + edge_pad`，否则按比例分配），限位 `[0.76 * cell_size, cell_size - bottom_margin]`，避免 9–13 px 根须探测触发全图 `shrink` 压扁树高。
2. [test_video36_batch_prep_and_flow_049.py](file:///Users/kael/Projects/psy_garden/Tests/test_video36_batch_prep_and_flow_049.py#L675-L712): 新增回归用例 `test_resolve_cell_anchor_y_eliminates_below_root_shrink_deadzone`，覆盖平稳落地（保持 `424`）、8–12 px 死区样本及大垂叶比例分配三类路径。

## 验证结论
- 单测复测：`uv run --offline --with numpy --with pillow --with scipy --with imageio --with imageio-ffmpeg python -m unittest Tests/test_video36_batch_prep_and_flow_049.py Tests/test_phase2_v2_lab.py -v` -> 共 15 项通过 12 项（`test_resolve_cell_anchor_y_eliminates_below_root_shrink_deadzone`、`test_openloop_proportional_stitch_atlas` 及 `test_phase2_v2_lab.py` 全部 3 项均 `ok`；其余 3 项为既有无关失败：`test_studio_flow_prompts_and_upload_mp4` 因沙箱禁 `127.0.0.1` 本地端口绑定报 `PermissionError`，`test_openloop_pivot_color_and_width_lock` 与 `test_single360_atlas_draft_and_watermark_clean` 仍断言旧版 220px `1320x1320`）。
- 全量重切与视觉验收：重切全部 12 支 Phase 2 V2 盲测视频，`plant_0134` 四档 `ep10/15/20/25` 的 `crown_h` 全部恢复一致 **`376.0`**（`w0 = 385–387 px`，`root_anchor_px` 自适应微调至 `[220, 421/424/422/420]`），并生成 [phase2_v2_showdown.jpg](file:///Users/kael/.gemini/antigravity/brain/9d26d51e-f955-47d5-9543-cf820d764bd5/phase2_v2_showdown.jpg) 及三张分物种高清对比图（`v2_showdown_plant_0134.jpg`、`v2_showdown_plant_0050.jpg`、`v2_showdown_plant_0177.jpg`）目检通过。
- 生产目录 `src/assets/turntable_lab/` 未作修改。
