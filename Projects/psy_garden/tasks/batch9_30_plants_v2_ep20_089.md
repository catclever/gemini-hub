---
id: batch9_30_plants_v2_ep20_089
title: 'Batch 9: 30 Plants V2 ep20 36F 440px (plant_0231–plant_0264)'
status: active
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
