---
id: batch4_30_plants_v2_ep20_078
title: Batch 4 批量生成 30 株 36F 植物（plant_0031–plant_0068）
status: completed
priority: high
tags:
- batch-production
- video36
- qa-gate
session: conversation://9d26d51e-f955-47d5-9543-cf820d764bd5
---

# Batch 4 批量生成 30 株 36F 植物（plant_0031–plant_0068）

## 任务目标与背景
使用持久化 `--persistent-models` + 看门狗增强驱动 `pve_colab_batch_driver.py` 与 `kaelina` L4 在线生成 **Batch 4（30 株：`plant_0031`–`plant_0068`）** 36F `440px` 草图：
1. 从剩余 279 株中按顺序选取 30 株，执行本地 `--prepare-local` + Gate 1 + 5×6 输入底图全检；
2. 沿用 `kaelina` + PVE 边下边切（`--auto-slice`），结束后核验 `No active sessions found on server`（`0.00/hr`）；
3. 拉回 Mac 执行 SHA256 全校、暗橄榄（`#6D674E`）四视角审片 + `f0..f10` 局部放大复核抠图与旋向、重切微调并验证 PVE Studio `/api/video36/list` 推进至 **134 株**。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：
  - **Batch 4（30/30：`plant_0031`–`plant_0068`）SHA256 & 形状核验**：`tools/turntable_model_lab/batch4_30_out/` 全量 30 支 MP4 均通过 `metrics_phase3.json` `SHA256` 校验与 `(49, 512, 512, 3)` 检查；单卡常驻推理总计 `21,822.5s`（单种子 `618.1s–628.4s`，峰值显存 `19.17 GB`），期间 Gate 2 显存内零重载重试 `plant_0037`、`0041`、`0045`、`0056`（4 株 `seed=1024` 全翻 `PASS`）及 `plant_0062`；`kaelina` 余额由 `2297.75 CU` 降至 `2274.57 CU`（实耗 `23.18 CU`），停机校验 `No active sessions found on server`（`Usage rate: 0.00/hr`）。
  - **暗橄榄（`#6D674E`）四视角逐株审查 + `f0..f10` 局部放大精修**：
    1. 门禁修偏与回归：`tools/video36_qa_gate.py` 修复细高花梗植物（如 `plant_0062` 老翁龍舌蘭，`median_raw_diff=5.501`、`lower_band_net_dx=-120.79`、`lower_stall=0`）被整帧光流误判为 `static_or_frozen_video` 的缺陷，并在 `Tests/test_video36_qa_gate_074.py` 增补单测；执行 `uv run --offline --with numpy --with pillow --with scipy --with imageio --with imageio-ffmpeg python3 -m unittest -v Tests/test_video36_qa_gate_074.py Tests/test_botanist_studio_qa_074.py Tests/test_phase3_v2_batch_infer.py`：**Ran 41 tests in 10.728s — OK (41 passed, 0 failed)**。
    2. 抠图与旋向定标：将 `plant_0039`（毒魚豆）、`plant_0044`（牛至）重切为 `--key-mode pockets` 清净花簇夹缝白点；保留 `plant_0052`（洋金花）改进版 `strict_pockets` 零孔洞完好渲染；经 `f0..f10` 放大追踪确认仅 `plant_0031`、`0059`、`0063` 为真 CCW 并加 `--reverse-first-half` 转正为 CW，排除 `plant_0033`、`0052`、`0061` 及 `ambiguous` 株 `0036`、`0060`、`0064`、`0066`、`0068` 的光流假阳性。
    3. 复检定稿：Batch 4 提升至 **20 PASS / 10 WARN / 0 FAIL**；全园 Botanist Studio（`http://172.16.51.19:18087/api/video36/list`）实测 **`134/134`（109 PASS / 25 WARN / 0 FAIL，`HD_440=134`, `LEGACY_220=0`）**。
- **交付与状态追踪**：MP4、Atlas、元数据及脚本已由 Mutagen 同步至 PVE `/root/Projects/psy_garden`（`studio_http=200` / `web_http=200`），受保护文件 `tools/root_anchor_calibrator.py`、`src/styles.css`、`src/assets/plants/manifest.json` 保持纯净未改（本工作区无本地 `.git`，改动在 PVE 仓库内待主流程统一提交）。
