---
title: Slot 4 ConceptAtlas v2 自动子词切分、IDF 加权、MMR 覆盖豁免与 1-hop 限知隔离规范 (#038)
description: 定案 Cartridge Slot 4 ConceptAtlas v2 自动子词切分（三路隔离）、语料 DF/IDF 非重叠覆盖加权、Stage
  3b MMR 低频新词覆盖豁免、1-hop 主卡主观主题防漏泄契约及 CapsuleDataLinter 多实体超长复合句告警 (#038)。
date: '2026-12-23'
---

# 第 4 槽 `ConceptAtlas v2` 自动子词切分、IDF 特异性加权、MMR 新词豁免与 1-hop 限知隔离规范（`#038`）

> **来源任务**：[`slot4_concept_atlas_subword_idf_and_mmr_coverage_038`](../tasks/slot4_concept_atlas_subword_idf_and_mmr_coverage_038.md)（已完成）  
> **上游基础规范**：[`slot4_concepts_v2_atlas_runtime_spec.md`](slot4_concepts_v2_atlas_runtime_spec.md)（`#035`）、[`slot4_concepts_v2_capsule_data_layer_spec.md`](slot4_concepts_v2_capsule_data_layer_spec.md)（`#022`）

---

## 一、零手工红线（硬约束）
- 严禁引入手工 `anchor_aliases`、`faq` 或非空 `exclude_aliases`；`apply_b_dec_to_input == False` 保持强校验。
- 所有增强均在运行期加载 `AutoTermIndex` 与路由管线内完成，存量已编译 `concept_atlas_v2.safetensors` 无需重编即可生效。

---

## 二、`AutoTermIndex` 自动子词切分与语料 DF/IDF 特异性加权（`pipeline/runtime/concept_atlas_v2.py`）
1. **无标点中文复合标题 2~3 字子词提取（`_extract_title_subwords`）**：
   - 对剥离前缀/视角/后缀后的 4~6 字无标点中文标题片段自动提取 2~3 字连续子串（跳过 `_GENERIC_TERM_STOPWORDS` 与 `_CJK_FUNC_CHARS`）；
   - 仅对**子词扩展项**施加双重 DF 门禁：`title_df <= max(4, min(64, int(0.18 * N)))` 且语料 `df_ratio < 0.30`（直接标题与正文词项永不误删）；
   - **三路严格隔离**：子词存放在独立的 `capsule_subword_terms` 中，**绝不**写入 1-hop `exact_title_to_capsules`（防止 1-hop 误触发），也**不**混入供 `discover_overview_subsumed_children` 使用的 `capsule_title_terms`。
2. **语料 DF/IDF 统计与非重叠字符覆盖加权**：
   - `idf(t) = log((N + 1) / (df + 1)) + 1`，当 `N >= 6` 时 `low_df_terms` 为 `df / N < 0.30` 的低频词；高频泛角色词（如《小王子》中 `王子` 81%、`小王子` 79%、`飞行员` 52%）`idf_excess == 0.0`；
   - `compute_idf_specificity_bonus` 按 `(-idf, -len)` 排序并用位掩码对查询串做**非重叠字符跨度贪心覆盖**（防止 `羊嘴套皮带` 与 `嘴套`/`皮带` 重复叠分）；标题/子词命中权重 `0.08 * excess`、正文命中 `0.05 * excess`，单卡封顶 `0.15`；
   - **严守门控后生效**：IDF 加权仅在 Woodbury Fisher 世界域门控与相似度死区通过后的 `_build_scored_candidates` 阶段生效；且强制保留 `idf_boosted_ids` 时按 `idf_bonus` 截断至 `shortlist_cap`，防止 5k 胶囊包中频词击穿 `O(M²)` 吸收器。

---

## 三、`DynamicCapsuleAbsorber` Stage 3b MMR 新低频查询词覆盖豁免
1. **Stage 1 主观覆写词项继承**：当主观卡 `s_cand` 覆写客观卡 `o_cand` 时，将 `o_cand.title_terms | o_cand.extra_query_terms` 合并进 `s_cand.extra_query_terms`，防止主客观标题措辞不同时丢失覆盖豁免权。
2. **Stage 3a / 3b 低频新词覆盖保护**：
   - 以 `low_df_terms` 与子串感知（`t == c or t in c`）判断候选卡是否覆盖了已选卡尚未覆盖的低频查询实词；
   - 命中者在 Stage 3a 不被同级吸收，在 Stage 3b **豁免同场景冗余丢弃（`max_red >= eff_drop_thr`）与 MMR 冗余惩罚（`eff_red = 0.0`）**（低优先级 `community_addon` 重复仍照常丢弃）；
   - 严格服从 Primary + 1-Hop 联合硬上限 `K <= 3` 与 `<= 240 tokens`；遥测与 `explain` 新增 `idf_boosted_ids` 与 `mmr_coverage_exempt_ids`。

---

## 四、`OneHopEntityFollower` 1-Hop 限知防漏泄铁律（真机实测补强）
- **根因**：`OneHopEntityFollower.follow()` 若仅对 1-hop 候选池内 `cand_ids` 计算 `subj_topics`，当主卡为 `subjective:<persona>`（如 `ov_小王子_muzzle_strap_confidence_s4`）且正文回响客观卡规范标题（如 `羊嘴套皮带`）时，1-hop 会把已被 Stage 1 覆写的客观真相卡（`s4_forgotten_muzzle_strap`）重新拉回造成限知泄密。
- **硬契约**：`OneHopEntityFollower.follow()` 必须同时把 **`primary_capsules` 自身的主观 `perspective_topic_key`** 纳入 `subj_topics`，并通过 `exclude_capsule_ids` 排除 Stage 1 `overridden_objective_ids`。

---

## 五、`CapsuleDataLinter` 单句单事复合句告警（`pipeline/miners/capsules/linter.py`）
- 新增 `COMPOUND_MULTI_ENTITY_SENTENCE_ADVISORY`（默认 `severity="advisory"`，不破坏既有 `strict=True` 门禁；提供 `compound_as_warning=True` 开关按需升级为 `warning`）。
- 按 `[。！？!?]+` 断句（保留句内分号 `；`），检出单句串联过多其他实体（`detail >= 3` / `overview >= 5` 且长句/含分号/子句 `>= 5`）或中文超长连写句（`>= 95` 字且 `>= 4` 子句），提示拆分为单事短句以降低 8B 模型因果串线与 1-hop 误挂载风险。

---

## 六、实测验收基线（2026-12-23）
- **单测**：`test_concept_atlas_v2_4.py` + `test_concept_atlas_v2_4_cli.py` + `test_concept_capsule_v2_4.py` + `test_concept_atlas_v2_subword_idf_mmr_038.py`（59 passed, 0 failed, 1 skipped [无 Metal]；新增专项测试含 1-hop 漏泄回归 `15/15 OK`）；
- **5k 胶囊性能**：`N=5000, d=128` 最坏全量同词池中位数 `8.266 ms/turn`（基线 `7.688 ms`，p95 `9.145 ms < 10 ms`）；Pre-Assistant 无聊天头短路径 `0` 误触发；
- **《小王子》`Qwen3-8B` 8-bit MLX 真机 Case 4**：双路径（`persona=None` / `persona='小王子'`, `stage=4`）4/4 稳健命中对应皮带胶囊 Top-1，0 猴面包树/狐狸主检索劫持，0 1-hop 客观真相卡漏泄。
