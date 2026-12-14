---
title: Slot 4 Concepts v2 (concept_atlas_v2_4) 万胶囊图谱引擎与双后端运行时规范 (#035)
description: 定案 Cartridge Slot 4 Concepts v2 (concept_atlas_v2_4) 万胶囊图谱引擎（Aho-Corasick
  + packed_csr_v1 BLAS GEMM，5k 胶囊 0.261 ms/轮）、零 FAQ 编译器、三项真机排序/容量/Co-Pull 调优、双后端单次共拼隔离、Pre-Assistant
  WMT21 PPL 门禁及 play/compare /concepts explain 规范 (#035)。
date: '2026-12-14'
---

# 第 4 槽 `Concepts v2`（`concept_atlas_v2_4`）万胶囊图谱引擎与双后端运行时规范（`#035`）

> **来源任务**：[`slot4_concepts_v2_atlas_runtime_integration_035`](../tasks/slot4_concepts_v2_atlas_runtime_integration_035.md)  
> **上游原研与数据层**：`invoker #031`（`orrery/concepts_v2.py`）、`Cartridge #022`（`slot4_concepts_v2_capsule_data_layer_spec.md`）、`Cartridge #029/#031/#033`（`TurnProbeIsolationSpec` + Gearbox 人称单离合预设）

---

## 一、核心模块布局（遵循 `#026` 模块化架构）
1. **运行时核心引擎（`pipeline/runtime/concept_atlas_v2.py`）**：
   - 纯 NumPy + Python 标准库实现（零顶层 `mlx`/`torch` 导入），导出 `CONCEPT_ATLAS_V2_FORMAT_ID = "concept_atlas_v2_4"`、`ConceptAtlasV2Config`、`ConceptAtlasV2Router`、`AutoTermIndex`、`MoodCalibrationBank`、`DynamicCapsuleAbsorber`、`OneHopEntityFollower`、`MultiSlotFocusStateMachine`、`merge_concept_atlas_v2_configs`、`save_concept_atlas_v2_safetensors`、`load_concept_atlas_v2_safetensors`、`export_concept_atlas_v2_manifest_section`。
   - **紧凑万胶囊存储（`packed_csr_v1`）与上游兼容**：按层打包连续矩阵（`raw_chunks_L{l}`, `dual_chunks_L{l}`, `view_chunks_L{l}`, `*_offsets`, `proto_vecs`）仅需 $O(\text{layers})$ 个张量键，同时加载器透明兼容上游 `invoker` 逐胶囊 `cap_{idx:03d}_*` 格式。
   - **三项红线强校验**：构造、落盘与重载时发现非空 `exclude_aliases`、第四面墙禁令词（`FORBIDDEN_FOURTH_WALL_SPOILER_PHRASES`）或 `apply_b_dec_to_input = True`，直接抛 `ValueError`。
   - **万胶囊级低延迟引擎**：纯 Python Aho-Corasick 自动机（单遍 $O(|q| + \text{matches})$ 扫描 CJK 子串与 Latin 词边界词项及 1-hop 规范标题）+ 向量化 BLAS GEMM 打分 + Stage 3a 单 GEMM 冗余矩阵，实测 Apple M2 Max `d_model=4096` 下 **1,000 胶囊 `0.267 ms/轮`、5,000 胶囊 `0.261 ms/轮`**。
2. **零 FAQ 自索引编译器（`pipeline/miners/capsules/atlas_assembler.py` + `pipeline/concept_atlas_assembler.py`）**：
   - 直连 `#022` `ConceptCapsulePack`（支持多包 `merge_capsule_packs` 混拼），复用对称双后端 `extract_multilayer_activations` 单前向捕获 `probe_layers = [12, 15, 18, 20, 22, 24]`，拟合 `MoodCalibrationBank`（通用中性陈述/疑问配对，零小说词）与 Woodbury Fisher 世界域门控（通用世俗负例 + 中性句，零接触留出同名陷阱），自动发现 `overview -> subsumed_child_ids` 并导出 `concepts/concept_atlas_v2.safetensors` + `_config.json`。
3. **双后端统一共拼与隔离（`bundle_io.py`、`mlx_backend.py`、`torch_backend.py`）**：
   - 将 Gearbox `dial_layer` 与 Atlas `active_layers` 合并进**单次 `_capture_layers_partial_pass`**；
   - 输出直接接入 `build_turn_probe_isolation_for_routes`（`TurnProbeIsolationSpec.splice_span` 严格覆盖 `[Gearbox, Concept v2 Capsules]`，隔离 Slot 2 / Slot 3 探针），默认 `fade_start_step = None, fade_capsule = False`（完全跳过 36 层 `self_attn` 退火 hook）；
   - 保留对存量 `faceted_concept_pack_v1` 与未编译 `concept_capsule_pack_v2_4` 的 100% 向后兼容。

---

## 二、运行时四项工程定案（承接 `#022` 真机调优与 `#031` 正交分工）
1. **Primary + 1-Hop 联合硬上限（Fix #1）**：严格限定联合输出 `len(final_ids) <= max_active_capsules (3)` 且 `sum(tokens) <= max_total_capsule_tokens (240)`；优先保留高分 Primary，1-Hop 仅在剩余槽位与剩余 token 预算内挂载，根除 `340+ tok` 触发的 8B 双语语码抖动。
2. **检索排序校准（Fix #2）**：
   - 收敛 `character_private` 全局权重（取消跨主题无差别加分，使其聚焦同 `perspective_topic_key` 覆写，避免 `B612` 私卡挤掉 `狐狸的秘密`）；
   - 新增规范 `title` 精确命中加权（仅在通过世界域/死区门控后施加有界提权：`len 3–4` `+0.08`、`len >= 5` `+0.12`，使 `羊嘴套皮带` 稳定夺回 Top-1）。
3. **同 `perspective_topic_key` 协同拉入（Fix #3 · Co-Pull）**：当携带 `perspective_topic_key` 的 `objective` 胶囊进入 `pool_ids` 且已激活 `active_persona` 时，自动拉入同主题同阶段 `subjective:<active_persona>` 胶囊，保证 Stage 1 主观覆写稳定防剧透。
4. **人称正交分工（Fix #4）**：胶囊数据层保持第三人称限知/人称中立；输出语法人称（“我 / 他 / 你”）由机身 `#031` Gearbox 单离合预设（`0p_format / 1p_embodied / 3p_narrator / 2p_direct`）控制。

---

## 三、全栈编排与 CLI 入口
- **`pipeline/config.yaml`**：`forge.slot4_concepts` 托管 `probe_layers / fusion_layers / router_mode / one_hop_mode / max_active_capsules / max_total_capsule_tokens / fade_start_step / compile_atlas` 默认项；
- **`pipeline/forge.py`**：`--slots ...,concepts` 默认在模型加载后自动编译 `concept_atlas_v2_4`（`--skip_concept_compile` 可跳过），同步保留 `capsules.jsonl`，并走 Pre-Assistant WMT21 PPL 出厂门禁；
- **`pipeline/evaluate.py`**：新增 `compute_pre_assistant_perplexity_gate` 严格在 `<|im_start|>assistant\n` 边界评测休眠零误触率与激活态 `ppl_ratio <= 1.25`；
- **`play.py` / `compare.py` / `CartridgePlayer`**：支持 `--concept_atlas`（单路径或逗号/多参数混拼）、`--concept_stage`（允许 `0`）、`--concept_persona`、`--concept_router`、`--concept_1hop`、`--no_concepts` 及 REPL `/concepts explain` 实时溯源面板。
