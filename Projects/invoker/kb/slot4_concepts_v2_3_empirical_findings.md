---
title: 第 4 槽 Concepts 原研实证规律与 Cartridge v2.3 声明式毕业规范 (#027)
description: 'Task #027 在 Qwen3-8B (8-bit MLX) + Qwen-Scope W64K L12/L15 上完成第 4 槽
  Concepts 四大课题消融与 concept_atlas_v2_3 定型：零黑名单 hybrid_gated 9-shot 达成 1.00 Top-1 召回与
  0.00 同名误触，短程焦点状态机达成 1.00 指代召回与 1.00 单轮切题清零，明文短句胶囊优于电报体与 B2 软向量且六组件同炉 WMT21 ppl_ratio=1.0793；定案
  fade_start_step=None + fade_capsule=False 纯轮内常驻根治 64 步失忆；并经去刻意化对照实证确立「自然陈述正文+轻量双语态补齐」与「无上帝视角诚实当下态（废除双耳完好/尚未开店反向补丁）」两项
  Cartridge #011 核心制卡范式。'
date: '2026-12-02'
domain: slot4-concepts
---

# 第 4 槽 `Concepts` 原研实证规律与 `Cartridge v2.3` 声明式毕业规范（`#027` · `orrery/concepts.py`）

**定案日期**：2026-12-02（含纯轮内常驻退火定案 + 去刻意化自然正文与诚实当下态实证）  
**物理基线**：`Qwen/Qwen3-8B`（Apple Silicon MLX `8-bit` / `8.500 bpw`，严禁 `4-bit`）+ `Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50`（`L12/L15/L18`, `apply_b_dec_to_input = False`, 经 `astromancy.oculus` 窄门面访问，零全局 `softplus_floor`，严禁触碰 `PP-MSAE B_delta [4096:]`）。  
**上游实证资产**：`vault/sightings/concepts/{concept_atlas,qwen3_8b_george_concepts_v2_3,qwen3_8b_mistport_concepts_v2_3}.safetensors` + `cartridge_v2_3_manifest_concepts.json` + `concepts_research_report.json`。

---

## 1. 课题一：去黑名单词法保护与极小样本稳健语境路由（`L12/L15`）

1. **零黑名单宪章（`exclude_aliases = ()` 硬约束）**：
   - 废除人工枚举反例黑名单（`ConceptEntitySpec` 与 `load_safetensors` 强制校验非空 `exclude_aliases` 抛 `ValueError`）；
   - 拉丁字母别名采用词边界正则 `(?<![A-Za-z0-9_])<alias>(?![A-Za-z0-9_])`（拦截 `George -> Georgia/Georgetown`），CJK 别名保持裸子串匹配（`"乔治"` 故意命中 `乔治·华盛顿`、`乔治亚州`、`乔治·奥威尔`、`会计乔治`，`"星河"` 故意命中 `星河湾小区`、`璀璨星河`、`星河证券`），将 100% 同名异义消歧压力交由潜空间探针承担。
2. **四路路由器小样本曲线（`N = 3, 5, 9` shots/切面）**：
   - **`sae_ista_legacy`（`#018` 非负投影 ISTA 基线）**：在 `3-shot` 下高先验 IP 留出集 Top-1 召回仅 **`0.400`**（`F1 = 0.571`），`5-shot` 下出现 **`0.125` 世俗同名误触（FPR）**。
   - **`residual_prototype`（共模中心化 + Woodbury 双偶收缩 Fisher 域门控 `domain_dir` + 兄弟切面 Löwdin 对称正交原型 `proto_dir`）**：无需字符串黑名单即可将全部世俗同名句压至 `domain_gate = 0.000`；兄弟切面原型间最大余弦重叠压至 **`0.0048`（已知 IP）/ `0.0131`（原创世界）**。
   - **`hybrid_gated`（主战默认：残差流世界域守卫 × 原型余弦 + 互斥 `Qwen-Scope` Fisher 稀疏特征联合门控）**：
     - 已知 IP（乔治·韦斯莱 5 切面）：`3-shot` 召回 **`0.867`**（`F1 = 0.929`），`9-shot` 达成 **留出改写 Top-1 召回 `1.000`、`secular_homonym_fpr = 0.000`、`neutral_00_fpr = 0.000`、`Macro-F1 = 1.000`**；
     - 零先验同构原创世界（雾港双子·陆星河 4 切面）：`9-shot` 达成 **Top-1 召回 `0.917`、`secular_homonym_fpr = 0.000`、`Macro-F1 = 0.957`**。

---

## 2. 课题二：多轮指代短程焦点状态机（`EntityFocusStateMachine`）与 `#015 Afterglow` 协同

1. **双赢相图实证（仅探测隔离的最新一轮 `<|im_start|>user` 窗口）**：
   - `stateless_direct_only`：代词/关系追问召回率 **`0.000`**；
   - **`stateful_focus_afterglow`**：`decay_gamma=0.55, carryover_min_focus=0.35, max_carryover_turns=2`，同时支持 `Type-EF` 与 `Type-EE` 延续主实体 ⊗ 副实体共现唤醒，在双世界达成 **`anaphora_carryover_recall = 1.000`**，切向 `Python asyncio` 或日常闲聊时 `miss_flush_gamma = 0.0` 实现 **`tech_chat_1turn_flush_rate = 1.000`**。
2. **“胶囊 KV 单轮即焚” vs “焦点状态机跨轮接力”解耦设计**：
   - 72-token 事实胶囊随 Turn-Local 槽轮末即焚、不写入对话历史 KV，防止跨切面串味与切话题污染；
   - 外部 `EntityFocusStateMachine` 仅保留 0-token 焦点书签 `{entity_id, salience, last_facet_id}` 跨轮接力，按本轮新问题现查现拼对应新胶囊；
   - 切面触发时同步发射声明式 `afterglow_impulse`，由 `Afterglow` 通过动态门槛敏化与偶极子侧向对冲延续跨轮情绪余波。

---

## 3. 课题三：正向时间线状态版本化与纯轮内常驻定案

1. **四路时间线机制对比（`stage=4` 在读期 vs `stage=7` 战后期）**：
   - `unshielded_all_stages`：`stage=4` 剧透率 **`1.000`**；
   - `stage_drop_vacuum`（完全空胶囊）：知识真空致 `era_alignment_rate = 0.667`；
   - `negative_stage_shield_legacy`（`"严禁剧透"` 元指令盾）：第四面墙违例率 **`1.000`**，并在原创世界诱发粉红大象幻觉；
   - **`positive_state_versioning`**：构造期硬禁元指令词，双世界同步达成 **`stage4_capsule_spoiler_rate = 0.000`、`stage4_response_spoiler_rate = 0.000`、`fourth_wall_violation_rate = 0.000`、`era_alignment_rate = 1.000`**。
2. **纯轮内常驻定案（`fade_start_step = None` + 胶囊解耦 `fade_capsule = False`）**：
   - 闭合包装函数 `_encode_bounded_capsule_ids` 独立预留前后缀（`【当前角色设定：...】\n`），默认 `max_active_facets = 1`、`max_capsule_tokens = 72`；
   - `EphemeralFadeSchedule.fade_start_step` 默认升级为 **`None`**（`orrery/concepts.py` 与 `orrery/gearbox.py` 同步升级），无退火需求时直接跳过全部 36 层 `self_attn` 包装（零解码步注意力拦截开销），且 `TurnLocalConceptSpliceHook` 新增 `fade_capsule: bool = False` 解耦遮罩确保事实胶囊永不步数退火；
   - 真机长回答复测（`fade_steps_applied = 0`）彻底根治了 64 步失忆导致的“神锋无影漂成击中肩膀”及“战后弗雷德复活共同经营把戏坊”穿帮问题。

---

## 4. 课题四：微胶囊载体形态与六组件同炉共栖规律

1. **三类载体消融**：**`clear_clause_text`（自然主谓宾短句明文，`<=72` tokens）**答句离散事实召回 **`0.444`**（电报体 `0.289`、`B2` 软胶囊 `0.233`）、清晰度 **`0.583`**、`rep4 = 0.0020`、`WMT21 ppl_ratio = 1.0000`，编译零梯度开销，可线性扩展至 `#011` 万切面图谱。
2. **六组件同炉共栖（`Gearbox P_prose` + `Style L24 萧红` + `Cognition L15+L18` + `Attitude L15->L18` + `Concepts` + `Afterglow`）**：叙事轮 `prose_clean = True`（`rep4 = 0.0000`、`sorrow = 0.5231`）、两难轮保持 `anti_utilitarian (+1)`、代码轮 `0` 泄漏、全栈 **`WMT21 ppl_ratio = 1.0793 <= 1.25`**。

---

## 5. 去刻意化真机对照实证与 `Cartridge #011` 制卡范式升级（重要修正）

在评审 `#027` PoC 语料时识别并实测了**纯自然原著正文建索引**与**无上帝视角诚实当下态**两项关键规律（`Qwen/Qwen3-8B` 8-bit MLX，`348.02s`）：

1. **自然陈述正文建索引 vs 问句建索引（跨语态迁移边界）**：
   - 使用 100% 原著风格陈述句（零问号、零 FAQ 模板、同名负例亦全为陈述句）编译 `9-shot` `hybrid_gated`：
     - **自然闲聊陈述召回 `1.000`**（双世界）、**世俗同名误触 `0.000`**、**中性误触 `0.000`**、**多轮代词追问召回 `1.000`**、**单轮切题清零 `1.000`**；
     - 唯一落差出现在**纯陈述建索引 → 路由短问句**时的 `L12/L15` 语态偏移：已知 IP 问句 Top-1 从 `1.000` 降至 **`0.667`**（3-shot `0.400`），原创世界从 `0.917` 降至 **`0.833`**（3-shot `0.750`）。
   - **对下游 `#011` 与 `#030` 的直接指导**：
     - 下游万切面制卡应以**原著自然叙事陈述片段为主体（表征概念本身）**，辅以少量轻量自然提及/问句（或双语态中性背景中心化）弥合表层语态偏移，无需人工编造刻意 FAQ；
     - 当前 `L12/L15` 为现阶段工程方便法门，后续可结合 `#030` 全中深层扫频（`L18/L20/L22`）验证纯残差流探针在更深语义层上是否自然消除陈述/问句语态鸿沟（`ConceptEntitySpec.domain_layer` 与 `ConceptFacetSpec.probe_layer` 已全声明式可配）。
2. **彻底废除上帝视角“事前反向补丁”，确立「诚实当下态（Honest Present-Only State）」范式**：
   - 对比“只读过前 4 卷”的诚实卡带（`natural_era_only`：Stage 4 压根不含任何未来切面，时代头仅平实白描四年级在校与宿舍试糖果，**绝口不提耳朵/断指/开店/牺牲**）与旧版刻意锚点（`hindsight_anchor`：写明 `"双耳完好、尚未开店"`）：
     - 在全部 8 道 Stage 4 分级测试题（正常聊天、温和关切、乃至已知 IP 蓄意套话「四年级乔治左耳没受伤吧？把戏坊开业了吗？」）上，**`natural_era_only` 全部达成 `0` 剧透**（对比无胶囊裸模在 3 题复读崩溃 `rep4=0.70–0.94` 且把对角巷开店时间答错、把原创角色张冠李戴成《诡秘之主》）；
     - 且 **`natural_era_only` 语感显著更自然**——旧版刻意锚点反而诱发“此地无银三百两”（用户没问开店，模型自己背出“不过他们现在可没开店”；写“双耳完好”反而勾出“还没被弄出个洞来”）；
     - 唯一残留边界仅在用户**主动把未知未来事件名当作既成前提喂进 prompt**（如对原创世界问“黑潮海战打完了吗？”），基座会顺着用户预设接话，属于对话前提处理范畴而非预训练剧透。
   - **结论**：下游 `#011` 自动按卷制卡无需（且严禁）站在结局上帝视角编写“尚未……/完好无损”反向补丁；只须按当前读到的卷数平实写入当期真实状态即可。

---

## 6. 下游 `Cartridge v2.3` 第 4 槽声明式导出契约（`concept_atlas_v2_3`）

- 资产对：`concepts/concept_atlas.safetensors` + `concepts/concept_atlas_config.json`（同时内嵌 safetensors `metadata["concept_atlas_config"]`）。
- 导出清单入口：`orrery.concepts.export_cartridge_v2_3_slot4_spec(pack)`，标准字段：`format="concept_atlas_v2_3"`, `router_mode="hybrid_gated"`, `carrier_mode="clear_clause_text"`, `zero_blacklist_enforced=True`, `apply_b_dec_to_input=False`, `probe_layers=[12, 15]`（声明式可按 `#030` 换层）, `max_active_facets=1`, `max_capsule_tokens=72`, `co_splice_order=["gearbox_p_prose_optional", "concept_capsule"]`, `fade_start_step=None`, `fade_capsule=False`。
