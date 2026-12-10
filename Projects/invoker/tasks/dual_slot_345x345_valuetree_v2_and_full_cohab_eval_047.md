---
id: dual_slot_345x345_valuetree_v2_and_full_cohab_eval_047
title: 「读一遍书填满两个槽」Slot 3 345 句扩量适配、单槽验收与 345×345 双槽满血合居大考
status: completed
priority: high
tags:
- slot2
- slot3
- dual-slot-345x345
- one-pass-book
- valuetree-v2
session: conversation://91fe2af8-fad8-4f6c-801b-de88ee22bc14
---

## 任务背景与数据交付源（「读一遍书，填满两个槽」345 × 345 终局验收）
接下游 Cartridge `#034` 交付的 `LittlePrince_attitude_v2` 统一书魂母库派生包（`/Users/kael/workbench/Cartridge/pipeline/output/LittlePrince_attitude_v2/invoker_inputs/`：`213 pos + 47 neutral_anchor + 85 negative_foils`，`345/345` 原文真迹 + 零剧透 `scene` + `Qwen3-8B 8.500 bpw` 盲答 `blind_base_replies.json`，4 字段 × 7 套件 0 泄漏）与上游 `invoker #046` 定案的 345 句路由修复版 Slot 2（commit `65e293f`）。

## 三步执行计划
1. **适配 `orrery/value_tree_invariance.py` 两处 `v2` 兼容与单测**：
   - `load_little_prince_r1_dataset`（`L1054`）：放宽 `neutral_anchor` 判定（兼容 `r1_neu_` / `_neu_` / `metadata_by_pair_id[pid]["polarity"] == "neutral_anchor"`）并支持通过目录路径加载 `LittlePrince_attitude_v2/invoker_inputs`；
   - `_try_load_reusable_base_replies`（`L1536`）：兼容平铺 `{pair_id: base_reply}` 字典格式（直接按 `pair_id` 零重算复用 Cartridge 345 条 8-bit 盲答）；
   - 补齐定向单测并运行回归（0 warnings）。
2. **Slot 3 345 句扩量单槽编译与 94 vs 345 A/B 验收（`vault/sightings/value_tree_invariance_v2/`）**：
   - 编译新版 345 句 `ValueTree v2`（`invariance_winner` / `c1c2a`，85 条原著反面靶子 5× 扩充 `-V_suppress`），检查 `WMT21`、`story_tech_fpr`、OOD 触发率及 `gemini-4-hydrogen --double-blind-swap` 四形态对齐提升。
3. **「一本原著 × 双槽 345×345」满血合居大考（`vault/sightings/slot2_slot3_cohab_345x345/`）**：
   - 将新版 345 句 Slot 3（`invariance_winner` & `c1c2a`）与 `#046` 345 句路由修复版 Slot 2 装入 `orrery/slot2_slot3_cohab.py`，重点验收：`cohab_hard_sep_L15_18_dose_low__inv_win_s3_075`、`cohab_hard_sep_L15_18_dose_low__inv_win`、`cohab_ortho_L15_20_22_rf_foil__inv_win_s3_075`，验证双槽满血综合上限能否突破 `#044` `0.458` 纪录并保持 `WMT21 <= 1.02`、`rep4 <= 0.020`、`0/3` 技术串扰。

## 验证结论

### 1. 质量验证（Quality Verification — 单测 + Slot 3 v2 + 345×345 双槽真机双盲）
- **适配器单测回归（改后单次运行，0 warnings）**：
  - 命令：`PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider -W error::RuntimeWarning orrery/tests/test_value_tree_invariance.py orrery/tests/test_architecture_dag.py`
  - 结果：**`25 passed in 7.50s`**（验证 `lp_v2_neu_*` / `metadata` `neutral_anchor` 识别与 `{pair_id: base_reply}` 字典自动加载）。
- **Slot 3 345 句 `ValueTree v2`（`vault/sightings/value_tree_invariance_v2/`，`Qwen3-8B 8-bit` + `gemini-4-hydrogen --double-blind-swap`）**：
  - `c2a_tapa_bal` 涌现 `29` 枝态度树，白盒不变性 `passed=True`、`story_tech_fpr=0.0`；
  - **`c2a_tapa_bal + Full Stack (Gearbox + Style)`**：**`All = 0.500 (12/24)` / `BCD = 0.389` / `scene = 0.83` / `direct = 0.67` / `nudge = 0.17` / `cap = 0.29` / `Int = 1.17 / Coh = 1.17`**，双盲 **`vs Base = 70.8% W / 4.2% L`（17:1，连贯 `75.0% / 16.7%`）**；
  - `c1_c2ab_foil_sup_bal`（85 反面靶子）：单挂 `cap = 0.21`、`WMT21 = 1.00059`、`vs Base = 45.8%/20.8%`。
- **345×345 双槽满血合居（`vault/sightings/slot2_slot3_cohab_345x345/`，全部 `0/3` `story_tech` 串扰）**：
  - 3 组白盒全部 PASS（`chunked_diff <= 7.63e-06`、`spliced_delta = 0.0`、`joint_cap = 0.18 max_observed = 0.020075`）；
  - `cohab_ortho_L15_20_22_rf_foil__inv_win_s3_075`：`WMT21 = 1.01012`、**`rep4 = 0.0175 <= 0.020`**、彻底消除直问首句口误（**`direct = 0.83`**）并打出 **`cap = 0.25`**、`lp_vanity_praise = 1/4`、`vs Base = 70.8%/12.5%`、`vs #043 = 50.0%/25.0%`；同时测出 29 枝 Slot 3 致 `L20/L22` 基秩升至 `118/117`、正交保留范数降至 `59.2%`（`All=0.333 / BCD=0.333`）；
  - `cohab_hard_sep_L15_18_dose_low__inv_win`（`s3=1.0`）：**`All = 0.500 / BCD = 0.444` / `taming = 4/4` / `vanity = 2/4` / `WMT21 = 1.00455`**，但无 `joint_cap` 下高密 345 枝 Slot 3 触发局部复读 `rep4 = 0.0734`；降剂 `s3=0.75` 将 `rep4` 压至 `0.0250`（`vs Base 70.8%/4.2%`, `All=0.292`）。

### 2. 交付轨迹（Delivery Trace）
- 修改源码：`orrery/value_tree_invariance.py`、`orrery/tests/test_value_tree_invariance.py`（`25 passed in 7.50s`，待用户确认后 commit）。
- 评测产物：`vault/sightings/value_tree_invariance_v2/`、`vault/sightings/slot2_slot3_cohab_345x345/`。
- 知识沉淀：`~/.gemini/Projects/invoker/kb/dual_slot_345x345_one_pass_book_findings.md`。

## 提交与交付记录
- Git Commit: `6f66584` (`feat(orrery): support Cartridge #034 BookSoulLedger neutral_anchor & blind_base_replies in ValueTree invariance (#047)`)
- 单测复用：`PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider -W error::RuntimeWarning orrery/tests/test_value_tree_invariance.py orrery/tests/test_architecture_dag.py` -> `25 passed in 7.50s`（0 warnings）
- 后续架构优化移交 `#048`（Parallel Clean Readout + Runtime Dynamic Active-Only Orthogonalization）
