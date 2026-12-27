---
id: slot4_subcapsule_ranking_persona_drift_and_lexicon_boundary_052
title: Slot 4 精调：子胶囊排序漏召回（B3）、人称防滑移与日常词准入边界
status: completed
priority: medium
tags:
- slot4
- concept_atlas_v2
- ranking
- lexicon
- persona
session: conversation://f694a6c6-8482-4bac-82c1-a172220626a4
---

## 背景
`v2.7` 真机三组对话实测暴露出三项 Slot 4（`ConceptAtlas v2.4`）检索排序与边界问题：
1. **细粒度子胶囊漏召回（B3）**：问“飞行员想起给小王子画的羊嘴套时为什么放不下”，`s4_forgotten_muzzle_strap`（忘了画皮带）已进入 `pool_ids` 与 `idf_boosted_ids`，却在最终排序输给泛场景卡 `s4_sheep_muzzle`，导致未答出核心情节“忘画皮带怕羊吃玫瑰”。
2. **噪声胶囊与误压制（B1）**：B1 误拉入无关胶囊 `s1_red_faced_gentleman`，且 `s2_unique_flower_arc` 被标入 `suppressed_overview_ids`。
3. **旁白人称微滑移（B3）与日常词/专名边界（C1/C2）**：默认 `concept_persona=None` 客观旁白下，B3 后半段滑入飞行员第一人称（“而当我画出那只小羊嘴套时…”）；C1（驯服流浪猫）、C2（阳台玫瑰）因词表偏向原著专名而短路（`no_candidate_match`）。

## 目标与步骤
1. 诊断并修复 B3 子胶囊排序竞争（`s4_forgotten_muzzle_strap` vs `s4_sheep_muzzle`）及 B1 噪声胶囊/overview 误压制逻辑，补齐回归单测。
2. 明确并固化词表准入规范：高频日常词（如“玫瑰”）不入硬触发词表以免污染日常闲聊，纯态度交由重训后的 Slot 3 承担；评估强精神标识词（如“驯服”）是否需要受控语境共现策略。
3. 联动既有 backlog `slot4_roleplay_persona_boundary_and_abstention_040` 收口客观旁白与原著第一人称（飞行员“我”）的防滑移约束。

## 约束与边界
- 严格遵守 `#047` 结案红线：维持 `hard_gate`、`strict_no_write` 与 `eta=0.0`，严禁启用灰区半透明偏置或对数长度惩罚。
- 来源：2026-12-25 `v2.7` 真机三组对话实测复盘。

## 补充实证回归样本（2026-12-27 · 来自 `#054` `G0–G5` 白盒抓包）
- **新增无专名日常词误触发样本（`C4`）**：
  - 原题：`最近认识一个新朋友，我爸妈第一句话就问人家年薪多少、有几套房、开什么车……你说大人们为什么总喜欢用这些数字去衡量别人？`
  - 白盒实锤：`AutoTermIndex.lookup_query_candidates` 命中泛化日常双字词 **`['数字', '大人']`** -> 误召回 `s2_three_volcanoes` 等 7 张胶囊并拼入 L0 明文，导致回复漏出 *“他们以为，拥有三座火山，就等于拥有星星……像那个实业家”*（`leak=4`）。
  - 回归要求：在不违反 `zero_blacklist_enforced`（`exclude_aliases==[]`）宪章前提下，收紧 `AutoTermIndex` 高频/泛化普通双字词准入（确保 `C4` 不误召回剧情胶囊、`leak=0`，且不影响 `B1/B2/B3/C3/NH_C1/NH_C2` 等真实剧情/专名召回）。
- **已验证 `B3` 目标**：`s4_forgotten_muzzle_strap`（忘了画羊嘴套皮带）排入 Top 胶囊后，`G5` 下 `B3` 精准答出*“他忘了画羊嘴套的皮带”*且 `rep4` 从 `0.5849 + chào.` 降至 `0.1105`。
