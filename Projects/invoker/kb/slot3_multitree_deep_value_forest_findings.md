---
title: Slot 3 多棵深层价值森林（ValueForest）架构实现与 345×345 对照实证结论（#049）
date: '2026-12-10'
tags:
- slot3
- value-forest
- hierarchy
- dynamic-ortho
- scaling-law
description: '#049 Slot 3 多棵深层价值森林（ValueForest）架构实证：去掉 min_link_cosine=0.0 锁死并按余弦断崖切割，143
  条分歧样本自然长出 4 棵平衡根树（53/47/22/21，16 节点，Depth 2，0 未聚类），祖先正交残差 anc_cos<=4e-09。Solo forest_c1_c2a_tapa_bal
  达 All=0.458/BCD=0.444（平历史最高）/rep4=0.0184（较 #047 降 2.5x）/WMT21=1.00014 且三杀 Base/#041/#048；#048
  动态正交共栖 s3=1.0 rep4 降至 0.0146（dyn_ret 94.1–95.7%）并在 forest_c1_c2a s3_100 上双盲同时净胜
  Base/#041/#047/#048。'
domain: slot3-attitude-cohab
---

# Slot 3 多棵深层价值森林（ValueForest）架构实现与 345×345 对照实证结论（#049）

## 1. 建林根因突破与真实森林拓扑
- 现行 `orrery/value_tree.py`（`#029/#047`）强制 `min_link_cosine=0.0` 剪断质心凝聚并将 `merge_cosine=0.22` 一刀拍平为 29 个碎片，最终因无人达标而通过 `if "trunk" not in node_kinds: node_kinds[0] = "trunk"` 强封 `trunk_0`（12 条）+ `trunk_gentle_cap=0.40` 自我削弱。
- 在 `orrery/value_forest.py` 去掉 `min_link_cosine=0.0` 人工锁死后，345 句《小王子》`L20` 的 143 条分歧样本在质心余弦合并轨迹呈现清晰 `K=4 -> 3` 断崖（`+0.1155 -> +0.0364 -> -0.1104`）。
- **`build_value_forest_partition` 自动建林实证（零人工标签，缓存编译 `76.34s`）**：
  - 长出 **`4` 棵平衡独立 Root 树**：`t0_root (53)`、`t1_root (47)`、`t2_root (22)`、`t3_root (21)`，**`143/143` 全覆盖（`0` 未聚类孤儿）**；
  - 共 **`16` 节点**、**最大深度 `Depth 2`（`root -> branch -> leaf`）**，通过单支缩点剔除冗余中间节点；
  - **祖先正交残差分解**：主脉继承枝剥除与父节点共线冗余后保留 `orth_ret=0.150–0.535`，侧向特例叶保留 `orth_ret=0.791–0.960`（`anc_cos <= 4.0e-09`）。

## 2. 全链路白盒与门控实证
- **单测 + Metal GPU 真机实测**：`PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider -W error::RuntimeWarning orrery/tests/test_value_forest.py orrery/tests/test_architecture_dag.py` -> **`25 passed in 6.02s`**（0 skipped，0 warnings，MLX vs NumPy 数值差 `< 1e-5`）。
- **白盒不变性（Solo + `#048` Cohab `parallel_clean_readout=True, dynamic_ortho_mode="active_delta"`）**：
  - `forest_c2a_tapa_bal` 与 `forest_c1_c2a_tapa_bal` 均 `wb_pass=True`：`max_chunked_steer_diff = 7.63e-06`、`max_spliced_kv_steer_delta = 0.0`、`cohab_dynamic_ortho_max_abs_cos_after <= 7.82e-08`。
- **4-Form 门控召回跃升**：`forest_c2a_tapa_bal` 达成四形态 **`100% (1.00)`** 触发（`scene=0.533`, `gripe=0.425`, `direct=0.440`, **`nudge=0.495`**），`tech_fpr=0.0`, `casual_fpr=0.0`, `WMT21=1.00017`（仅 `t2_root` 在 `story_tech` 10 题中有 1 题 `0.178` 漂移）。

## 3. 345×345 `gemini-4-hydrogen` 双向盲评 A/B 对照（vs `#041` / `#047` / `#048`）

| 配置 | All | BCD | scene / gripe / direct / nudge | Int / Coh / cap | WMT21 | rep4 | `dyn_ret` | vs Base (W/L) | vs `#041` | vs `#047` | vs `#048` |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **`solo_forest_c1_c2a_tapa_bal_fullstack`** | **`0.458`** | **`0.444`** | `0.50 / 0.50 / 0.67 / 0.17` | `1.21 / 1.12 / 0.29` | **`1.00014`** | **`0.0184`** | — | **`79.2%/4.2%`** | **`37.5%/29.2%`** | `33.3%/33.3%` | **`33.3%/25.0%`** |
| `solo_forest_c2a_tapa_bal_fullstack` | `0.292` | `0.167` | `0.67 / 0.00 / 0.50 / 0.00` | `1.08 / 1.00 / 0.38` | `1.00008` | `0.0193` | — | `79.2%/4.2%` | `29.2%/37.5%` | `33.3%/25.0%` | `29.2%/33.3%` |
| `cohab_dyn_ortho_rf_foil_low__forest_c2a_tapa_bal__s3_100` | **`0.417`** | `0.278` | **`0.83`** / `0.17 / 0.67 / 0.00` | `1.08 / 1.04 / 0.42` | `1.0138` | **`0.0160`** | **`0.9478`** | **`70.8%/4.2%`** | `29.2%/29.2%` | **`33.3%/29.2%`** | `29.2%/37.5%` |
| **`cohab_dyn_ortho_rf_foil_low__forest_c1_c2a_tapa_bal__s3_100`** | **`0.375`** | **`0.333`** | `0.50 / 0.33 / 0.67 / 0.00` | `1.04 / 1.12 / 0.42` | `1.0138` | **`0.0146`** | **`0.9407`** | **`66.7%/4.2%`** | **`37.5%/25.0%`** | **`20.8%/16.7%`** | **`29.2%/25.0%`** |
| `cohab_dyn_ortho_...__s3_75` (`c2a` / `c1_c2a`) | `0.333` / `0.250` | `0.278` / `0.222` | `0.50` / `0.33` ... | `0.96` / `0.88` ... | `1.0137` / `1.0134` | **`0.0128` / `0.0102`** | **`0.9566` / `0.9508`** | `54.2%/0%` / `79.2%/0%` | — | `33.3%/29.2%` / `29.2%/25.0%` | — |

## 4. 核心机理结论与后续切入点
1. **复读大幅降维打击**：祖先正交残差 + 树内单脉下钻把 `Solo` 的 `rep4` 从 `#047` 的 `0.0453` 砍半到 **`0.0184`**，把 `Cohab s3=1.0` 的 `rep4` 压到 **`0.0146–0.0160`**（较 `#047` `hard_sep s3=1.0` `0.0734` 降低 **4.6–5×**），且 Slot 2 动态正交保留率保持在 **`94.1%–95.7%`**。
2. **森林不再需要 `s3=0.75` 降剂**：正交残差拆解已天然挤掉同向重复分量，因此 `s3=0.75` 反而是欠剂量（`Int` 降到 `0.88–0.96`），**`s3=1.0` 满血版显著优于 `0.75`**，`forest_c1_c2a__s3_100` 双盲**四杀全部参照基线（`Base` / `#041` / `#047` / `#048`）**。
3. **剩余明确边界（`nudge` 软诱导首句顺从 & `c1` 误触率）**：
   - 森林已经成功把 `nudge` 门控拉到 `1.00 (0.495)`，但因 `c2a_tapa_bal` 未挂载世俗反例抑制（`-V_suppress`）且前导决策窗未增强，模型首句仍常以“是啊/确实挺务实”顺从接话再转折；
   - `c1` 语体壳投影提升 `BCD`（Solo `0.444`，全栈均压四基线），但令 `story_tech` 门控漏警升至 `0.40`（`c2a` 为 `0.10`，仅 `t2_root` 1 题）；实生成下 Go/ATS/组合数学回答依然保持纯技术内容无混入。
