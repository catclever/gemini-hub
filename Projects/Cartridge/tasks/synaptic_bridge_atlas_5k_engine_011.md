---
id: synaptic_bridge_atlas_5k_engine_011
title: 万桥级突触桥图谱引擎（SynapticBridgeAtlas：共享字典池 + 词表/潜空间双模门控 + CSR 倒排剪枝）
status: backlog
priority: high
tags:
- scheme-a
- v2.2
- synaptic-bridge
- 5k-scale
- dual-backend
session: conversation://f9b84d0b-707f-4afb-8c8e-c591f0856a77
---

# 第 4 槽 `Concepts v2` 万胶囊级零 FAQ 图谱引擎与 `Cartridge` 运行时接入（`concept_atlas_v2_4`）

> **重写定案说明（2026-12-03）**：原基于旧 `v1 / #018` 的 `Type-EF/EE`、`anchor_aliases`、`<=30字` 电报体微胶囊与 `L12/L15` SAE 传感器池设计已全面作废；现依据上游 **`invoker #031`** 毕业定型的 **`Concepts v2`（`concept_atlas_v2_4`）** 规范重写本卡，并与数据层任务 [`slot4_concepts_v2_capsule_data_layer_022`](slot4_concepts_v2_capsule_data_layer_022.md) 配套实施。

## 任务目标与背景
1. **承接上游 `invoker #031` 毕业规范**：对接 [`invoker/kb/slot4_concepts_v2_4_empirical_findings.md`](file:///Users/kael/.gemini/Projects/invoker/kb/slot4_concepts_v2_4_empirical_findings.md) 与声明式契约 [`cartridge_v2_4_manifest_concepts.json`](file:///Users/kael/workbench/magician/vault/sightings/concepts_v2/cartridge_v2_4_manifest_concepts.json)，将自索引原子多胶囊编译与运行时正式接入 `Cartridge`（替换旧 `pipeline/faceted_concepts.py` 的脆弱小样本 `Type-EF/EE` 路径）。
2. **支撑千~万级开放复用生态**：无需手工触发词、无需 FAQ 问例、无需黑名单，支持**全书底包（`world_base`）+ 角色私卡（`character_private`）+ 社区共创（`community_addon`）**自由混拼编译与低延迟检索（`<= 240 tokens` / `K <= 3` 物理容量甜点）。
3. **继承冻结的底层物理通道与红线**：保留 `#018 / #017` 验证的 Turn-Local Pre-Assistant 拼接通道，同步升级为纯轮内常驻默认（`fade_start_step = None`, `fade_capsule = False`，无退火需求跳过 36 层 `self_attn` hook），严守 `8-bit MLX / bf16 Torch`（禁 `4-bit`）、`apply_b_dec_to_input = False`、零 `softplus_floor` 与 `WMT21 ppl_ratio <= 1.25`。

---

## 实施要点

### 1. `concept_atlas_v2_4` 协议与多卡包混拼加载（`pipeline/backends/base.py`）
- 升级卡带 Schema 与加载器支持 `format = "concept_atlas_v2_4"`（`concepts/concept_atlas_v2.safetensors` + `concepts/concept_atlas_v2_config.json`）：
  - 存储每层 `MoodCalibrationBank`（`mu_decl`, `mu_interrog`, `mu_all`, Rank-3 SVD `mood_basis`）、包级 Woodbury Fisher 世界域门控参数（`world_dir_{raw,dual}`, `world_bias`, `world_scale`, `sim_deadzone`）、每胶囊多层 chunk/view 向量与 `proto_vec`，以及 `AutoTermIndex` 倒排索引与唯一规范标题 1-hop 正则表；
  - 重载强制校验：非空 `exclude_aliases`、第四面墙禁令词（`FORBIDDEN_FOURTH_WALL_SPOILER_PHRASES`）或 `apply_b_dec_to_input = True` 均直接抛 `ValueError`；
  - 支持加载期或编译期合并多来源胶囊包（`character_private > world_base > community_addon`）。
- 保留对已有 `v2.1/v2.2/v2.3` 存量卡带的读取兼容。

### 2. 零 FAQ 自索引编译器（升级 `pipeline/concept_atlas_assembler.py`）
- **输入**：直接消费 `#022`（`slot4_concepts_v2_capsule_data_layer_022`）产出的标准 `AtomicCapsuleSpec` 数据包；
- **单前向多层捕获与纯残差域门控**：
  - 默认捕获 `probe_layers = [12, 15, 18, 20, 22, 24]`（脱离 `Qwen-Scope W64K` 在 `L20+` 崩坏天花板）；主战融合层 `L18+L22`，强先验 IP 严格零误触优先可选纯残差 `single_L24`；
  - 仅用通用中性陈述/疑问配对（零小说词）构建 `MoodCalibrationBank`，仅用全包正文块 vs 领域无关世俗负例 + 通用中性双语态句拟合包级 Woodbury Fisher `world_dir` 与负例锚定死区 `sim_deadzone`（编译期零接触任何留出同名陷阱）。
- **全正文平等自索引 & 自动粒度发现**：
  - 构建 `AutoTermIndex`（标题与正文提及配角如“卢平”平等入池，零词法打折；拉丁词边界 + CJK 裸子串）；另生成无共享短名碎片的唯一规范标题正则用于 1-hop 扫描；
  - 自动发现 `overview -> subsumed_child_ids` 包含图谱并导出 `manifest.json["concepts"]`。

### 3. 双后端运行时五段流水线与共拼通道（`pipeline/backends/{mlx_backend,torch_backend}.py`）
1. **隔离切窗与平等初筛**：仅抽取最新一轮 `<|im_start|>user` 窗口隐状态（跳过 BOS Sink `[0, 1]` 与奇异点），全正文平等命中入池；
2. **双语态去偏与白盒域门控**：`dual_mood_centered (L18+L22)` 或 `single_L24` 门控；冷启动 `world_prob >= 0.50`，若处于**活跃焦点槽 + 含指代/时间衔接词 + 无技术否决词**放宽至 `eff_world_prob_min = 0.35`（仍守 `best_pool_sem >= sim_deadzone`）；未命中或遇技术/世俗信号 $O(1)$ 短路；
3. **三阶段动态吸收（`DynamicCapsuleAbsorber`, `hybrid_mmr_granularity_perspective`）**：
   - Stage 1 主观视角覆写（`subjective:<persona_id>` 自动剔除同主题 `objective`）；
   - Stage 2 宽问/细问粒度适配 & 抑制未点名父概览吞并明确具名子卡；
   - Stage 3 复合余弦+实词覆盖 MMR 去重（`duplicate_absorb_threshold = 0.50` 严格限定仅作用于 `community_addon`，同级与底包保持 `>= 0.78`）+ 单主题后排严门槛（未引入新点名实体的陪跑胶囊须 `>= max(0.90*top1, top1 - 0.05)`）；
4. **受控 `< 0.1ms` 1-hop 跟随（`semantic_gated_1hop`）**：
   - 强制 `max_depth == 1`、`max_1hop_capsules = 2`、`max_1hop_tokens = 180`，自动跳过用户原话已提词；**禁止使用条件 NLL `prior_novelty` 作硬否决**（避免中文构词透明性混淆）；
5. **3 槽焦点状态机 & 无列表短行 Turn-Local 共拼**：
   - `MultiSlotFocusStateMachine`（`max_focus_slots = 3`, `salience_decay = 0.72`）支持多实体接力与 1 轮切题清零，可选发射 `afterglow_impulse`；
   - 格式化为 `structured_slot_lines`（`【当前场景档案】\n【标题】正文`，禁用列表符以保护 `Gearbox P_prose`），限幅 **`max_active_capsules = 3`, `max_total_capsule_tokens = 240`**，按 `["gearbox_p_prose_optional", "concept_v2_capsules"]` 拼于 `<|im_start|>assistant\n` 前（`fade_start_step = None, fade_capsule = False`）。

### 4. `forge.py` / `play.py` / `compare.py` 集成与千~万级规模压测
- **`pipeline/forge.py`**：`--slots ...,concepts` 贯通 `#022` 炼囊 → `#011` `concept_atlas_v2_4` 编译 → `evaluate.py` 出厂门禁（WMT21 PPL 评估强制在 `<|im_start|>assistant\n` Pre-Assistant 边界拼接，严禁裸句句中插值）；
- **`play.py` / `compare.py`**：支持 `--concept_atlas`、`--concept_stage <N>`、`--concept_persona <id>`、`--concept_router`、`--concept_1hop` 及 `/concepts explain` 实时溯源面板（打印命中胶囊、吸收/覆写/1-hop 决策、焦点槽位与 token 统计）；
- **千~万级规模与双后端压测**：构建 1,000–5,000 胶囊混合压测池，验证向量矩阵打分与正则扫描延迟（目标 `< 10ms` / 轮）、MLX `8-bit` 与 PyTorch `bf16` `< 1e-5` 数值等价、`K<=3` 跨实体零串台、`0.000` 世俗同名误触及全栈 `WMT21 ppl_ratio <= 1.25`。

---

## 知识库参考
- [`invoker/kb/slot4_concepts_v2_4_empirical_findings.md`](file:///Users/kael/.gemini/Projects/invoker/kb/slot4_concepts_v2_4_empirical_findings.md)
- `kb/slot4_concepts_poc_findings_and_invoker_handoff.md`
- `kb/two_engine_chassis_and_four_slot_charter.md`
- `kb/gearbox_v2_single_clutch_contract.md`

---

## 交付验收清单
- [ ] `pipeline/backends/base.py` 完成 `concept_atlas_v2_4` 序列化、多卡包混拼及零黑名单/第四面墙强制校验；
- [ ] `pipeline/concept_atlas_assembler.py` 接入 `#022` 数据包，完成零 FAQ 自索引、`MoodCalibrationBank` 与 `L18+L22`/`L24` Woodbury 域门控编译；
- [ ] `mlx_backend.py` / `torch_backend.py` 跑通五段在线推理流水线、纯轮内常驻共拼与 `< 1e-5` 双端等价单测；
- [ ] `forge.py`、`play.py`、`compare.py`（含 `/concepts explain`）集成并在 `Qwen/Qwen3-8B`（8-bit MLX）上通过千胶囊压测、跨视角防剧透、1-hop 原创防幻觉及 `WMT21 ppl_ratio <= 1.25` 真机验收。

---

## 真机实测追加待办（来自 `#022` 《小王子》`Qwen/Qwen3-8B` 8-bit MLX 两阶段解耦实测，2026-12-06）
在复用上游 `orrery/concepts_v2.py` 对新版 38 颗解耦胶囊跑 9 组全书/角色对照实测时，定位到以下 3 项必须由 `#011` 运行时接入层硬性闭环的工程调优项：
1. **严格执行总容量硬上限（`max_active_capsules <= 3` 且 `max_total_capsule_tokens <= 240`）**：
   - 实测证据：`176 tok`（B3）与 `254 tok`（A1）回复丝滑零异常；当 `Primary + 1-Hop` 叠加未作硬上限飙升至 `342–350 tok`（B1 / B2）时，8B 底座即刻出现 `沙漠-in-the-desert` / `沙漠-IN-沙漠-ON-沙漠` 语码抖动。
   - 接入要求：在 `Primary + 1-Hop` 联合拼装阶段实施硬截断（优先保高分 Primary，1-Hop 仅在剩余预算内挂载，绝不允许突破 `K <= 3` / `<= 240 tokens` 甜点）。
2. **检索排序与 `character_private` 权重校准**：
   - **约束 `character_private` 额外加权**：实测 A3（问“经过地球花园和狐狸的秘密之后，怎么看 B612 小行星上那朵独一无二的花”）中，因 `B612` 共现叠加私卡高权重，两张 `B612` 编号私卡把当期正主 `s3_seventh_planet_earth`（`独一无二的花`）与 `s3_fox_secret` 挤出了 Top-3。接入层需收敛 `character_private` 的全局加分，确保其主要用于**同 `perspective_topic_key` 覆写**而非无差别压制其他主题的 `world_base`。
   - **规范标题精确命中加权**：实测 C1（问“小羊嘴套和羊嘴套皮带留下了什么隐患”）中，标题精确命中 `羊嘴套皮带` 的 `s4_forgotten_muzzle_strap` 未能挤进 Top-2，被泛共现卡 `s1_sheep_in_box` 抢占坑位。接入层需对用户问句中精确命中规范 `title`（尤其是长词/专名）的胶囊给予明确排序优先权。
3. **同 `perspective_topic_key` 覆写卡协同拉入（Co-Pull）**：
   - 当某条 `objective` 胶囊进入 `pool_ids` 且携带 `perspective_topic_key` 时，运行时应自动把同主题、同阶段生效的 `subjective:<active_persona>` 胶囊一并拉入 `pool_ids`，确保即使问句措辞偏向客观卡，Stage 1 主观覆写也能 100% 稳定触发。

4. **角色私卡人称视角约定（待 `invoker` 原研定案后回流）**：#022 结项时数据层保持人称中立，第一人称内省 vs 第三人称限知在运行期与角色卡/对话视角（旁白问法 vs 角色对话）的配合策略交由 `invoker` 原研后接入 `#011`。
