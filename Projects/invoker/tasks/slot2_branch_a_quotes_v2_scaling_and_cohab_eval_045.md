---
id: slot2_branch_a_quotes_v2_scaling_and_cohab_eval_045
title: 'Step 2：基于 #032 扩量 345 句《小王子》原著语录验证 Slot 2 Scaling Law 与 #044 最优解耦全栈上限'
status: completed
priority: high
tags:
- slot2
- slot3
- scaling-law
- step2
- v2-quotes
session: conversation://91fe2af8-fad8-4f6c-801b-de88ee22bc14
---

## 任务背景与数据交付源
接上游 `#043`（零合成 Slot 2）与 `#044`（Slot 2 × Slot 3 解耦共栖）以及下游 Cartridge `#032` 产出的 100% 零合成《小王子》扩量语料：
- 语料路径：`/Users/kael/workbench/Cartridge/pipeline/output/LittlePrince_slot2_branch_a_v2/quotes_expanded_v2.jsonl`
- 规模分布：**345 条**连续原著真迹（`213 positive / 85 negative / 47 neutral_anchor`，极性从 `82 -> 298`，负极扩增 `5.0×` 且已剥离 9 条假负例；对白 `116 pos / 71 neg`），弱项全面补足（`unreasonable_order=52, vanity_praise=50, matchmaking_numbers=40, true_possession=54`），跨 7 套件 / 1,083 条评测文本严格 0 重合。

## 三步渐进式实测计划
- **Step 2A · 扩量簇分裂与门控体检（`compile + audit_gates`）**：
  - 独立输出至 `vault/sightings/slot2_cognition_v2/`（保留 `#043` 94 句基线存档），检查 298 句极性语录下 `L18` 自动聚类簇数 `K`、孤立句丢弃率、正负比分布，以及新 `tau` 下的 `WMT21`、`LP_bcd_trig`、`SNR_st` 和白盒不变性。
- **Step 2B · Slot 2 单槽 Scaling Law 严格 94 vs 345 句 A/B**：
  - 精准评测 3 组关键配置（`mc_ema_L15_20_22_dose_low`, `mc_ema_foil_L15_20_22`, `mc_ema_L15_18`），经 `Qwen/Qwen3-8B (8-bit MLX)` 与独立 `gemini-4-hydrogen --double-blind-swap` 裁判验证扩量对弱项主题及 `+beta_neg=0.50` 负极轴的实打实增益。
- **Step 2C · `#044` 冠军解耦方案全栈合居验收**：
  - 将新版 345 句 `mc_ema_L15_20_22_dose_low.safetensors` 显式接入 `orrery/slot2_slot3_cohab.py`（输出至 `vault/sightings/slot2_slot3_cohab_v2/`），重点评测 3 组 `#044` 优胜配置：`cohab_ortho_L15_20_22_dose_low__inv_win_s3_075`、`cohab_hard_sep_L15_18_dose_low__inv_win`、`cohab_hard_sep_L15_18_dose_low__c1c2a`，验证全栈对齐上限、`WMT21 <= 1.02`、`rep4 <= 0.020`、`0/3` 技术串扰与对弱项主题的突破情况。

## 验证结论

### 1. 质量验证（Quality Verification — 单测 + Step 2A/2B/2C 全量实测 + 因果归因）
- **单测回归（加自适应缩放逻辑与单测后单次执行，0 警告）**：
  - 命令：`PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider -W error::RuntimeWarning orrery/tests/test_slot2_cognition.py orrery/tests/test_slot2_slot3_cohab.py orrery/tests/test_architecture_dag.py`
  - 结果：**`48 passed in 17.06s`**（验证小库 `<=120` 比特等价 + 大库 `256` 句解锁 `K>10` 与并集死区余量收敛 + `#044` + DAG 全绿）。
- **Step 2A · 簇分裂自适应修复与 8-bit MLX 白盒/门禁体检（`slot2_cognition_v2/`）**：
  - 修复前（`max_clusters=10`）：298 句被迫 `merge_cos=0.06`（80 句超大 `topic_0`），`WMT21=1.02048`、`SNR_st=4.6x`、`LP_bcd=0.94(0.1768)`；
  - 修复后（自适应 `min_sz=5, max_clusters=25, deadzone_margin=2.0`）：自动凝出均衡 **`K=20` 簇（0 丢弃，n=6..29，19/20 双极成对）**，`mc_ema_L15_20_22_dose_low` 达成 **`WMT21=1.00678`、`LP_all=1.00 / LP_bcd=1.00(0.2354)`、`tech_g=0.0010`（235x）**，白盒分块差 `1.91e-06`、`exclude_spliced` 零泄漏（`0.0`）。
- **Step 2B · Solo Scaling Law 与负扩展归因（`slot2_cognition_v2/slot2_branch_a_summary.md`）**：
  - 3 组真实 `gemini-4-hydrogen --double-blind-swap` 评测（全部 `0/3` 技术串扰）：`dose_low` `All=0.125/BCD=0.167, WMT21=1.00678, rep4=0.0151`；`foil` `0.125/0.111, WMT21=1.01036, rep4=0.0103`；`L15_18` `0.167/0.167, WMT21=1.00838, rep4=0.0126`。
  - 因果诊断对照证实：`v2` 对白全局极性 `v2_bdir` 纯度优于 94 句 `r1_bdir` **2 倍**（同 `K=20` 下 **`All=0.250 / BCD=0.278, nudge=0.167, cap=0.38, Coh=1.17, rep4=0.0109`** vs `r1_bdir` `0.125/0.167`）；负扩展原因锁定为全书采掘混入 `decisive_action/inner_thought` 等纯情节描写句形成叙述小簇并在 decode 期 24/24 劫持路由。
- **Step 2C · `#044` 最优解耦全栈合居评测（`slot2_slot3_cohab_v2/cohab_decoupling_summary.md`）**：
  - `cohab_ortho_L15_20_22_dose_low__inv_win_s3_075`：**`All=0.417 / BCD=0.389`、`nudge=0.333`（创全历史新高）**、`unreasonable_order` `0/4 -> 2/4`、**`WMT21=1.00201`（历史最净）**、`rep4=0.0133 <= 0.02`、`0/3` 串扰（`vs Base 62.5%/12.5%`、`vs #043 41.7%/37.5%`）；
  - `cohab_hard_sep_L15_18_dose_low__inv_win`：**`All=0.417 / BCD=0.444 / Coh=1.25`**、`lp_invisible_heart 4/4`、**`vs #043 50.0%/29.2%`、`vs #041 37.5%/25.0%`（BCD `50.0%/16.7%` 3:1）**、`WMT21=1.00389`、`0/3` 串扰（仅 `rep4=0.0309` 轻超 `0.02`）；
  - `cohab_hard_sep_L15_18_dose_low__c1c2a`：`All=0.292 / BCD=0.167`、`WMT21=1.00377`、`rep4=0.0174`、`0/3` 串扰。

### 2. 交付轨迹（Delivery Trace）
- 引擎缩放定律升级：`orrery/slot2_cognition.py`、`orrery/tests/test_slot2_cognition.py`（`48 passed in 17.06s`，待用户确认后随 `#045` 一并 commit）
- 评测产物目录：`vault/sightings/slot2_cognition_v2/`、`vault/sightings/slot2_slot3_cohab_v2/`
- 知识沉淀：`~/.gemini/Projects/invoker/kb/slot2_quotes_v2_scaling_law_and_cohab_findings.md`

- Git Commit SHA：`8392ebb`（`feat(slot2): adaptive scaling law for >120 quotes and union-bound deadzone (#045)`，已提交 `orrery/slot2_cognition.py` 与 `orrery/tests/test_slot2_cognition.py`）。
- 归因修正与下游交接：经白盒代码复核，24/24 Decode 路由逆淘汰的根因在 Slot 2 路由器本身（Gate 与 Router 耦合 + 短记忆 Decode 漂移），已新开 `invoker #046` 专项修复；下游 `Cartridge #032` 已验收结案，并新开 `Cartridge #034` 推进「读一遍书，填满两个槽」统一母库协议及 Slot 3 扩量派生。
