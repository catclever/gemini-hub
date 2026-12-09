---
id: video36_batch_prep_and_flow_roundtrip_048
title: 封装 36F 批量 Prep 备图与 Google Flow 视频回流管线并执行 16 株 Tier-1 备料
status: completed
priority: high
tags:
- video36
- batch-prep
- google-flow
- botanist-studio
session: 5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 封装 36F 批量 Prep 备图与 Google Flow 视频回流管线并执行 16 株 Tier-1 备料

## 变更概述
- [tools/build_video_turntable_atlas.py](file:///Users/kael/Projects/psy_garden/tools/build_video_turntable_atlas.py)：新增 `_mask_16x9_corner_watermark()` 在 `16:9` 宽屏视频抠图前屏蔽右下角 Google Flow / Veo 水印；`build_video_atlas()` 新增 `mask_corner_watermark=True` 与 `published=True`。
- [tools/plant_video36_pipeline.py](file:///Users/kael/Projects/psy_garden/tools/plant_video36_pipeline.py)：补充 16 个 Tier-1 `KNOWN_LABELS`；新增 `build_flow_prompts()`、`write_flow_prompt_files()`（产出 `flow_prompts.json/.txt`）、`export_flow_bundle()`（产出 `tools/candidates/flow_export/<id>_<name>/`）；支持 `--mode single360`（单段 360° Flow MP4 切片）与 `--draft`（写入 `published=false` 草稿态）；并在 `_calibrate_and_align_16x9()` 中修复宽底球形/丛生植物（如 `plant_0050` 金琥）水平居中偏心问题。
- [tools/batch_video36_prep.py](file:///Users/kael/Projects/psy_garden/tools/batch_video36_prep.py) & [tools/video36_tier1_batch.txt](file:///Users/kael/Projects/psy_garden/tools/video36_tier1_batch.txt)：支持并发 `prep` 备图、基于 `mirror_silhouette_iou >= 0.78` 的 Keep-Best-IoU 自动重试、断点续跑、报告（`prep_batch_report.json/.md`）与双栏全景对比接触表（`prep_batch_contact_sheet.jpg`）。
- [tools/botanist_studio.py](file:///Users/kael/Projects/psy_garden/tools/botanist_studio.py)：新增 `POST /api/video36/upload_mp4`、`/api/video36/list` 返回 `flow_prompts` 与 `mp4_slots`、`single360` 模式支持、`Prep IoU` 卡片状态徽章，以及弹窗内 Flow 首尾图下载、Prompt 一键复制与 MP4 回流上传区。
- [Tests/test_video36_batch_prep_and_flow_049.py](file:///Users/kael/Projects/psy_garden/Tests/test_video36_batch_prep_and_flow_049.py)：覆盖水印屏蔽、`single360` + `--draft` Atlas 构建、Keep-Best-IoU 重试与报告生成、Studio `upload_mp4` 与 Flow UI 检查。

## 验证结论
1. **质量验证（单元测试 + 实跑 16 株 Tier-1 Prep + 人工看图校准）**：
   - PVE 单元测试：`tools/.venv/bin/python -m unittest -v Tests/test_video36_batch_prep_and_flow_049.py Tests/test_botanist_studio_video36_048.py Tests/test_godot_video_gallery_045.py Tests/test_asset_soft_disable_032.py` -> **`Ran 11 tests in 10.370s` · `OK`**。
   - Mac 端实际批跑 16 种 Tier-1（`batch_video36_prep.py --list-file tools/video36_tier1_batch.txt --mode 2half --workers 3 --min-iou 0.78 --max-retries 1`）：**Total `16` | PASS `15`（`IoU 0.8077–0.9769`）| REVIEW `1`（`plant_0018` 黄扇鸢尾 `IoU 0.2579`，细长叶片移位导致像素重叠度偏低）| FAILED `0`**。
   - 看图检查捕获 `plant_0050` 金琥 `front_anchor_uv[0]=0.7783` 偏心问题并在 `_calibrate_and_align_16x9()` 修复重排，复检回归中心 `[0.4981, 0.9508]`；`git diff --name-only src/styles.css src/assets/plants/manifest.json tools/root_anchor_calibrator.py` 输出为空。
2. **交付追踪（Git + Mutagen + 元数据同步）**：
   - PVE `main` 提交：`157c3a2`（`feat(video36): add batch prep pipeline, Flow round-trip workbench, and Tier-1 batch`，6 files changed）并成功推送 `origin/main`（`f09a799..157c3a2`），`tools/candidates/video36_runs/` 与 `tools/candidates/flow_export/` 未入 Git。
   - Mutagen 双向同步与 `git_status.md` 已更新；按 `dev-server` 按需原则暂未重启 PVE `18087`。
