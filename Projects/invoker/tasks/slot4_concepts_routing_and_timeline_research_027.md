---
id: slot4_concepts_routing_and_timeline_research_027
title: 原研第 4 槽 Concepts 稳健路由、多轮焦点、正向时间线与胶囊载体（orrery/concepts.py）
status: completed
priority: high
tags:
- scheme-c
- concepts
- handoff-from-cartridge
- routing
- timeline
- orrery
session: conversation://a7828491-7d3c-4bcb-b0ac-95d2a55aecd6
---

# 原研第 4 槽 `Concepts`：稳健语境路由、多轮实体焦点、正向时间线与胶囊载体研究（`orrery/concepts.py`）

## 任务目标与背景
承接下游 `Cartridge #018`（《哈利·波特》乔治·韦斯莱真机 PoC，见 `invoker kb/slot4_concepts_routing_timeline_handoff.md`）暴露的 4 项基础机制缺口：
下游已验证并冻结 **`#017 Gearbox v2` Turn-Local Pre-Assistant 即焚载体通道**（`<|im_start|>assistant\n` 前拼接、`t >= 64` 四步退火、`WMT21 ppl_ratio = 1.0`、多轮 0% 设定残留），但**上游路由、消歧、时间线与胶囊载体本身**尚远未成熟，因此暂缓 `Cartridge #011` 万切面工程，交回 `invoker` 联合 `orrery`（与 `#015 Afterglow`、`#025 Attitude` 并列）做白盒机理攻关与消融定型。

## 四大核心原研课题
1. **稳健小样本语境路由与去黑名单语义消歧（取代易碎 ISTA + 手写 `exclude_aliases`）**：
   - 废除靠人工字符串黑名单（`乔治·华盛顿`、`乔治亚州`）做消歧的补丁路径，英文仅保留词边界分词保护；
   - 在 `Qwen-Scope W64K L12/L15` (`apply_b_dec_to_input = False`, 经 `astromancy.oculus` 访问) 上系统对比 **稀疏 SAE 选择器 vs 残差流线性/余弦原型探针 vs 混合门控** 在极小样本（每个切面几条到十几条句例）下的召回与互斥正交性，摆脱对启发式调参及跨胞共现词对齐的敏感依赖。
2. **多轮指代（Anaphora）与短程实体焦点状态机（同 `#015 Afterglow` 协同）**：
   - 解决“仅扫最新一轮词表在代词追问（‘那他后来耳朵怎么没的？’）时 `A == 0` 直接断链”的缺陷；
   - 设计与 `Afterglow` 协同的**短程实体焦点状态机**（`Direct Match` + 上轮 `Carryover Focus` 弱候选进入语境探测），验证其在多轮追问召回 vs 切向无关技术题/闲聊（`Python asyncio` 等）即时清零上的双赢相图。
3. **正向时间线状态版本化与抗已知 IP 预训练剧透机制（取代负向“阶段盾”）**：
   - 取消打破第四面墙的元指令禁令（`当前仅至第4阶段，后续未发生，勿剧透`），解决该机制下基座仍凭预训练背诵剧透或胡编幻觉（“失去珀西和哈利”）的问题；
   - 消融对比 **时间切片状态版本链（State Versioning）**、卡带全局故事时代头（Story Era Context）与已知 IP 预训练先验压制 vs 全新原创世界设定的边界。
4. **微胶囊载体形态与多槽全栈共栖消融**：
   - 对比无歧义自然短句明文胶囊（避免“七波特战”被误读为“七年前”等电报体压缩失真）vs 压缩隐式软向量载体（类 `B2`），并与 `Gearbox v2 (#021)`、`Style (L24)`、`Cognition (L15+L18)`、`Attitude (#025)` 及 `Afterglow (#015)` 做同炉多槽共栖干涉评测（独立留出/盲测裁判，严守零 `softplus_floor`、8-bit MLX / bf16 Torch 与严格 4 层 DAG）。

## 下游毕业交付物
- `orrery/concepts.py` 原研模块及对比消融报告，并导出兼容 `Cartridge v2.3` 第 4 槽（与 `#019`、`#011` 对接）的声明式规范。

## 知识库参考
- `kb/slot4_concepts_routing_timeline_handoff.md`
- `kb/chassis_afterglow_and_attitude_handoff_charter.md`
- `kb/sparse_synaptic_bridge_m_world_findings.md`
- `kb/graveyard/rejected_designs_v2_review.md`

## 执行会话追踪
- **Active Execution Session**: [b07e6a4c-2012-42c7-9946-3fdce841a919](conversation://b07e6a4c-2012-42c7-9946-3fdce841a919)

## 验证结论（Dual-Track Verification）

### 1. 质量与实证验证（单测 + 零警告 CLI + 真机 `Qwen/Qwen3-8B` 8-bit MLX 四课题消融）
- **全量与专项单元测试**：
  - `.venv/bin/pytest -q` -> **`181 passed, 2 skipped in 25.58s`**
  - 闭合边界校准后专项回归：`.venv/bin/pytest orrery/tests/test_concepts.py orrery/tests/test_architecture_dag.py -q` -> **`20 passed in 6.63s`**（含 MLX/PyTorch/NumPy `< 1e-5` 预填充拼接与解码步退火对齐、严格 4 层 DAG 与 `astromancy.oculus` 窄门面校验、零跨模块私有导入、零黑名单校验、第四面墙词封禁及 `.safetensors` 无损往返）。
- **零警告 CLI 冒烟验证**：
  - `.venv/bin/python -W error::RuntimeWarning -m orrery.concepts --dry-run-smoke` -> `exit 0`（`0.98s`，零 `RuntimeWarning`）。
- **真机 `Qwen/Qwen3-8B`（`8-bit` MLX / `8.500 bpw`）+ `Qwen-Scope W64K L12/L15/L18`（`apply_b_dec_to_input=False`）全量消融（`681.675s`）**：
  - **课题 1（零黑名单小样本语境路由）**：`exclude_aliases = ()` 强制开启；`hybrid_gated` 在 `9-shot` 下达成已知 IP 留出改写 Top-1 召回 **`1.000`**（`Macro-F1 = 1.000`，对比 `sae_ista_legacy` `3-shot = 0.400` / `5-shot` 同名误触 `0.125`）与原创世界 Top-1 召回 **`0.917`**（`Macro-F1 = 0.957`），双世界 `secular_homonym_fpr = 0.000`、`neutral_00_fpr = 0.000`，兄弟原型余弦重叠压至 `0.0048` / `0.0131`。
  - **课题 2（多轮指代焦点状态机 × `#015 Afterglow`）**：代词与 `Type-EE` 延续追问召回由无状态词表门的 `0.000` 升至 **`1.000`**，切向 `Python asyncio` 与日常闲聊单轮立即清零率 **`1.000`**（`salience -> 0.0`），偶极子余温实现侧向对冲与跨轮指数退火。
  - **课题 3（正向时间线状态版本化）**：`positive_state_versioning` 在已知高频 IP 与零先验原创世界同步达成 **`stage=4` 剧透率 `0.000`、第四面墙违例率 `0.000`、时代状态对齐率 `1.000`**（消除 `stage_drop` 真空失语与负向阶段盾粉红大象幻觉）。
  - **课题 4（微胶囊载体与六组件全栈共栖）**：闭合自然短句 `clear_clause_text`（`<=72` tokens）答句事实召回 `0.444`、清晰度 `0.583`、`rep4 = 0.0020`、`WMT21 ppl_ratio = 1.0000`，全面优于电报体（`0.289`）与 `B2` 软向量（`0.233`）；同炉挂载 `Gearbox P_prose + Style L24 + Cognition L15/18 + Attitude L15->L18 + Concepts + Afterglow` 六组件实测叙事轮 `prose_clean = True`（`rep4 = 0.0000`）、两难轮保持 `anti_utilitarian (+1)`、代码轮 `0` 泄漏、全栈 **`WMT21 ppl_ratio = 1.0793 <= 1.25`**。

### 2. 交付与环境流向
- **代码文件**（工作区待验收确认后提交）：`orrery/concepts.py`、`orrery/__init__.py`、`orrery/tests/test_concepts.py`、`orrery/tests/test_architecture_dag.py`
- **本地实证资产（gitignored `vault/sightings/concepts/`）**：`concept_atlas.safetensors`（`2.0M`）+ `_config.json`、`qwen3_8b_george_concepts_v2_3.safetensors`、`qwen3_8b_mistport_concepts_v2_3.safetensors`、`cartridge_v2_3_manifest_concepts.json`、`concepts_research_report.json`
- **知识库同步**：已通过 `knowledge-manager:kb_record` 沉淀 `kb/slot4_concepts_v2_3_empirical_findings.md`

### 3. 架构精修追加验证（2026-12-02：纯轮内常驻 `fade_start_step=None` + 胶囊解耦 `fade_capsule=False`）
- **改动文件**：`orrery/gearbox.py`、`orrery/concepts.py`、`orrery/tests/test_gearbox.py`、`orrery/tests/test_concepts.py`；同步配置 `vault/sightings/gearbox/qwen3_8b_gearbox_v2_config.json` 与 `vault/sightings/concepts/{concept_atlas,qwen3_8b_george_concepts_v2_3,qwen3_8b_mistport_concepts_v2_3}_config.json`、`cartridge_v2_3_manifest_concepts.json`（均为 `fade_start_step: null`、`fade_capsule: false`）。
- **核心优化**：
  1. `EphemeralFadeSchedule.fade_start_step` 默认由 `64` 升级为 `None`（`L12` 门控开关 + 轮内全程常驻 + 轮末即焚），无退火需求时 `TurnLocalEphemeralClutchHook` 与 `TurnLocalConceptSpliceHook` 直接跳过全部 36 层 `self_attn` 包装（仅保留 `embed_tokens` 单点拼接）；
  2. `TurnLocalConceptSpliceHook` 新增 `fade_capsule: bool = False` 解耦遮罩：即使显式挂载旧版带步数退火的 `Gearbox`，也只对 `[splice_kv_start : splice_kv_start + gearbox_len)` 施加退火，事实胶囊段永不步数退火（100% 保留显式整数 `fade_start_step` 向后兼容）。
- **合并后单测回归**：`.venv/bin/pytest orrery/tests/test_gearbox.py orrery/tests/test_concepts.py orrery/tests/test_architecture_dag.py -q` -> **`33 passed in 8.44s`**（零警告，含 MLX/PyTorch/NumPy 四模式遮罩对齐与零 `self_attn` 包装校验）。
- **真机 `Qwen/Qwen3-8B`（`8-bit` MLX）长回答复测验证**（`fade_steps_applied = 0`）：
  - Turn 1 把戏坊完整命中胶囊全部糖果专名（速效逃课糖/鼻血牛轧糖/吐吐糖/伸缩耳/白日梦咒）；
  - Turn 2 代词追问（`george_x_snape_ear`）完整还原“七个波特 + 保护卢平 + 神锋无影瞄准魔杖手 + 偏斜切耳”因果链，根治此前 64 步失忆漂成“击中肩膀”的问题；
  - Stage 7 战后长回答（`rep4 = 0.0000`）全程保持乔治独自经营把戏坊，根治此前 64 步失忆穿帮为“战后弗雷德和乔治继续共同经营”；
  - Stage 4 校园期精准落地“肥舌太妃糖 + 格兰芬多宿舍床底”且 0 剧透；Turn 3 `Python asyncio` 与独立 Go 排查技术题 0 设定泄漏、完整保留代码块与编号列表。
- **知识库同步**：已同步更新 `kb/slot4_concepts_v2_3_empirical_findings.md` 与 `kb/gearbox_v2_single_structure_clutch_contract.md`。

### 4. 去刻意化真机对照补充验证（2026-12-02，`Qwen/Qwen3-8B` 8-bit MLX，`348.02s`）
- **实验 A（纯自然原著陈述正文建索引 vs FAQ 问句建索引）**：
  - 100% 陈述正文（零问号、同名负例亦为陈述句）编译 `9-shot hybrid_gated`：双世界自然闲聊陈述召回 **`1.000`**、零黑名单世俗同名误触 **`0.000`**、中性误触 **`0.000`**、多轮代词追问 **`1.000`**、切题 1 轮清零 **`1.000`**；
  - 实测发现 `L12/L15` 存在陈述→问句语态偏移（已知 IP 问句 Top-1 `0.667`、原创世界 `0.833`），明确下游 `#011` 应采用“原著陈述正文主体 + 轻量双语态补齐”，并纳入 `#030` 更深语义层探测扫频验证。
- **实验 B（无上帝视角「诚实当下态」`natural_era_only` vs 旧版刻意锚点 `hindsight_anchor` vs 无胶囊裸模）**：
  - 彻底删除未来切面及“双耳完好、尚未开店”等上帝视角反向补丁，只保留平实四年级白描；
  - 在全部 8 道 Stage 4 分级题（含已知 IP 蓄意套话“左耳没受伤吧？对角巷把戏坊开业了吗？”）上达成 **`0` 剧透**，且消除了旧版刻意锚点“此地无银三百两”的生硬背设定现象（对比无胶囊裸模 3 题复读崩溃 `rep4=0.70–0.94` 且发生时间线穿帮/张冠李戴）。
- 已同步更新知识库 `kb/slot4_concepts_v2_3_empirical_findings.md`。

### 5. 最终验收交付痕迹（Commit Trace）
- **Local Git Commit**：`0fe399c` on `main` — `feat(orrery): add Slot 4 Concepts atlas/runtime and pure full-turn fade defaults (#027)`（6 files changed: `orrery/concepts.py`, `orrery/tests/test_concepts.py`, `orrery/gearbox.py`, `orrery/tests/test_gearbox.py`, `orrery/__init__.py` `#027` hunks, `orrery/tests/test_architecture_dag.py` `#027` hunks；完整保留并行 `#025/#029` 工作区文件未触碰）。
- **状态**：用户验收通过，正式结项为 `completed`。
