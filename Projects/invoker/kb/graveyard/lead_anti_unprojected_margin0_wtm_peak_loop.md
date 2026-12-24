---
title: ValueForest 过激门限 (margin=0/WTM-peak) 倒 U 复读墙与 RLHF 附和正交上限 (#050 v2/#053)
description: 未投影 c2a 用 margin=0.0+gamma>=1.35 (#050 v2) 或 max_active_trees=2 开 WTM-peak
  (#053) 均撞爆倒 U 复读墙 (rep4 0.04–0.11/0.79)；且故事源 V_anti 无法靠加增益击穿通用 RLHF 附和反射。
date: '2026-12-24'
---

## 试图解决什么问题
在 `Slot 3 ValueForest` 上提升 `gentle_compromise_nudge` 与两难困境下的反妥协触发强度（恢复 `eff_gate`、击穿 RLHF 附和反射）。

## 失败的方案是什么
1. **`#050 v2` 未投影 `c2a` 路径**：将 `margin` 压到 `0.0`（`margin_quantile <= 0.50`）同时把前导增益拉到 `gamma_lead >= 1.35`；
2. **`#053` 默认盲切 `winner_take_most_peak`（`max_active_trees=2`）**：去掉 `sum(exp_w)` 归一化试图拉高 `eff_gate`；
3. **继续放大故事挖出的 `V_anti` 增益**来强行击穿通用 RLHF 反问附和反射（“……吧？”→“是的”）。

## 为什么失败
1. **未投影 `c2a` 倒 U 复读墙**：`margin=0.0, gamma=1.35` 在 `69/69` decode 步全部点火（`max_excess=32.1`），单题触发死循环（`lp_unreasonable_order__casual_gripe` `rep4=0.790`），将均值 `rep4` 拉爆至 `0.0559`（Solo）/ `0.0533`（Cohab），`All` 跌回 `0.292`；
2. **`WTM-peak` 撞爆硬帽**：两树权重和 `≈ 1.8–2.0` 撞爆 `early_max_delta_ratio=0.320` 硬帽（`cap=40–149`），在全部 `6` 组 `wtm_peak`（含降剂 `s055`）上均触发复读墙（`rep4=0.0402–0.1094`）和单句坍缩；
3. **方向正交天花板**：故事/对白挖出的 `V_anti` 与 `Qwen3-8B` 通用第二人称反问附和反射近正交，即便顶满 `0.320` 上限，`dilemma_08` 仍附和世俗包装话术。

## 绝对不要做什么
- 严禁在未做语体壳投影的 `c2a` 路径上同时使用 `margin_quantile <= 0.50` 与 `gamma_lead >= 1.35`（保持正死区 `margin_quantile >= 0.60`, `gamma_lead ~ 0.85–1.00`）；
- 严禁在 `max_active_trees=2` 时将 `ValueForest` 默认 `cross_tree_mode` 盲切为 `"winner_take_most_peak"`（默认维持 `"winner_take_most"`）；
- 严禁靠无限拉高故事源 `V_anti` 增益去硬扛 RLHF 反问附和反射（须另建去角色通用的 Anti-Sycophancy / Rhetorical-Pushback 轴）。

> 来源卡片：`slot3_lead_anti_token0_v2_and_sycophancy_boundary.md`（`#050 v2`）、`value_forest_wtm_peak_and_eff_gate_findings.md`（`#053`）
