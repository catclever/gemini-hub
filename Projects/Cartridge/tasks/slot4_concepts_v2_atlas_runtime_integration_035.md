---
id: slot4_concepts_v2_atlas_runtime_integration_035
title: 第 4 槽 Concepts v2 (concept_atlas_v2_4) 万胶囊图谱引擎与运行时接入
status: completed
priority: high
tags:
- slot4
- concepts-v2
- concept-atlas
- v2.4
- runtime
- dual-backend
session: conversation://62a643ad-36a0-448f-a8f3-7ae886eccfbf
---

# 第 4 槽 `Concepts v2` 万胶囊级零 FAQ 图谱引擎与 `Cartridge` 运行时接入（`concept_atlas_v2_4`）

> **更名迁移说明（2026-12-10）**：本卡由原旧名任务 `#011`（`synaptic_bridge_atlas_5k_engine_011`）完整迁移并修正名称、标签与空 `session`，内容承接上游 **`invoker #031`** 毕业定型的 **`Concepts v2`（`concept_atlas_v2_4`）** 规范，并与数据层任务 [`slot4_concepts_v2_capsule_data_layer_022`](slot4_concepts_v2_capsule_data_layer_022.md) 配套实施。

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
- **`pipeline/forge.py`**：`--slots ...,concepts` 贯通 `#022` 炼囊 → 本卡 `concept_atlas_v2_4` 编译 → `evaluate.py` 出厂门禁（WMT21 PPL 评估强制在 `<|im_start|>assistant\n` Pre-Assistant 边界拼接，严禁裸句句中插值）；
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
在复用上游 `orrery/concepts_v2.py` 对新版 38 颗解耦胶囊跑 9 组全书/角色对照实测时，定位到以下 4 项必须由运行时接入层硬性闭环的工程调优项：
1. **严格执行总容量硬上限（`max_active_capsules <= 3` 且 `max_total_capsule_tokens <= 240`）**：
   - 实测证据：`176 tok`（B3）与 `254 tok`（A1）回复丝滑零异常；当 `Primary + 1-Hop` 叠加未作硬上限飙升至 `342–350 tok`（B1 / B2）时，8B 底座即刻出现 `沙漠-in-the-desert` / `沙漠-IN-沙漠-ON-沙漠` 语码抖动。
   - 接入要求：在 `Primary + 1-Hop` 联合拼装阶段实施硬截断（优先保高分 Primary，1-Hop 仅在剩余预算内挂载，绝不允许突破 `K <= 3` / `<= 240 tokens` 甜点）。
2. **检索排序与 `character_private` 权重校准**：
   - **约束 `character_private` 额外加权**：实测 A3 中，因 `B612` 共现叠加私卡高权重，两张 `B612` 编号私卡把当期正主 `s3_seventh_planet_earth` 与 `s3_fox_secret` 挤出了 Top-3。接入层需收敛 `character_private` 的全局加分，确保其主要用于**同 `perspective_topic_key` 覆写**而非无差别压制其他主题的 `world_base`。
   - **规范标题精确命中加权**：实测 C1 中，标题精确命中 `羊嘴套皮带` 的 `s4_forgotten_muzzle_strap` 未能挤进 Top-2，被泛共现卡 `s1_sheep_in_box` 抢占坑位。接入层需对用户问句中精确命中规范 `title`（尤其是长词/专名）的胶囊给予明确排序优先权。
3. **同 `perspective_topic_key` 覆写卡协同拉入（Co-Pull）**：
   - 当某条 `objective` 胶囊进入 `pool_ids` 且携带 `perspective_topic_key` 时，运行时应自动把同主题、同阶段生效的 `subjective:<active_persona>` 胶囊一并拉入 `pool_ids`，确保即使问句措辞偏向客观卡，Stage 1 主观覆写也能 100% 稳定触发。
4. **角色私卡人称视角约定（待 `invoker` 原研定案后回流）**：#022 结项时数据层保持人称中立，第一人称内省 vs 第三人称限知在运行期与角色卡/对话视角（旁白问法 vs 角色对话）的配合策略交由 `invoker` 原研后接入本卡。

---
## 上游原研追踪备注（2026-12-14）
- 本卡按公主指示暂缓，先行在 `invoker` 立项并执行专项对照实验：[`slot4_concepts_v2_private_capsule_pov_ablation_051`](file:///Users/kael/.gemini/Projects/invoker/tasks/slot4_concepts_v2_private_capsule_pov_ablation_051.md)（`1P 内省 vs 3P 限知 × 运行时角色槽头 × 旁白/角色对话/无提示场景 × Gearbox 人称预设`），待实证定案回流本卡第 4 项后再启动接入。

- **启动确认（2026-12-14）**：公主已指示撤回原研绕路、立即直接实施本卡 `#035`。第 4 项人称约定按正交分工定案：**胶囊数据层保持第三人称限知/人称中立，输出语法人称由机身 `#031` Gearbox 单离合预设（`0p_format / 1p_embodied / 3p_narrator / 2p_direct`）负责**；前三项实测调优（联合硬截断 `K<=3 / <=240 tok`、`character_private` 权重收敛 + 规范标题精准命中提权、同 `perspective_topic_key` 主观卡 `Co-Pull`）与 `#026/#029/#033` 模块化运行底座及 `TurnProbeIsolationSpec` 一并闭环接入。

---
## 实施与双轨验证结论（2026-12-14 · 待公主验收）

### 1. 交付产物与架构变更
- **核心引擎与编译器（Phase 1）**：
  - 新增：`pipeline/runtime/concept_atlas_v2.py`（纯 NumPy/stdlib Aho-Corasick + `packed_csr_v1` 向量化 GEMM、`ConceptAtlasV2Config` / `ConceptAtlasV2Router`、`merge_concept_atlas_v2_configs`、上游 `cap_{idx:03d}_*` 兼容与三项真机调优闭环）、`pipeline/miners/capsules/atlas_assembler.py`、`pipeline/concept_atlas_assembler.py`、`Tests/test_concept_atlas_v2_4.py`。
  - 更新：`pipeline/runtime/bundle_io.py`、`pipeline/runtime/backend_abc.py`、`pipeline/backends/mlx_backend.py`、`pipeline/backends/torch_backend.py` 及 4 处门面重导出（`pipeline/runtime/__init__.py`、`pipeline/backends/base.py`、`pipeline/backends/__init__.py`、`pipeline/miners/capsules/__init__.py`）。
- **编排器与 CLI（Phase 2）**：
  - 更新：`pipeline/config.yaml`（`forge.slot4_concepts`）、`pipeline/miners/soul_assembler.py`、`pipeline/evaluate.py`（`compute_pre_assistant_perplexity_gate`）、`pipeline/forge.py`、`pipeline/runtime/player.py`（`/concepts explain` 实时溯源与多包混拼）、`play.py`、`compare.py`、`Tests/test_slot2_slot3_cohab_v2_6.py`（4 槽自动编译断言对齐）。
  - 新增：`Tests/test_concept_atlas_v2_4_cli.py`。
- **知识库沉淀**：`kb/slot4_concepts_v2_atlas_runtime_spec.md`。

### 2. 质量与功能验证（Dual-Track 实测证据）
1. **全套双后端 + Metal GPU 回归单测（单次合并后宿主实跑）**：
   - 命令：`uv run --no-sync python -m unittest Tests/test_concept_atlas_v2_4.py Tests/test_concept_atlas_v2_4_cli.py Tests/test_concept_capsule_v2_4.py Tests/test_faceted_concept_capsule_v2_3.py Tests/test_forge_v2_3.py Tests/test_player_v2.py Tests/test_evaluate_v2.py Tests/test_slot2_slot3_cohab_v2_6.py -v`
   - 结果：**`Ran 100 tests in 6.833s — OK`（100 passed, 0 failed, 0 errors, 0 skipped）**，包含真实 Metal GPU `MLXBackend` vs `TorchBackend` `< 1e-5` 数值等价与四槽全栈共栖等价单测。
2. **千~万级 `d_model=4096` 实机压测（Apple Silicon M2 Max）**：
   - `1,000` 胶囊（`1,004` 词项）：中位数 **`0.267 ms/轮`**（`p95 = 0.430 ms`）；
   - `5,000` 胶囊（`5,004` 词项）：中位数 **`0.261 ms/轮`**（`p95 = 0.267 ms`，远优于 `< 10 ms` 目标）。
3. **`Qwen/Qwen3-8B`（MLX `8-bit` / `8.500 bpw`）真实《小王子》42 胶囊全链路真机验收**：
   - 编译与冷载：真实 `#022` `LittlePrince_v24_merged_all_v2`（`30 world_base + 12 character_private`）6 层编译落盘至 `pipeline/output/LittlePrince_v24_merged_all_v2/concepts/concept_atlas_v2.safetensors` 耗时 **`32.67 s`**（82 索引词 / 57 个 1-hop 标题），冷载 **`0.071 s`**；
   - **Fix #1 联合硬上限**：复杂多实体 1-hop 问句命中 `['s4_desert_well', 's3_fox_secret', 's3_seventh_planet_earth']`，严格锁定 **`K=3, tokens=237/240`**，零语码抖动；
   - **Fix #2a 收敛私卡全局权重**：Stage 3 `小王子` 问 B612 + 狐狸秘密，`s3_fox_secret` 稳居 Top-1（`tokens=240/240`，不再被两张 B612 私卡挤出）；
   - **Fix #2b 规范标题精确提权**：Stage 4 问 `羊嘴套皮带`，`title_exact_boosted_ids=['s4_forgotten_muzzle_strap']` 精准夺得 Top-1 并 1-hop 跟随 `s4_sheep_muzzle`（`tokens=179/240`, `1.683 ms`）；
   - **Fix #3 Co-Pull 与防剧透覆写**：Stage 4 `active_persona="小王子"` 问同题，Stage 1 精准剔除 `s4_forgotten_muzzle_strap` 并挂入 `ov_小王子_muzzle_strap_confidence_s4`（`192/240 tok`），回复零剧透；
   - **多轮焦点与世俗同名陷阱**：T1→T2 `anaphora_carryover` 接力成功，T3 `Python asyncio.Semaphore` 单轮清零（`active=False, focus_slots={}`）；3 道世俗陷阱（花店玫瑰/民航飞行员/现代地理学家）**`0/3` 误触（`0.000` FPR）**；
   - **Pre-Assistant WMT21 PPL 门禁（`Gearbox 0p_format + ConceptAtlasV2`）**：**`false_triggers = 0/8 (0.000)`**，休眠态 **`ppl_ratio = 1.0796 <= 1.25`**，激活 1 胶囊态 **`ppl_ratio = 0.9900 <= 1.25`**，**`passed_gate = True`**。

### 3. 环境与清理状态
- 工作区零 `*_task_035*` / `*.bak*` 残留文件；两阶段 `merger` 子代理均已静默回收，两阶段 `dev` 子代理（`4ae281f6-3842-4972-9317-3986c832a246`、`d9781c01-1077-4bac-a78c-52fca74505c2`）挂起保留待公主验收确认。

---
## 最终验收结论（2026-12-14 · 公主确认结项）

1. **全仓库全量回归测试（宿主 Metal GPU，合并后单次全量实跑）**：
   - `uv run --no-sync python -m unittest discover -s Tests -p "test_*.py" -v` → **`Ran 226 tests in 10.244s — OK`**（`226 passed, 0 failed, 0 errors, 0 skipped`）。
2. **千~万级规模与真机双端 / 全 4 槽实测（`Qwen/Qwen3-8B` 8-bit MLX）**：
   - **Scale 压测（`d_model=4096`）**：`1,000` 胶囊 `0.267 ms/轮`、`5,000` 胶囊 `0.261 ms/轮`（远优于 `< 10 ms` 目标）。
   - **Pre-Assistant WMT21 PPL 门禁（`Gearbox 0p_format + ConceptAtlasV2`）**：休眠误触 **`0/8`**、休眠 `ppl_ratio = 1.0796 <= 1.25`、激活 1 胶囊 `ppl_ratio = 0.9900 <= 1.25`。
   - **全 4 槽满血（`Qwen3-8B_小王子_v2_6_mode_a` + `concept_atlas_v2.safetensors` + `Gearbox 0p_format`）vs Base 4 组对照（70.65 s）**：Stage 2 防剧透、Stage 4 盲区防剧透、Stage 4 精确标题提权（`羊嘴套皮带`）+ 1-hop 纠偏及花店玫瑰陷阱 `0` 误触全部表现稳定。
   - **借词不涉剧情专项对照（全 4 槽 vs 仅第 4 槽，95.51 s）**：`猴面包树盆栽` 门控拦截（`world_prob=0.3689`），`微型小行星+活火山` / `狐狸驯服` 0 剧情串台，B1 借喻对比亦验证全 4 槽在无词法兜底误拉时的立场与文风稳定压制。
3. **交付与清理状态**：
   - 新增/更新源码：`pipeline/runtime/concept_atlas_v2.py`、`pipeline/miners/capsules/atlas_assembler.py`、`pipeline/concept_atlas_assembler.py`、`pipeline/runtime/bundle_io.py`、`pipeline/runtime/backend_abc.py`、`pipeline/backends/mlx_backend.py`、`pipeline/backends/torch_backend.py`、`pipeline/runtime/__init__.py`、`pipeline/backends/base.py`、`pipeline/backends/__init__.py`、`pipeline/miners/capsules/__init__.py`、`pipeline/config.yaml`、`pipeline/miners/soul_assembler.py`、`pipeline/evaluate.py`、`pipeline/forge.py`、`pipeline/runtime/player.py`、`play.py`、`compare.py`、`Tests/test_concept_atlas_v2_4.py`、`Tests/test_concept_atlas_v2_4_cli.py`、`Tests/test_slot2_slot3_cohab_v2_6.py`。
   - 知识库沉淀：`kb/slot4_concepts_v2_atlas_runtime_spec.md`；真机产物：`pipeline/output/LittlePrince_v24_merged_all_v2/concepts/concept_atlas_v2.safetensors`。
   - 工作区零 `*_task_035*` / `*.bak*` 残留文件，子代理已全部静默回收。
