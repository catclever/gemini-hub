---
id: batch7_30_plants_v2_ep20_083
title: Batch 7 批量生成 30 株 36F 植物（plant_0152–plant_0192）
status: backlog
priority: high
tags:
- video36
- batch7
- colab
session: null
---

# Batch 7 批量生成 30 株 36F 植物（plant_0152–plant_0192）

## 任务目标与背景
使用 V2 ep20 显存常驻 Colab 流水线（kaelina + PVE Watchdog + 暗橄榄绿 QA 复核）批量生成 Batch 7 共 30 株 36F 植物（plant_0152–plant_0192），使 36F 高清资产库从 194 提升至 224 株。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 暂停交接说明
- 因 PVE 侧出网访问 `colab.research.google.com` 出现 `TLS connect error: error:0A000126:SSL routines::unexpected eof while reading`，Batch 7 未能申请到 GPU、推理尚未开始（`0/30`，未占用任何 Colab 算力与计费）。
- 已按公主指令终止 PVE 常驻驱动（`NO_DRIVER`），并保留已就绪的本地 Gate 1 质检（`25 PASS / 5 WARN / 0 FAIL`）、[batch7_30_bundle.tar.gz](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/batch7_30_bundle.tar.gz) 及 PVE `/root/colab_staging/batch7_30_run/`。待 PVE 出网 TLS 恢复且刷新 `kaelina` OAuth（如有需要）后可直接发车。
