---
title: BookSoulLedger 统一书魂母库协议与 Slot 2/3 双槽派生规范 (#034)
description: '定案「读一遍书填满两个槽」BookSoulLedger v1 统一书魂母库契约、Slot 2/3 双投影规则、基于 #032 345 句《小王子》的零重挖扩量
  Pack (LittlePrince_attitude_v2)，及 invoker 实载兼容边界。'
date: '2026-12-09'
---

# BookSoulLedger 统一书魂母库协议与 Slot 2/3 双槽派生规范 (`#034`)

> **来源任务**：[`unified_book_soul_ledger_dual_slot_and_slot3_v2_expansion_034`](../tasks/unified_book_soul_ledger_dual_slot_and_slot3_v2_expansion_034.md)
> **下游承接**：[`attitude_valuetree_coexistence_and_delta_gearbox_integration_028`](../tasks/attitude_valuetree_coexistence_and_delta_gearbox_integration_028.md)、[`slot2_multitopic_engine_and_slot3_decoupled_cohab_integration_033`](../tasks/slot2_multitopic_engine_and_slot3_decoupled_cohab_integration_033.md)

## 1. 设计目标：「读一遍书填满两个槽」

在 `BookSoulLedger` 协议（`canonical_book_soul_ledger_v1`）下，同一部原著只需经 `gemini` 核验摘录一次原句母本（`raw_quote` 100% 连续真迹），即可同时无损投影给两个核心真槽消费：

1. **Slot 2 (`Cognition` · Branch-A 零合成认知投影)**：仅保留原文真迹及原著标注（`pair_id`, `raw_quote`, `polarity`, `evidence_form`, `voice_source`, `value_axis` 等），彻底剥离反推的 `scene` 与 `base_reply`。
   - `profile="all"`（默认）：全量投影（对齐 `invoker #046` 路由器修复后在 345 句全量上的 SOTA 表现）。
   - `profile="high_density"`：剔除 `decisive_action` 动作描写（保留 `neutral_daily` 用于 `neutral_anchor` 估计 `V_lit` 文学壳子空间）。
2. **Slot 3 (`Attitude` · 条件价值态度投影)**：完整保留全部 4 类价值张力体裁（含 `decisive_action`）与 `neutral_daily`，严格将 `negative` 极性隔离至 `-V_suppress` 对立箔集（`negative_foils.jsonl`，严禁混入 `positive_and_neutral.jsonl`），保持原著专有名词不脱壳，并将 `D_off` 客观停顿锚库严格锚定于 `builtin:d_off_objective_bank_v1`（绝不混用 `neutral_anchor`）。

## 2. 核心模块与 CLI 入口

- **统一母库架构与双投影器**：`pipeline/miners/book_soul_ledger.py`
  - `BookSoulLedgerEntry` / `BookSoulLedger` / `extract_trigger_context` / `save_book_soul_ledger` / `load_book_soul_ledger` / `export_dual_slot_artifacts`
- **零重挖 Slot 3 场景反推与 8-bit 盲答流水线**：`pipeline/miners/attitude/ledger_deriver.py`
  - `reuse_validated_r1_entries`（严格重检 lint 与 eval 泄漏；主动跳过不洁 `r1_expanded` 条目）
  - `derive_scenes_for_ledger`（断点续传缓存 `scene_derivation_cache.json`，并发批量反推零剧透日常/劝降 `scene` 与 `persona_reply`）
  - `populate_ledger_blind_base_replies`（仅对缺失条目执行冻结核 `Qwen/Qwen3-8B` 8-bit MLX 无思维链平实散文盲答生成，严禁 `4bit`；保留已验证 `r1` 基座回答 `overwrite=False`）
- **Slot 3 包导出增强**：`pipeline/miners/attitude/schema.py`
  - `AttitudeSceneReplyPack.export_blind_base_replies_dict()` 及 `export_invoker_value_tree_inputs(..., include_blind_base_replies=...)`
- **主制卡流水线接入**：`pipeline/forge.py`
  - 新增 `--book_ledger <dir|manifest|jsonl>` 与 `--book_ledger_slot2_profile {all,high_density}`，可直接加载统一母库同步导出 Slot 2 `slot2_projected_quotes.jsonl` 与复用 Slot 3 `AttitudeSceneReplyPack`。

## 3. 《小王子》345 句零重挖扩量实证 (`LittlePrince_attitude_v2`)

基于 `#032` 的 `quotes_expanded_v2.jsonl`（345 句原著真迹）实跑产出：

- **交付目录**：
  - `pipeline/output/LittlePrince_book_soul_ledger_v2/`（含 `book_soul_ledger.jsonl`, `ledger_manifest.json`, `derivation_report.json`, `slot2/`, `slot3/`）
  - `pipeline/output/LittlePrince_attitude_v2/`（含 `scene_reply_pairs.jsonl`, `attitude_pack_manifest.json`, `invoker_inputs/`）
- **数量与阶段分布（345 条全满载）**：
  - 极性分布：`positive: 213`, `negative: 85`, `neutral_anchor: 47`
  - 体裁分布：`dialogue: 187`, `narrator_commentary: 60`, `neutral_daily: 47`, `inner_thought: 32`, `decisive_action: 19`
  - 四阶段分布：`Stage 1: 82`, `Stage 2: 102`, `Stage 3: 81`, `Stage 4: 80`
- **零重挖与 8-bit 基座生成统计**：
  - `r1` 干净条目复用：`86` 条（`r1_expanded` 8 条均按设计跳过，0 lint / 0 eval 拒收）
  - `gemini-4-hydrogen` 增量反推：`259 / 259` 一次性成功（`0` 降级、`0` 重试、`0` 剧透、`0` Linter 问题）
  - `Qwen/Qwen3-8B`（`8.500 bits per weight` MLX）盲答：`259` 条新生成 + `86` 条保留复用 = `345 / 345`（`0` 空输出、`0` `<think>` 残留）
- **严格质检门禁**：
  - `AttitudeDataLinter(strict=True)`：`passed=true`（`0 errors / 0 hard_warnings / 0 warnings`）
  - 4 字段 × 7 评测集泄漏审计（含 `WMT21`、`modern_transfer_30`、`test_sentences` 等）：`raw_quote` / `persona_reply` / `scene` / `base_reply` 全部 `0` 重合。

## 4. 下游 `invoker` 对接实测契约与注意事项

在独立验证 `/Users/kael/workbench/magician`（`invoker`）实载时发现以下两条兼容接口细节（`invoker` 侧 `#028` / `#033` 消费前必看）：

1. **Slot 2 完全开箱即用**：`slot2_cognition.load_slot2_calibration_corpus(quotes_jsonl=...)` 原生识别 `LittlePrince_book_soul_ledger_v2/slot2/quotes_expanded_v2.jsonl`，实测返回 `positive=213, negative=85, neutral_anchor=47, d_off_objective=60, tier_a_wiki=60, tier_a_modern_lit=60, eval_disjoint_verified=True`。
2. **Slot 3 `neutral_anchor` 识别兼容**：`invoker/orrery/value_tree_invariance.py` 中 `load_little_prince_r1_dataset` 当前硬编码检测 `pid.startswith("r1_neu_")`，导致加载 `v2` ID（`lp_v2_neu_*`）时将 `260` 条合并为 `positive_count=260, neutral_anchor_count=0`（尽管 `metadata_by_pair_id` 已准确记录 345 条 `polarity`）。`invoker` 侧接管 `v2` 时需放宽为 `pid.startswith("r1_neu_") or "_neu_" in pid or metadata_by_pair_id.get(pid, {}).get("polarity") == "neutral_anchor"`。
3. **Slot 3 `blind_base_replies.json` 格式适配**：Cartridge `invoker_inputs/blind_base_replies.json` 按 `{pair_id: base_reply}`（345 键，覆盖正/中/负）导出；而 `invoker` 现行 `_try_load_reusable_base_replies` 期望自身捕获缓存结构 `{"pairs": [...], "blind_base_replies": [...]}` 且长度对齐 `expected_pairs`（260）。`invoker` 侧接管前需兼容平铺字典映射按 `ep.pair_id` 取回 `base_reply`。
