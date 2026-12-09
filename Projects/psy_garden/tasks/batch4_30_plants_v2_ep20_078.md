---
id: batch4_30_plants_v2_ep20_078
title: Batch 4 批量生成 30 株 36F 植物（plant_0031–plant_0068）
status: active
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
