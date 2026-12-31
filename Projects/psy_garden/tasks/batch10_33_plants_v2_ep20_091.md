---
id: batch10_33_plants_v2_ep20_091
title: 'Batch 10: 33 Plants V2 ep20 36F 440px (plant_0266–plant_0305)'
status: completed
priority: high
tags:
- video36
- batch10
- colab
session: conversation://9d26d51e-f955-47d5-9543-cf820d764bd5
---

# Batch 10: 33 Plants V2 ep20 36F 440px (plant_0266–plant_0305)

## 任务目标与背景
Run Batch 10 (33 plants: plant_0266..plant_0305) on PVE Colab kaelina L4 via pve_colab_batch_driver.py (--persistent-models --auto-slice --max-vm-tries 6) using Wan2.1-I2V-14B + psygarden_orbit360cw_v2-000020.safetensors, followed by SHA256/shape checks, dark-olive #6D674E visual QA, keying/spin audits, and live PVE verification targeting HD_440=317, LEGACY_220=0 (66 plants remaining).

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **输入门禁（Gate 1）**: `scratch/prep_batch10_33.py` 校验 33 株（`plant_0266`–`plant_0305`），结果 `26 PASS / 7 WARN / 0 FAIL`（纯白底 `255.0`），并完成 `batch10_33_inputs.jpg` 目检。
- **推理与下载校验**: Colab A100（`gpu-a100-s-ut-ass1c0-2anuez76jwda4`, `7.39s/it`）完成 `COLAB_BATCH_DRIVER_COMPLETE batch=batch10_33 verified=33/33`；本地 `scratch/ingest_batch10_33.py` 通过 `33/33` MP4 SHA256 与 `(49, 512, 512, 3)` 帧尺寸校验。
- **暗橄榄绿（`#6D674E`）目检与返修**:
  - 旋转方向：`plant_0290`/`0304`/`0285` 等全为顺时针（CW），**零反转返修**。
  - 抠图重切（7 株，`task-5746`，exit code `0`）：
    - `pockets → strict_pockets`（保留白花）：`plant_0273`（礼文薄雪草）、`plant_0275`（素馨属）、`plant_0291`（毛曼陀罗）。
    - `strict_pockets → pockets`（清除内部死白）：`plant_0281`（日本山椒）、`plant_0290`（月桂）、`plant_0295`（宽叶苏铁）、`plant_0298`（羊角拗）。
    - 经 `batch10_fixed_qa.jpg`（`0°/90°/180°/270°`）目检确认全部锐利干净。
  - 已知遗留问题（诚实标注）：`plant_0271`（彩雲閣）在 `seed=42` 与 `seed=1024` 下均出现静止冻结（`static_or_frozen_video`），留待后续 `seed=2025` 单独补救；`plant_0287`（霸王鞭）与 `plant_0304`（紅豆杉）经目检旋转流畅，为宽冠幅 `root_ry_drift` 误报。
- **保护文件校验**: `ls -la tools/root_anchor_calibrator.py src/styles.css src/assets/plants/manifest.json` 确认时间戳未变（Nov 18 / Nov 26）。

### 2. 交付轨迹（Delivery Trace）
- **Bundle**: `tools/turntable_model_lab/batch10_33_bundle.tar.gz`（`7,044,028 B`, `sha256=2d6f7934345d22fb0c90ffcd7394a784154511b0e6c570b9a11994ff106b2fc5`）。
- **PVE 实时核验（`task-5767`）**: 7 个返修目录已 `scp -r` 同步至 `Antigravity:/root/Projects/psy_garden/src/assets/turntable_lab/`，实测 `PVE_METAS: 317 HD_440: 317 LEGACY_220: 0 qa_counts: {'WARN': 66, 'FAIL': 13, 'PASS': 238}`。
- **算力与账单（`kaelina`）**: `No active sessions.`, `Usage rate: 0.00/hr`, `Active assignments: 0`, 余额 `979.47 CU`（本批消耗 **`20.44 CU`**，`999.91 → 979.47 CU`）。
- **剩余池**: `66` / `383` 株（仅剩 Batch 11 & Batch 12 两批）。
