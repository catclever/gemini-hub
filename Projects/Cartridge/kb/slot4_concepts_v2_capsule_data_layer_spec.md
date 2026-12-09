---
title: Slot 4 Concepts v2 原子胶囊数据层规范与两阶段解耦炼囊架构 (#022)
description: '定案 Slot 4 Concepts v2 原子胶囊数据层契约、两阶段解耦炼囊架构（world_base + 独立 persona_overlay）、粉红大象正向受限信念与
  Linter 门禁规范，及移交 #011 的运行时实测边界。'
date: '2026-12-06'
---

# 第 4 槽 `Concepts v2` 原子胶囊数据层规范与两阶段解耦炼囊架构（`#022` 定案）

> **来源任务**：[`slot4_concepts_v2_capsule_data_layer_022`](../tasks/slot4_concepts_v2_capsule_data_layer_022.md)（已完成）  
> **下游承接**：[`synaptic_bridge_atlas_5k_engine_011`](../tasks/synaptic_bridge_atlas_5k_engine_011.md)（运行期 `concept_atlas_v2_4` 编译与接入）

---

## 一、开放胶囊包契约（`pipeline/concept_capsule_schema.py`）

1. **1:1 对齐上游 `AtomicCapsuleSpec`**（共 11 个字段，与 `invoker/orrery/concepts_v2.py` 完全一致）：
   - `capsule_id`, `title`, `text`, `source_pack` (`"world_base" | "character_private" | "community_addon"`), `granularity` (`"auto" | "overview" | "detail"`), `min_stage`, `max_stage`, `perspective` (`"objective"` 或 `"subjective:<persona_id>"`), `perspective_topic_key`, `afterglow_impulse`, `exclude_aliases=()`。
2. **标准落盘格式（`concept_capsule_pack_v2_4`）**：
   - 目录结构：`concepts/capsules.jsonl` + `concepts/capsule_pack_manifest.json`；
   - `load_cartridge_bundle` 识别 `type="concept_capsule_pack"` 数据层包，向后保留旧 `faceted_concept_pack_v1`（`--concepts_pack`）。
3. **三包无损热拼（`merge_capsule_packs`）**：
   - 支持 `world_base + character_private + community_addon` 多包合并，遵循 `character_private > world_base > community_addon`；
   - 自动将便携式 `persona_overlay` 包 `metadata["target_topic_links"]` 非破坏性地回填到合并副本的客观卡 `perspective_topic_key` 上，**保持原 `world_base` 正文 100% 零改动**。

---

## 二、两阶段解耦炼囊流水线（`pipeline/concept_capsule_miner.py` & `forge.py`）

推理基线支持**不限定角色、基于全书底包（`active_persona=None`）独立运行**，角色主观覆写严格解耦为第二阶段按需叠加：

1. **Step 1 · 纯全书底包（`world_base`，默认无 `--concept_personas`）**：
   - `mine_capsules_from_book(..., personas=None)` 产出 100% 纯 `world_base`（`character_private == 0`），完整保留人物情感与内心描写，不抽空人物弧光；
   - 支持扁平 `第X章` / `Chapter N` 自动分期聚合（`auto_chapter_stages=True`）、多粒度单阶段单一 `overview` 合成、Known-IP SVO 显式因果锁死，以及**跨阶段同名演进自动收口**（同规范化 `title` 新状态出现时自动将前序开放卡封顶为 `max_stage = s - 1`）；
   - `forge.py` 缓存位于 `_work/capsules/world_base/`。
2. **Step 2 · 独立角色流变覆写包（`mine_persona_overlay` / CLI `--world_base_pack` + `--persona_overlay`）**：
   - 直接消费已落盘 `world_base` 进行稀疏分批并发提取（默认 `overlay_batch_size=12` + 轻量 `[CROSS_STAGE_TIMELINE_INDEX]` + 空返回/MAX_TOKENS 对半拆批恢复），无需重读/重炼原书；
   - 严格受限于**硬性信息不对称门禁（反上帝视角）**：仅当公开读取某条 `world_base` 会泄露幕后秘密/隐藏动机/未来事实/认知盲区时建卡，后续阶段真相揭晓自动设 `max_stage` 退役；
   - 强制**锚点词继承**（回响目标 `world_base` 规范标题或核心专名以确保 `AutoTermIndex` 同池召回触发 Stage 1 覆写）；
   - `forge.py` 缓存位于 `_work/capsules/overlays/<persona>/` 并与 `world_base` 无损合并输出至 `concepts/`；
   - *(待定项)*：主观覆写卡的**人称视角规范**（统一第三人称限知 vs 第一人称角色内省 + 运行时身份协同）已转交 `invoker` 原研，本数据层当前保持人称中立。

---

## 三、`CapsuleDataLinter` 核心质量门禁

1. **四项强错误 / 硬警告红线**：
   - 零黑名单（`exclude_aliases == ()`）；
   - 零手工触发字段 / FAQ / `Type-EF` / `Type-EE`；
   - 零第四面墙剧透词及阶段元禁令（`FORBIDDEN_FOURTH_WALL_SPOILER_PHRASES` / `FORBIDDEN_STAGE_META_PATTERNS`）；
   - 零 Markdown 列表与标题语法（保护 `Gearbox P_prose`）；
   - 单卡推荐 `20–110 tokens`，硬上限 `> 180 tokens`。
2. **四项关键语义与结构检查（`--strict` 下均阻断并触发定向修复）**：
   - `HINDSIGHT_REVERSE_PATCH_WARNING`：禁止结局视角的反推否定补丁（如“双耳完好/尚未开店”）；
   - `SUBJECTIVE_PINK_ELEPHANT_SPOILER_WARNING`：严禁在 `subjective:*` 胶囊中写“不知道/没察觉/毫无所知/不知X + 隐藏真相”式负向泄密（强制改写为仅陈述表面所见所信的**纯正向受限信念**）；
   - `DUPLICATE_ACTIVE_TITLE_OVERLAP`：禁止同来源同视角规范化同名卡在重叠 `[min_stage, max_stage]` 区间并存；
   - `SUBJECTIVE_ANCHOR_MISSING_WARNING`：要求 `subjective:*` 覆写卡包含配对 `objective` 卡的核心检索锚点词，确保同入 `pool_ids`。

---

## 四、模型调用与实测运行时契约边界

1. **LLM 客户端配置（`pipeline/config.yaml` & `pipeline/libs/llm_client.py`）**：
   - 思考模型（如 `gemini-4-hydrogen`）的思考 token 占用 `maxOutputTokens`，`llm.max_tokens` 设为 `16384`，`_chat_gemini` 启用 429/5xx 指数退避重试（`max_retries=3`）及非 `thought` 分片安全拼接。
2. **移交 `#011` 运行时接入的三项实证待办**（来自《小王子》`Qwen/Qwen3-8B` 8-bit MLX 对照实测）：
   - 联合拼装硬上限 `K <= 3` 且 `<= 240 tokens`（超至 342–350 tokens 时 8B 会出现双语语码抖动）；
   - 收敛 `character_private` 全局检索权重并强化用户问句对规范 `title` 的精确命中排序；
   - 当 `objective` 胶囊进入 `pool_ids` 时按 `perspective_topic_key` 自动协同拉入同阶段 `subjective:<active_persona>` 胶囊。
