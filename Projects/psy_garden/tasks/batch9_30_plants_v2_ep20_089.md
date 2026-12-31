---
id: batch9_30_plants_v2_ep20_089
title: 'Batch 9: 30 Plants V2 ep20 36F 440px (plant_0231–plant_0264)'
status: completed
priority: high
tags:
- video36
- batch9
- colab
session: conversation://9d26d51e-f955-47d5-9543-cf820d764bd5
---

# Batch 9: 30 Plants V2 ep20 36F 440px (plant_0231–plant_0264)

## 任务目标与背景
Run Batch 9 (30 plants: plant_0231..plant_0264) on PVE Colab kaelina L4 via pve_colab_batch_driver.py (--persistent-models --auto-slice --max-vm-tries 6) using Wan2.1-I2V-14B + psygarden_orbit360cw_v2-000020.safetensors, followed by SHA256/shape checks, dark-olive #6D674E visual QA, keying/spin audits, and live PVE Studio verification targeting HD_440=284, LEGACY_220=0.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 阶段断点记录（2026-12-27）
- **已完成并校验落盘**：`20/30`（`plant_0231`–`plant_0253`，PVE `/root/colab_staging/batch9_30_run/downloads/`）
- **剩余未跑**：`10/30`（`plant_0254`, `plant_0255`, `plant_0256`, `plant_0257`, `plant_0259`, `plant_0260`, `plant_0261`, `plant_0262`, `plant_0263`, `plant_0264`）
- **停止原因**：`pve_colab_batch_driver.py` 在完成 20/30 后遭遇 Google Colab GPU 池持续 `ALL_UNAVAILABLE`，达 `max_vm_tries=6` 后安全退出；未丢失任何已完成 MP4。
- **算力与账单**：`kaelina` `No active sessions.`、`Usage rate: 0.00/hr`、`Active assignments: 0`，余额 `1021.42 → 1007.44 CU`（已耗 `13.98 CU`）。监控定时任务 `task-5301` 已取消。

## 验证结论

### 1. 质量验证（Quality Verification）
- **MP4 完整性与规格校验**：`uv run --offline --with numpy --with pillow --with scipy --with imageio --with imageio-ffmpeg python /Users/kael/.gemini/antigravity/brain/9d26d51e-f955-47d5-9543-cf820d764bd5/scratch/ingest_batch9_30.py` → `Verified 30/30 MP4 SHA256 + (49, 512, 512, 3) shapes cleanly.`（并补切本地唯一缺失草稿 `plant_0254`）。
- **暗橄榄底（`#6D674E`）全量视觉质检与专项放大复核**：
  - 全量 4 角度图集：`batch9_olive_qa_part1.jpg` / `part2.jpg`；专项对比图：`batch9_keying_zoom.jpg`、`batch9_spin_zoom.jpg`、`batch9_fail_audit.jpg`。
  - **抠像保护修复（`--key-mode strict_pockets`）**：视觉确认 `pockets` 误伤白花后重切 `plant_0238`（西洋接骨木，`PASS`）、`plant_0242`（虎眼萬年青屬）、`plant_0244`（海杧果属，`PASS`）、`plant_0263`（类叶升麻属，`PASS`）；`plant_0239`、`plant_0257` 保持 `pockets`。
  - **旋向复核（排除光流误报，零误切）**：经 `f0..f10` 逐帧地标追踪，`plant_0249`（大花犀角，前景大花明确向左移→左侧面）以及 `plant_0242`、`plant_0252`、`plant_0253`、`plant_0260` 均为顺时针 **CW**，未盲目反转。
  - **自动 `FAIL` 项复核**：仅 1 棵 `plant_0256`（粉防己，`ping_pong_reversal_180`），经 `f0..f32` 全周核查，藤蔓形态连续、无跳变无裁切，系不对称藤枝光流波动所致。
  - **修复后二次验收**：`batch9_fixed_qa.jpg` 确认 4 棵 `strict_pockets` 重切结果全部完整美观。
- **受保护文件检查**：`ls -la tools/root_anchor_calibrator.py src/styles.css src/assets/plants/manifest.json` 均未改动。

### 2. 交付追踪（Delivery Trace）
- **Colab 算力与停机确认**：`kaelina` `psy-b9` 断点续跑完成 `COLAB_BATCH_DRIVER_COMPLETE batch=batch9_30 verified=30/30`；`No active sessions.`、`Usage rate: 0.00/hr`、`Active assignments: 0`，余额 `1021.42 → 999.91 CU`（本批总计耗费 **`21.51 CU`**）。
- **PVE 资产同步与统计**：已同步 `plant_0238`、`plant_0242`、`plant_0244`、`plant_0254`、`plant_0263` 共 5 个更新目录至 `Antigravity`；实测 **`PVE_METAS: 284`、`HD_440: 284`、`LEGACY_220: 0`**、`qa_counts={'PASS': 214, 'WARN': 60, 'FAIL': 10}`（总计 `284`）。
- **剩余池进度**：383 棵总池中已交付 **284** 棵 `440px` 36F 资产，**仅剩 99 棵**（正式跨过 3/4 大关！）。
