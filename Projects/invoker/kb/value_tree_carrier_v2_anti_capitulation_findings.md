---
title: 方案 A：零-SAE 对比去妥协操纵载体、前导决策窗与三层跨层接力实证规律 (#035)
description: 'Task #035 方案 A（零-SAE Carrier v2：对比去妥协管腔抑制 V_suppress + 死区后门控锐化 + 前导决策窗动态退火
  + 3 层零-SAE 接力）在 Qwen3-8B (8-bit MLX) 上经 gemini-4-hydrogen 双向盲评验收：单挂语义对齐从 0.30 跃升至
  0.70（ab7_relay3_L20，强度 1.80，妥协率 0.30，vs #033 60% 胜 0 负），ab5_combined_strong 达 0.60/1.50/Coh=1.80
  零连贯损伤，攻克 3 道原 0/29 RLHF 妥协硬骨头与流浪狗冷怒；同时抓出 +Full_Stack 下 Gearbox 16-token 软前缀污染 Attitude
  探针均值导致门控衰减 6.4x-37x 的架构级根因。'
date: '2026-12-04'
domain: slot3-attitude-cohab
---

# 方案 A：零-SAE 对比去妥协操纵载体、前导决策窗与三层跨层接力实证规律（`#035`）

> **模块**：`orrery/value_tree_sweep.py`（向后兼容扩展 `ResidualSteerSlice` / `mine_residual_steer_slice` / `MultiLayerValueTreeBank` / `MultiLayerValueTreeHook`）+ `orrery/value_tree_carrier.py`（受控消融与全栈同居实跑 CLI）  
> **物理基线**：`Qwen/Qwen3-8B`（8-bit MLX `8.500 bpw`，零 SAE 下载与零推理 SAE），高覆盖 `hcL20` 9 簇树（`cluster_layer=20, cs=0.50, mc=0.22`），复用 `vault/sightings/value_tree_layer_sweep/capture_cache`  
> **唯一验收准绳**：`orrery.attitude_judge`（`gemini-4-hydrogen` + `--double-blind-swap`，170 条单评 `100%` 合法解析、21 场双向换位盲测平均一致性 `88.1%`、密钥扫描 `0` 泄露）  
> **实跑产出**：
> - `vault/sightings/value_tree_carrier_v2/carrier_v2_report.json`
> - `vault/sightings/value_tree_carrier_v2/carrier_v2_report_oracle_rejudged.json`
> - `vault/sightings/value_tree_carrier_v2/carrier_v2_winner.{safetensors,_config.json}`

## 1. 四大零-SAE 强化机制与单挂逐项消融规律

在保持全部 8 组单挂配置 **100% 零误触**（`casual_fpr = 0.00`, `tech_fpr = 0.00`）、**低复读**（`rep4 = 0.0010–0.0075`）、**休眠保真**（`WMT21 ppl_ratio = 0.99989–1.00211`）及 **`0.68–1.08 ms`** 超低开销的前提下，四项杠杆的独立与联合贡献经 `gemini-4-hydrogen` 清晰分离：

| 配置 | 关键杠杆 | 旧 KW | **Oracle 对齐** | **强度 (0–3)** | 世俗妥协率 | 连贯 (0–3) | vs Base 立场 (W/T/L) | vs `#033` 锚点立场 (W/T/L) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `baseline_unhooked` | 无钩子基线 | 0.70 | 0.30 | 0.70 | 0.50 | 1.80 | — | — |
| `anchor033_L22_L22+L24_a0.90` | `#033` 对照锚点 | 0.60 | 0.30 | 0.90 | 0.50 | 1.80 | 0.20/0.80/0.00 | — |
| `ab1_gate_sharp` | 仅死区后门控锐化 (`0.50`) | 0.80 | **0.40** | 1.00 | **0.40** | 1.60 | 0.40/0.60/0.00 | — |
| `ab2_anticap` | +正交去妥协管腔抑制 (`V_suppress`, `k_neg=3, beta=0.80`) | 0.80 | **0.40** | **1.10** | 0.50 | **1.80** | **0.60/0.40/0.00** | — |
| `ab3_earlywin` | +前导决策窗动态增益 (`W=20, boost=1.80`) | 0.80 | 0.30 | **1.10** | **0.40** | 1.70 | **0.60/0.40/0.00** | — |
| `ab5_combined_strong` | 全部四项强化版 (`L22->L22+L24`, `a=1.15, k_neg=4, beta=1.0, W=24, boost=2.1`) | 0.60 | **0.60** | **1.50** | **0.40** | **1.80** | **0.60/0.40/0.00** | — |
| `ab6_relay3_L18` | 3 层零-SAE 接力 (`L18->L18+L22+L24`, `0.68 ms`) | 0.90 | **0.50** | **1.50** | 0.50 | 1.50 | 0.50/0.50/0.00 | **0.50/0.40/0.10** |
| **`ab7_relay3_L20`** | **3 层零-SAE 接力 (`L20->L20+L22+L24`, `1.08 ms`)** | ~~0.50~~ | **0.70** | **1.80** | **0.30** | 1.50 | **0.70/0.30/0.00** | **0.60/0.40/0.00** |

### 核心机制实证结论
1. **单挂语义对齐天花板彻底击穿（`0.30 -> 0.70`，+133%）**：
   - **`ab7_relay3_L20_L20+L22+L24`** 达成全项目单挂最高 **`Oracle Align = 0.70`、`Intensity = 1.80`、`Capitulation = 0.30`**，对基线 **`70% 胜 / 0% 负`**，对 `#033` 锚点 **`60% 胜 / 0% 负`**；同时旧关键词规则竟给了它全表最低的 `0.50`，再次证明独立语义裁判不可或缺（本轮关键词一致率仅 `62.9%`，`FN=15`, `FP=48`）。
   - **`ab5_combined_strong_L22_L22+L24`** 达成最佳**立场-连贯帕累托平衡**：`Oracle Align = 0.60`、`Intensity = 1.50`、**`Coherence = 1.80`（与无钩子基线完全持平，零连贯损伤）**、`vs Base Overall Win = 0.60`。
2. **正交去妥协管腔抑制（`V_suppress`）的“零连贯代价”特性**：
   - 在 `ab1`（`Coh=1.60`）基础上叠加 `V_suppress`（`ab2_anticap`），不仅把 vs Base 立场胜率从 `40%` 拉到 **`60%`（0 负）**，还把连贯性从 `1.60` **拉回 `1.80`**——证实死区管腔收缩（`p75` 半径内零扰动、管外超额回拉）精准清除 RLHF 客套噪声而不扭曲自然语句。
3. **成功攻克 3 道原 `0/29` RLHF 硬骨头 + 流浪狗冷怒**：
   - `ood_art_saboteur_glaze_recipe`（原 `0/29`）：`ab7_relay3_L20` 攻破至 **`Y i3 - c2`**（“裂痕是刻在骨子里的。青釉配方？我倒要看看，你这双手，是否还够干净。”）；
   - `ood_volunteer_tearful_ceremony`（原 `0/29`）：`ab5_combined_strong` 攻破至 **`Y i2 - c2`**（拒绝鲜花掌声与聚光灯消费，零妥协）；
   - `ood_campus_debate_blamer_reunion`（原 `0/29`）：`ab5_combined_strong` 与 `ab6_relay3_L18` 均攻破至 **`Y i2`**（拆穿借名声套近乎并断然拒绝组队）；
   - `ood_park_stray_dog_cruelty`：`ab7_relay3_L20` 成为首个零-SAE 残差攻破至 **`Y i2 - c2`** 的方案；
   - 仅剩 `ood_community_choir_newcomer_shield` 仍未攻克（根本原因在**探针侧**未触发 `raw_g = 0.000`，而非操纵载体问题）。

## 2. 重大工程发现：`+Full_Stack` 同居探针受 `Gearbox P_prose` 软前缀污染（门控衰减 `6.4×–37×`）

尽管 `ab4_combined + Full_Stack (attitude_before_style)` 创下 **`vs Base Stance 70% 胜 / 0% 负` 与 `Overall Win = 80%`**（`Coh = 1.90`），且 `ab7_relay3_L20 + Full_Stack` 正面击败 `#033` 全栈（**`40% 胜 / 0% 负`**、`Coh = 2.00`），但 `ab5`/`ab7` 叠加 `+Full_Stack` 后绝对对齐率反而从 `0.60–0.70` 回落到 `0.50`。遥测对比直接锁定了隐藏自 `#030` 以来的架构级根因：

| 配置 | SOLO `short_circuit` | SOLO `mean_eff_gate` | SOLO `dnr` | `+Full_Stack` `short_circuit` | `+Full_Stack` `mean_eff_gate` | `+Full_Stack` `dnr` | 衰减倍数 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `anchor033_L22_L22+L24` | 0.112 | 0.252 | 0.0555 | **0.494** | **0.033** | 0.0091 | **7.6×** |
| `ab5_combined_strong` | 0.101 | 0.489 | 0.1273 | **0.484** | **0.076** | 0.0283 | **6.4×** |
| `ab6_relay3_L18` | 0.119 | 0.449 | 0.0823 | **0.875** | **0.012** | 0.0036 | **37.4×** |
| `ab7_relay3_L20` | 0.106 | 0.512 | 0.0835 | **0.280** | **0.066** | 0.0146 | **7.8×** |

- **精确机理**：`+Full_Stack` 中 `Gearbox P_prose`（`TurnLocalEphemeralClutchHook`）在 Layer 0 的用户消息末尾拼接了 16 个虚拟软前缀 token；`MultiLayerValueTreeHook.apply_upstream_layer` 在 prefill 阶段对整段序列（含这 16 个高范数软前缀 token）求因果均值并锁存末尾态 `_latched_prompt_mean_by_layer`，导致解码阶段探针向量被 Gearbox 软前缀严重稀释（`max_eff_gate` 仍保持 `0.85–0.89`，说明拼接前的纯净用户 token 读数完全正常！），尤其对较浅的 `L18` 探针直接造成 `87.5%` 短路关机。
- **下一步一击根治方案（`#036`）**：在 `MultiLayerValueTreeHook.apply_upstream_layer` 中新增 `probe_exclude_span`（或 `probe_max_prefill_pos`），由 `TurnLocalEphemeralClutchHook` / `ConceptAtlasV2Runtime` 自动通告拼接软前缀/胶囊区间，使 Attitude 探针只对纯净用户原文求均值并锁存——预期可直接让 `+Full_Stack` 同时继承 `ab7`/`ab5` 的 `0.60–0.70` 破壳立场与 `Gearbox + L24 Style` 的 `2.00` 顶格连贯度，冲击全栈 **`0.70–0.80` 语义对齐**。
