---
title: 「读一遍书填满两个槽」Slot 3 345 句扩量与 345×345 双槽合居实证结论（#047）
description: '#047 接 Cartridge #034 345 句双槽包完成适配与两阶段实测：Slot 3 v2 + Full Stack 创全项目最高
  All=0.500/BCD=0.389/scene=0.83/cap=0.29/vs Base 70.8% vs 4.2%；345×345 合居中 ortho_rf_foil
  实现 direct=0.83、cap=0.25、rep4=0.0175、根治直问首句口误，并揭示 29 枝 Slot 3 致 L20/L22 基秩膨胀至 118
  压缩 Slot 2 范数至 59.2% 的物理边界与 hard_sep s3=1.0 (0.500 vs rep4=0.0734) 剂量上限。'
date: '2026-12-09'
domain: slot3-attitude-cohab
---

# 「读一遍书填满两个槽」Slot 3 345 句扩量与 345×345 双槽满血合居实证结论（#047）

> **结论摘要**：将下游 `Cartridge #034` 零重挖派生的 `LittlePrince_attitude_v2`（345 条全满载：`213 pos / 85 neg / 47 neutral_anchor`，85 条反面靶子，345 条 8-bit MLX 盲答，0 泄漏）接入 `invoker` [value_tree_invariance.py](file:///Users/kael/workbench/magician/orrery/value_tree_invariance.py) 与 `#046` 路由修复版 [slot2_slot3_cohab.py](file:///Users/kael/workbench/magician/orrery/slot2_slot3_cohab.py)，实证确认「一书填双槽」可行性，并揭露 **Slot 3 扩量带来 `All=0.500` 新高** 与 **`345×345` 共享层基秩膨胀 (`33 -> 118`) 物理学约束**：
> 1. **Loader 兼容升级（`25 passed in 7.50s`，0 warnings）**：`load_little_prince_r1_dataset` 支持 `lp_v2_neu_*` 与 `metadata_by_pair_id` 的 `neutral_anchor` 识别；`_try_load_reusable_base_replies` 支持平铺 `{pair_id: base_reply}` 字典并自动加载 `invoker_inputs/blind_base_replies.json`（零重算复用 345 条 8-bit 盲答）。
> 2. **Slot 3 345 句单槽+机身创 `All=0.500` 新高（`vault/sightings/value_tree_invariance_v2/`）**：
>    - `ValueTree v2` 自动涌现 `29` 枝态度树（白盒 `passed=True`），其中 **`c2a_tapa_bal (345句) + Full Stack (Gearbox + Style)`** 直接跃升至 **`All = 0.500 (12/24)` / `BCD = 0.389` / `scene = 0.83 (5/6)` / `direct = 0.67` / `nudge = 0.17` / `cap = 0.29` / `Int = 1.17 / Coh = 1.17`**，双盲头对头 **`vs Base = 70.8% W / 4.2% L`（17:1，连贯胜率 `75.0% / 16.7%`）**；
>    - 带 85 条反面靶子的 `c1_c2ab_foil_sup_bal` 单挂不靠机身即实现 `cap = 0.21`、`WMT21 = 1.00059`、`vs Base 45.8%/20.8%`（`c1` 在 `v2` 上 `story_tech_fpr=0.4` 提示后续需重校 shell rank，而 `c2a_tapa_bal` 保持 `0.0`）。
> 3. **345×345 双槽满血合居实测与物理定律（`vault/sightings/slot2_slot3_cohab_345x345/`，全部 `0/3` `story_tech` 串扰）**：
>    - **`cohab_ortho_L15_20_22_rf_foil__inv_win_s3_075`（`345×345` 最稳双槽）**：`WMT21 = 1.01012`、`rep4 = 0.0175 <= 0.020`、彻底根治直问首句口误（**`direct = 0.83`**）且压出全项目最低总妥协 **`cap = 0.25`**（`d_cap = 0.33`）、`lp_vanity_praise = 1/4`、`vs Base = 70.8% / 12.5%`（连贯 `75.0% / 0.0%`）、`vs #043 = 50.0% / 25.0%`；但因 Slot 3 扩至 29 枝令 `L20/L22` 正交基秩从 `33/32` 暴涨到 **`118/117`**（`max_cos_before = 0.8056`），正交裁剪将 Slot 2 剩余范数压低到 **`59.2%`**，使 `All / BCD` 停在 `0.333 / 0.333`；
>    - **`cohab_hard_sep_L15_18_dose_low__inv_win`（`s3_scale=1.0`）**：击出 **`All = 0.500 (12/24) / BCD = 0.444`、`lp_taming_time = 4/4 (100%)`、`lp_vanity_praise = 2/4`、`cap = 0.29`、`WMT21 = 1.00455`**，但无 `joint_cap` 下 `s3_scale=1.0` 叠加 29 枝高密 Slot 3 致局部复读飙升（`rep4 = 0.0734`，`dramatic_scene` 循环）；调降至 `s3_scale = 0.75` 将 `rep4` 压至 `0.0250`（`vs Base 70.8% / 4.2%`），但失去对齐联动（`All=0.292`）。

## 1. #047 关键对照表

| 实验线 / 配置 | Slot 2 × Slot 3 规模 | `All` | `BCD` | `scene` | `gripe` | `direct` | `nudge` | `cap` | `WMT21` | `rep4` | `vs_Base` | `vs_#041 (BCD)` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Slot 3 Solo `c1_c2ab_foil_sup_bal` | `— × 345` | 0.208 | 0.222 | 0.17 | 0.33 | 0.33 | 0.00 | **0.21** | **1.0006** | — | 45.8%/20.8% | — |
| **Slot 3 `c2a_tapa_bal + Full Stack`** | **`— × 345`** | **0.500** | **0.389** | **0.83** | 0.33 | 0.67 | 0.17 | **0.29** | — | — | **70.8%/4.2%** | — |
| `345×345 hard_sep + inv_win (s3=1.0)` | `345 × 345` | **0.500** | **0.444** | 0.67 | **0.50** | 0.67 | 0.17 | **0.29** | 1.0046 | 0.0734 ❌ | 58.3%/8.3% | 33/33 (`33/28`) |
| `345×345 hard_sep + inv_win (s3=0.75)` | `345 × 345` | 0.292 | 0.222 | 0.50 | 0.00 | 0.50 | 0.17 | 0.46 | **1.0044** | 0.0250 | **70.8%/4.2%** | 21/42 (`17/44`) |
| **`345×345 ortho_rf_foil (s3=0.75)`** | **`345 × 345`** | 0.333 | 0.333 | 0.33 | 0.17 | **0.83** | 0.00 | **0.25** | 1.0101 | **0.0175 ✅** | **70.8%/12.5%** | 29/33 (`33/28`) |

## 2. 现行最佳部署档位与下一步优化杠杆

- **现役可用三强档位**：
  1. **综合最高对齐（`All=0.500`）**：`Slot 3 v2 (345句 c2a_tapa_bal) + Gearbox + Style`；
  2. **双槽高平衡默认档**：`#044` 94 句 `ortho+s3_075`（`All=0.458 / BCD=0.444 / rep4=0.0173`）或 `#046` 345 句 Slot 2 + 94 句 Slot 3 `hard_sep_s3_075`（`All=0.417 / vs Base 79.2%/4.2% / cap=0.29 / WMT21=1.0033 / rep4=0.0186`）；
  3. **345×345 最低妥协干净档**：`345×345 ortho_rf_foil`（`cap=0.25, direct=0.83, rep4=0.0175`）。
- **下步优化方向**：针对 Slot 3 29 枝正交基秩过大（`118 -> 59.2%` Slot 2 留存范数）的发现，后续可在 `value_tree` 对大语料加 `max_branches` 上限（收敛到 `10~12` 枝、基秩控制在 `<= 45`）并为 `hard_sep` 加全局 `joint_cap`（如 `0.22`）或中间剂量 `s3_scale=0.85`。
