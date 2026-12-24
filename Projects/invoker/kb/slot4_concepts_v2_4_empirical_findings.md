---
title: 第 4 槽 Concepts v2 自索引多胶囊原研实证与 Cartridge v2.4 规范 (#031)
description: 'Task #031 在 Qwen/Qwen3-8B (8-bit MLX) 上完成第 4 槽 Concepts v2（concept_atlas_v2_4）四大原研课题定型与现场对话三项精修：零
  FAQ 自索引 + L18+L22 双语态去偏 / L24 纯残差达成原创世界 Macro-F1=0.969 (0.000 误触) 与已知 IP L24 F1=0.906
  (0.000 误触)；混合动态吸收加单主题防凑数将均耗 tokens 减半 (105.6/92.3) 并保持重复吸收/细问/跨分支并行/主观覆写全 1.000；代码默认
  1-hop 正式定案为 semantic_gated_1hop (max_depth=1)；Turn-Local 物理容量上限锁定 K<=3 (<=240 tokens)
  无列表符短行分槽，六组件休眠 WMT21 ppl_ratio=1.0125，3 槽焦点支持活跃上下文 6 字短指代追问与单轮切题清零。'
date: '2026-12-02'
domain: slot4-concepts
---

# 第 4 槽 `Concepts v2` 原研实证规律与 `Cartridge v2.4` 自索引多胶囊规范（`#031` · `orrery/concepts_v2.py`）

**定案日期**：2026-12-02（含现场对话 3 项工程精修与复测）  
**物理基线**：`Qwen/Qwen3-8B`（Apple Silicon MLX `8-bit` / `8.500 bpw`，严禁 `4-bit`）+ 伴生全栈共栖（`Gearbox P_prose` 单离合 + `Style L24 萧红` + `Cognition L15+L18` + `Attitude L15->L18` + `Afterglow`；SAE 探针严格经 `astromancy.oculus` 访问，`apply_b_dec_to_input = False`，零全局 `softplus_floor`，严禁触碰 `PP-MSAE B_delta [4096:]`）。  
**上游实证资产**：`vault/sightings/concepts_v2/{concept_atlas_v2,qwen3_8b_hp_concepts_v2_4,qwen3_8b_mistport_concepts_v2_4}.safetensors` + `cartridge_v2_4_manifest_concepts.json` + `concepts_v2_research_report.json`（复验全四课题真机消融 `627.22s`）。

---

## 1. 课题一：零 FAQ 自索引路由、全正文平等入池与跨语态偏移攻关（`L12..L24`）

1. **零人工触发词 & 零黑名单自索引（`AutoTermIndex`）**：
   - 仅从胶囊自身 `(title, text)` 自动抽取标题主干与跨胶囊正文实词建立倒排索引（拉丁词边界 + CJK 裸子串，`exclude_aliases` 强制为空，构造与重载篡改均抛 `ValueError`）；
   - **`title` 与 `text` 平等入池**：正文提及配角（如 `莱姆斯·卢平`、`周砚`）不做任何词法打折，全部 6 层 × 5 路路由器在双世界均达成 **`body_mention_recall = 1.000`**。
2. **纯残差层位扫频（`L12 / L15 / L18 / L20 / L22 / L24`）与双语态去偏（`MoodCalibrationBank`）**：
   - 摆脱 `Qwen-Scope` 在 `L20..L35` 崩坏天花板，直接在中深语义残差层构筑包级 Woodbury Fisher 世界域门控（负池包含领域无关世俗新闻 + 通用中性陈述/疑问句以实现语态与句长正交；**训练期零接触任何留出同名陷阱与手写 FAQ**）：
   - **零先验原创世界（雾港秘境 · 14 胶囊开放生态）**：
     - `baseline_l12_l15_raw_decl`：短问句 `q1 = 0.700` vs 陈述 `s1 = 1.000`（`mood_gap = +0.300`），`secFPR = 0.000`，`Macro-F1 = 0.906`；
     - **`single_L24` 与 `dual_mood_centered (L18+L22)`**：同步达成 **`q1 = 0.900, s1 = 1.000, mood_gap = +0.100（削减 67%）, secFPR = 0.000, neuFPR = 0.000, Macro-F1 = 0.969`**；
   - **高先验已知 IP（《哈利·波特》· 14 胶囊开放生态）**：
     - 全部 6 个单层及双层纯残差（`L12..L24`, `L18+L22`, `L15+L20`）在 8 道未见世俗同名陷阱上均达成 **`secFPR = 0.000`, `neuFPR = 0.000`**；
     - **`single_L24`（严格零误触最优单层）**：`q1 = 0.700, qA = 0.800, body = 1.000, s1 = 1.000, secFPR = 0.000, Macro-F1 = 0.906`；
     - **`zero_human_view_aligned (L18+L22)`（最高召回前沿）**：`q1 = 0.800, qA = 0.900, s1 = 1.000, Macro-F1 = 0.905`（仅 1 条文学近邻“乔治·奥威尔”边界误触 `secFPR = 0.125`）。

---

## 2. 课题二：跨卡复用、多粒度动态吸收与单主题防凑数（`DynamicCapsuleAbsorber`）

在混合来源胶囊库（`world_base` + `character_private` + `community_addon` + 宏观概览/微观细节共存）上，引入单主题后排严门槛（未引入用户新点名实体的背景陪跑胶囊需满足 `>= 0.90 * top1` 且 `>= top1 - 0.05`；多分支具名胶囊保持 `min_relative_score_ratio = 0.62`）后：
- **`hybrid_mmr_granularity_perspective`** 在双世界全面达成：**社区重复吸收率 `1.000`、细问精准率 `1.000`、跨分支并行召回 `1.000`、主观视角覆盖率 `1.000`、真机无开天眼率 `1.000`**；
- **平均令牌开销大幅减半**：已知 IP `mean_tokens` 由 `186.29` 降至 **`105.57`（-43%）**，原创世界由 `181.17` 降至 **`92.33`（-49%）**，显著降低无关陪跑胶囊对 Turn-Local 注意力的稀释。
- **四项工程避坑规律**：
  1. Stage 3a 低阈值去重（`0.50`）仅作用于 `source_pack == "community_addon"`，防止 `character_private` 误吞无关 `world_base`；
  2. 未在用户问句中点名的父概览不得吞并明确具名的子角色卡；
  3. 胶囊关键事实动词应写实清晰（如 `负责护送饮下复方汤剂扮作哈利的乔治·韦斯莱`），避免被基座顽固错误预训练先验缝合借壳；
  4. 极短抽象宽问（“整体经过和全貌”）在严格 `0.24` 世俗死区优先下贴近门控边缘。

---

## 3. 课题三：自动 `0.1ms` 1-hop 专名跟随与原创世界防幻觉（`OneHopEntityFollower`）

1. **性能与防雪崩硬边界**：规范标题预编译正则均值 **`0.0094–0.0118 ms`**（较 `0.1ms` 目标快约 10 倍），强制 `max_depth == 1` + 剥离共享短名碎片 + 排除用户原话已提词（`exclude_terms`），全模式 `avalanche_overflow_rate = 0.000`。
2. **代码与生产默认定案：`OneHopFollowPolicy.mode = "semantic_gated_1hop"`**：
   - 在原创世界将 `no_hop` 幻觉率（`1.000`）压降至 `0.000–0.500` 并将事实准确度提升至 **`0.500`**（真机对话中，用户仅问“沈墨一直在查的那只黑铁密匣”未提专名，自动顺藤摸瓜捞出 `沧澜密匣` 精准答出“深海黑铁与螺钿封缄、星象校准盘、浸过潮汐银钥的海水解除冰霜锁扣”）；
   - **中文构词透明性混淆发现**：原创中文造词（`沧澜密匣` `dNLL=+0.82`、`潮汐银钥` `dNLL=+0.74`）因语素自解释令条件 NLL 呈现伪熟悉，因此禁止用条件 NLL 新颖度硬否决 1-hop 候选。

---

## 4. 课题四：`Qwen/Qwen3-8B` Turn-Local 物理容量上限与活跃焦点短追问

1. **物理容量甜蜜点（纯轮内常驻 `fade_start_step = None, fade_capsule = False` + `Gearbox P_prose` 共拼）**：
   - 无列表符短行分槽 **`structured_slot_lines`** 在 **`K <= 3`（`<= 240 tokens`）** 内双世界维持 **`multi_fact_recall = 1.000`、`attribute_binding = 1.000`、`cross_talk = 0.000`、`prose_clean = 1.0`、`rep4 <= 0.021`、Pre-Assistant WMT21 `ppl_ratio <= 1.09`**（HP `K=3` 胜出 `flat_concat` `1.000 vs 0.667`）；跨入 `K=4`（`277–290 tok`）后召回骤降至 `0.50–0.75`。
   - 单挂休眠 `WMT21 ppl_ratio = 1.0000`；六组件全栈休眠 **`WMT21 ppl_ratio = 1.0125 <= 1.25`**（`0` 误触发）。
2. **多槽焦点状态机（`max_focus_slots = 3`）与活跃焦点短指代追问宽容机制**：
   - 双世界均达 `multi_slot_carryover_recall = 1.000`、`tech_chat_1turn_flush_rate = 1.000`；
   - **活跃焦点短指代追问宽容（`eff_world_prob_min = 0.35`）**：当会话已处于活跃焦点槽且当前轮含指代/时间衔接词、无技术否决词时（如紧接 T1 追问 6 字 `"那沈墨当时呢？"`），将世界域概率阈值由冷启动 `0.50` 适度放宽至 `0.35`（仍严守 `best_pool_sem >= sim_deadzone`），实测 T2 精准单挂 `mp_shen_betrayal_lu_subjective`、T3 `"他们俩现在彼此是怎么看的？"` 平滑接力、T4 切向 `Python asyncio.Semaphore` 单轮清零，同时冷启动世俗同名陷阱（`"沈墨轩秋季书法展…"`）保持 `0.000` 误触。

---

## 5. 下游 `Cartridge #011` 导出契约（`concept_atlas_v2_4`）

- 导出入口：`orrery.concepts_v2.export_cartridge_v2_4_slot4_spec(pack)`（CLI：`python -m orrery.concepts_v2` 或 `python -m orrery.concepts --v2`）。
- 生产代码默认值已全面对齐：`format="concept_atlas_v2_4"`, `zero_faq_compiled=True`, `zero_blacklist_enforced=True`, `apply_b_dec_to_input=False`, `absorption_policy.max_active_capsules=3`, `max_total_capsule_tokens=240`, `min_relative_score_ratio=0.62`, `one_hop_policy.mode="semantic_gated_1hop"`, `one_hop_policy.max_depth=1`, `focus_policy.max_focus_slots=3`, `splice_contract.slot_format="structured_slot_lines"`, `fade_start_step=None`, `fade_capsule=False`。
