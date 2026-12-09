---
id: batch2_30_plants_v2_ep20_075
title: Batch 2 批量生成 30 株 36F 植物（V2 ep20 + 门禁 1-3 全自动流水线）
status: completed
priority: high
tags:
- batch-production
- video36
- qa-gate
session: conversation://9d26d51e-f955-47d5-9543-cf820d764bd5
---

## 任务目标
基于已验证的标准版质量门禁 1-3（`tools/video36_qa_gate.py`）与 PVE 常驻守护流水线，滚动生成 **Batch 2（30 株）** 未制作 36F 的高优先级启用植物（优先扫清 `category_a_66_species.json` 全部剩余物种 + 常规目录补足至 30 株）。

## 执行标准
1. 本地 `plant_video36_pipeline.py --stages prep` 生成纯白 `ref_000_sq.png`（0 次 Gemini 调用），全量过门禁 1 预检并肉眼核验 5×6 拼图。
2. 严格使用 `kaelina` 账号（`HOME=/root/.colab_profiles/kaelina`）跑 V2 `ep20` 纯 `bf16` 49F 推理，开启 `--retry-on-gate-fail` + 每株自动刷新 Token + 自动停机归零校验。
3. 拉回 Mac 校验 SHA256 后统一以 `--sampling linear --auto-key-mode --draft` 切 `440px` 草稿并执行暗橄榄底（`#6D674E`）视觉复检与真逆时针/白花复核，同步至 PVE Botanist Studio 供验收。

## 验证结论

### 1. 质量验证（Quality Verification）
- **云端推理与完整性校验**：30 株 CatA 植物（`plant_0172`–`plant_0331`）全部通过 `kaelina` Colab `L4-Std` 纯 `bf16` V2 `ep20` 推理完成，执行 `uv run --offline ... scratch/ingest_batch2_30.py` 验证 **30/30 MP4 SHA256 与 `metrics_phase3.json` 100% 匹配**，全部帧形状 `(49, 512, 512, 3)`。
  - **Gate 2 自动重试实证**：`plant_0236`（全缘钓宫灯）在 `seed=42` 命中 `open_loop_mismatch`，云端自动触发 `seed=1024` 重跑后转为 `gate2=PASS` 并通过闭环校验（`iou=0.846`）。
  - **自动切图与 3 级门禁结果**：初始 `--sampling linear --auto-key-mode --draft` 切图统计为 **`29 PASS / 1 WARN / 0 FAIL`**（唯一 `WARN` 为 `plant_0274` 浪葉花燭 `likely_ccw_spin`）。
- **暗橄榄（`#6D674E`）四角度目视质检与底座旋转核验**：
  - 逐株目视审查 `batch2_olive_qa_part1.jpg`（15 株）与 `batch2_olive_qa_part2.jpg`（15 株），发现 3 株（`plant_0178` 棣棠花、`plant_0206` 銀合歡、`plant_0258` 雞母珠）因 `--auto-key-mode` 误选 `strict_pockets` 产生枝叶内残留白块；经 `strict_pockets` vs `pockets` 对比图确认后，用 `--key-mode pockets --draft` 重切并通过 `batch2_3fixed_verify.jpg` 复核消除全部白块（均保持 `PASS`）。白花种 `plant_0210`、`plant_0214`、`plant_0265` 保留 `strict_pockets` 完整保留花瓣。
  - 对 4 株正 `dx` 样本（`plant_0214`, `plant_0274`, `plant_0292`, `plant_0303`）执行 4-band 垂直分层光流分析与 `batch2_spin_base_zoom.jpg` 下半部底座红线对照 `plant_0204 (CW_REF)` 目视复核，确认 **30/30 均为真实顺时针旋转（0 例反转）**，未做误翻转。

### 2. 交付与同步追溯（Delivery & Cost Trace）
- **Colab 成本与零泄漏验证**：`kaelina` 余额 `2338.93 CU -> 2315.91 CU`，Batch 2 全部 30 株实耗 **`23.02 CU`**（均摊 **`0.767 CU/株`**，含 1 次 Gate 2 自动重跑及断点续传二次建机）；任务收官后实测 `colab sessions` -> `No active sessions found on server`，`colab usage` -> `Usage rate: 0.00/hr, Active assignments: 0`。
- **PVE Mutagen 同步与在线 Studio 验证**：实测 `http://127.0.0.1:18087/` 与 `:18088/` 均返回 `HTTP 200`；`GET /api/video36/list` 实时返回 **`HD_440=74`**（全园 36F 高清资产达到 **74/74 株 `440px`**，其中 `66 PASS / 8 WARN / 0 FAIL`，0 株旧 `220px`），且 3 株 `pockets` 精修重切结果已实时同步到位。
- **保护文件审计**：`git status -s -- tools/root_anchor_calibrator.py src/styles.css src/assets/plants/manifest.json` 输出为空，零改动。
