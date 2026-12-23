---
id: slot4_concept_atlas_subword_idf_and_mmr_coverage_038
title: 槽 4 ConceptAtlas v2 自动子词切分、IDF 加权与 MMR 新词覆盖保护
status: completed
priority: high
tags:
- slot4
- concepts_v2
- retrieval
- mmr
session: conversation://2091c981-21f9-4503-9670-474c633eb7f6
---

### 背景与实测根因
基于 2026-12-22/23《小王子》四槽完全体（`Qwen3-8B_小王子_v2_6_full_mode_a`）Case 4/5 源码级追查：
1. **复合标题未切分 + 高频泛词平权**：`AutoTermIndex._extract_title_terms` 对无标点 4~6 字中文复合标题（如“小羊嘴套”“羊嘴套皮带”）整块入库，正文扫描又跳过连写片段，导致“嘴套”“皮带”完全漏出词表；提问拆开写时 `title_exact_boosted_ids=[]`，仅命中高频泛角色词 `'飞行员'`（18 张卡平权入池）；
2. **MMR 同质误杀**：`DynamicCapsuleAbsorber Stage 1` 按限知规则合法用 `ov_小王子_muzzle_strap_confidence_s4` 替换客观皮带卡后，在 `Stage 3b Greedy MMR` 中因共享“小羊嘴套/小羊箱子”高相似度被误判冗余，反而让早期正交背景卡占满 `Top-3 / 240 tok`，导致 8B 模型强行用“想起狐狸的秘密”乱编皮带原因；
3. **长复合句因果串线**：单颗胶囊（如 `s4_sheep_muzzle`）塞入多实体多动作长句，高增益 Style 干扰下易诱发因果错拼（如“保护小羊不被猴面包树根扎伤”）。

### 目标与约束
1. **严守零手工红线**：绝不新增手工 `anchor_aliases`、`faq` 或非空 `exclude_aliases`；
2. **自动子词索引 + IDF 特异性加权**：编译期在 `AutoTermIndex` 内对中文 4~6 字复合标题自动提取 2~3 字低频核心子串（如“嘴套”“皮带”），引入逆文档频率（IDF）压制全书高频泛角色名平权召回；
3. **MMR 新查询词覆盖豁免**：在 `DynamicCapsuleAbsorber` Stage 3b Greedy MMR 中，若候选卡（含 Stage 1 主观覆写卡）命中了当前已选卡尚未覆盖的查询低频实词，豁免其与已选卡的同场景冗余惩罚；
4. **胶囊单句单事 Linter 约束**：在 `CapsuleDataLinter` 新增多实体超长复合句拆分提示/告警，源头降低 8B 模型因果串线风险；
5. **验收标准**：保持 5k 胶囊亚毫秒检索性能与 Pre-Assistant `0` 误触发门禁；在《小王子》Case 4（含 `persona=小王子` 限知主观卡与无角色客观卡双路径）中稳健召回对应皮带胶囊，不再出现“因漏检而拿狐狸秘密乱编”的幻觉。

*(来源对话：`conversation://e02c0866-cacc-4eaf-bc23-76882d35b565`)*

## 实现摘要
1. **`AutoTermIndex` 自动子词切分 + 语料 DF/IDF 特异性加权**（`pipeline/runtime/concept_atlas_v2.py`）：
   - 新增 `_extract_title_subwords` 自动从 4~6 字无标点中文复合标题提取 2~3 字连续低频子串（排除 `_GENERIC_TERM_STOPWORDS` 与 `_CJK_FUNC_CHARS`），`capsule_subword_terms` 与 1-hop `exact_title_to_capsules` 及 `discover_overview_subsumed_children` 的 `capsule_title_terms` 严格隔离；
   - 仅对子词扩展项施加 `title_df <= max(4, min(64, int(0.18 * N)))` 与语料 `df_ratio < 0.30` 门禁，绝不误删直接标题/正文词项；
   - 新增 `idf_excess(term)` 与基于非重叠字符位掩码贪心覆盖（`(-idf, -len)`）的 `compute_idf_specificity_bonus`（标题/子词 `0.08 * excess`、正文 `0.05 * excess`，单卡封顶 `0.15`），严格在 Woodbury Fisher 世界域门控与死区通过后生效；
   - 审查补丁：在 `_build_scored_candidates` 中将 `idf_boosted_ids` 的强制保留数限制为 `shortlist_cap`，杜绝 5k 胶囊包中频词击穿 `O(M²)` 吸收器。
2. **`DynamicCapsuleAbsorber` Stage 3b Greedy MMR 新低频查询词覆盖豁免**（`pipeline/runtime/concept_atlas_v2.py`）：
   - `ScoredCapsuleCandidate` 新增 `extra_query_terms` 并在 Stage 1 主观覆写时继承被覆写客观卡的 `title_terms | extra_query_terms`；
   - Stage 3a / 3b 基于子串感知与 `low_df_terms` 检查新低频查询词覆盖；命中者豁免同场景冗余丢弃（`community_addon` 低优先级重复仍丢弃）及 MMR 冗余惩罚（`eff_red = 0.0`），严守 `K <= 3` / `240 tok` 联合硬上限。
3. **`CapsuleDataLinter` 多实体超长复合句告警**（`pipeline/miners/capsules/linter.py`）：
   - 新增 `COMPOUND_MULTI_ENTITY_SENTENCE_ADVISORY`（默认 `severity="advisory"`，不破坏既有 `strict=True` 门禁；支持 `compound_as_warning=True` 升级为 `warning`）。

## 验证结论
- **质量与功能验证**：
  - `dev` 子代理通过 `MetaPathFinder` 别名验证全部 4 套单测（`test_concept_atlas_v2_4.py`、`test_concept_atlas_v2_4_cli.py`、`test_concept_capsule_v2_4.py`、`test_concept_atlas_v2_subword_idf_mmr_038.py`）：`Ran 60 tests in 2.693s — 59 passed, 0 failures, 0 errors, 1 skipped`（`test_torch_vs_mlx_dual_backend_parity_under_1e5` 因无 Metal 跳过）；
  - 合并后针对主代理补丁（`top_idf_keep` 上限 + 移除预合并别名加载器）单独验证 `Tests/test_concept_atlas_v2_subword_idf_mmr_038.py`：`Ran 14 tests in 0.097s — OK`；
  - **检索实测（《小王子》真实 `concept_atlas_v2.safetensors`, `N=42`）**：Case 4 查询命中 `['飞行员', '小羊', '嘴套', '皮带']`，`persona='小王子'` 时 `ov_小王子_muzzle_strap_confidence_s4` 居 Top-1 且 `s3_fox_secret` 未占坑；`persona=None` 时 `s4_forgotten_muzzle_strap` 居 Primary Top-1（`K <= 3`, `tokens <= 240`），中位耗时 `0.655 ms/turn`；
  - **规模与门禁**：5k 胶囊 apples-to-apples worst-case 同词池基准（`N=5000, d=128`）`baseline=7.688 ms` vs `draft_038=8.266 ms`（p95 `9.145 ms < 10 ms`）；Pre-Assistant 无聊天头短路径 `0` 误触发及 Fisher 世界域门控不可绕过单测全部通过；零手工 `anchor_aliases` / `faq` / `exclude_aliases`，`apply_b_dec_to_input == False`。
- **交付与环境流向**：
  - 已合并至正式文件：`pipeline/runtime/concept_atlas_v2.py`、`pipeline/miners/capsules/linter.py`、`Tests/test_concept_atlas_v2_subword_idf_mmr_038.py`（`cartridges/` 未改动，原文件已备份为 `.bak.py`）；`_task_038` 草稿已全部清理；`git status -s` 仅包含上述 3 项正式变更（未提交 Git，待公主真机验收）。

### 真机 `Qwen3-8B`（8-bit MLX）Case 4 复测与附加修复
- **第一轮真机实测抓出的 1-hop 限知漏泄 Bug**：
  - `persona='小王子'` Q2（`飞行员画羊嘴套时忘了画皮带吗？`）中，`OneHopEntityFollower.follow()` 原先仅检查 1-hop 候选池 `cand_ids` 内的 `subj_topics`，未检查 `primary_capsules` 自身主观主题键及 Stage 1 `overridden_objective_ids`，导致 `ov_小王子_muzzle_strap_confidence_s4` 正文提及 `羊嘴套皮带` 后将已被覆写的 `s4_forgotten_muzzle_strap` 重新 1-hop 拉回泄密。
  - **已修复**：在 `pipeline/runtime/concept_atlas_v2.py` 的 `OneHopEntityFollower.follow()` 纳入 `primary_capsules` 主观 `perspective_topic_key` 并新增 `exclude_capsule_ids`（由 `route_turn` 传入 `overridden_objective_ids`）；在 `Tests/test_concept_atlas_v2_subword_idf_mmr_038.py` 新增回归单测 `test_1hop_never_leaks_stage1_overridden_objective_twin`，实测 **`Ran 15 tests in 0.120s — OK`**。
- **第二轮真机 `Qwen3-8B`（`enable_thinking=False`, `stage=4`）实测对照**：
  - `persona=None` Q1：`OLD` 仅命中 `['飞行员']` 漏检（`s4_sheep_muzzle + s1_sheep_in_box + 1hop: s3_fox_secret`）→ `NEW` 命中 `['飞行员','小羊','嘴套','皮带']`、`s4_forgotten_muzzle_strap` **Top-1**（`240 tok`, `3.80 ms`）。
  - `persona=None` Q2：`OLD` `240 tok` 带 `1hop: s3_fox_secret` → `NEW` `s4_forgotten_muzzle_strap` **Top-1** + `1hop: s4_sheep_muzzle`（`179 tok`, `1.77 ms`，**0 狐狸串入**）。终答准确指出“画羊嘴套时忘了画皮带，在相信玻璃罩与担忧偷吃间摇摆”。
  - `persona='小王子'` Q1：`OLD` 漏检皮带卡且 1-hop 拉入 `s1_baobab_trees`（猴面包树）→ `NEW` `ov_小王子_muzzle_strap_confidence_s4` **Top-1** + `s4_sheep_muzzle`（`192 tok`, `3.40 ms`，**0 猴面包树、0 狐狸秘密**）。
  - `persona='小王子'` Q2：`NEW` `ov_小王子_muzzle_strap_confidence_s4` **Top-1** + `1hop: s4_sheep_muzzle`（`192 tok`, `2.56 ms`，**0 客观皮带卡漏泄、0 狐狸秘密**）。
  - *(诚实观测边界)*：Q2 因问句本身含强预设“忘了画皮带吗？”，8B 基座仍顺着原著参数化记忆/提问预设答“确实忘了画皮带”（与槽 4 检索路由无关）；且非本任务范围的 Markdown 大纲外壳问题与 `slot1_style_low_conflict_l24_recalibration_037` 相关。

- **Git 提交凭证**：`main` 分支 Commit `b709885`（`feat(slot4): ConceptAtlas v2 auto subwords, IDF weighting, MMR coverage exemption & 1-hop leak guard (#038)`，3 files changed, +1091/-48）。

- **远端推送凭证**：已变基到 `e762db6`（MIT-NC license）并推送至 `origin/main`（#038 变基后 SHA `b3ee87c`，远端最新 HEAD `e628b47`）。
