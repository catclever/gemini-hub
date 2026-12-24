---
title: 离线静态全量并集正交截肢 Slot 2 范数至 59.2% (#047/#048)
description: '29 枝 Slot 3 全量离线静态正交令 L20/L22 基秩膨胀至 118 维并将 Slot 2 范数永久截肢至 59.24%；须改用
  #048 运行时 1D active_delta 动态按需正交（93.7% 保留，#047/#048）。'
date: '2026-12-24'
---

## 试图解决什么问题
在 `Slot 2 × Slot 3` 共享层（`L20/L22`）合居中，消除 `Slot 2`（Cognition）残差注入对 `Slot 3`（ValueTree）门控与立场的干扰。

## 失败的方案是什么
使用 `#044` 离线静态全量正交（`extract_slot3_layer_basis` + `orthogonalize_slot2_bank_against_slot3`），把 Slot 3 所有分枝的 `V_steer`、`V_suppress` 与 `Tap A` 合并成静态正交基，永久投影剔除 Slot 2 中对应分量。

## 为什么失败
当 `#047` Slot 3（`ValueTree v2`）扩量至 `29` 枝后，把含 `27` 个休眠分枝在内的全量并集静态正交，使 `L20/L22` 基秩膨胀至 **`118` 维**，导致 Slot 2 有效范数被永久截肢至 **`59.24%`**，迫使后续不得不人工抬高剂量补偿（恢复范数后会过热：`WMT21=1.0214`, `rep4=0.0289`）。

## 绝对不要做什么
- 严禁在多分支 Slot 3（`ValueTree` / `ValueForest`）与 Slot 2 合居时继续使用离线静态全量并集正交；
- 必须改用 `#048` **同层并行干净读出 + 运行时逐 token 1D `active_delta` 动态按需正交**（休眠位置 `100%` 保留原始范数，活跃位置仅投影掉当前单一实际注入方向 `u3 = d3 / ||d3||`，平均保留范数恢复至 **`93.7%`**、`cos_after = 1.74e-07`）。

> 来源卡片：`dual_slot_345x345_one_pass_book_findings.md`（`#047`）、`slot2_slot3_parallel_dynamic_active_ortho_findings.md`（`#048`）
