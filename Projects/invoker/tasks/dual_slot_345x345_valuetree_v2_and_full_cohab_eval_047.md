---
id: dual_slot_345x345_valuetree_v2_and_full_cohab_eval_047
title: 「读一遍书填满两个槽」Slot 3 345 句扩量适配、单槽验收与 345×345 双槽满血合居大考
status: active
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
