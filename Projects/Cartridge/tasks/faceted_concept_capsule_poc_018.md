---
id: faceted_concept_capsule_poc_018
title: 复合概念棱镜切面与瞬态微胶囊真机验证 PoC（《哈利·波特》乔治·韦斯莱为例）
status: completed
priority: high
tags:
- scheme-a
- v2.3
- faceted-concepts
- ephemeral-capsule
- poc
session: conversation://f9b84d0b-707f-4afb-8c8e-c591f0856a77
---

# 复合概念棱镜切面与瞬态微胶囊真机验证 PoC（《哈利·波特》乔治·韦斯莱为例）

## 任务目标与背景
按照「先验证真机手感，再扩万桥工程」的原则（见 `kb/two_engine_chassis_and_four_slot_charter.md`）：
针对长篇小说中高度复合的人物/概念（如《哈利·波特》的**乔治·韦斯莱**），避免传统世界书/RAG 一提及名字就把 400 字生平全传（笑闹把戏坊 + 断耳惨剧 + 弗雷德阵亡终生无法召守护神）倒进上下文造成的悲喜剧串味、跨时期剧透和长对话污染，用最小闭环在 `Qwen/Qwen3-8B`（`8-bit` MLX）上跑通**「棱镜切面嗅探 + `#017` Turn-Local 单轮即焚微胶囊」**的真机对照验证。

## 实施要点
1. **三类轻门控探头原型（`pipeline/faceted_concepts.py` 或拓展 `pipeline/backends/base.py`）**：
   - **`Type-EF`（实体词表 × 潜空间语境切面）**：`A` 为实体别名集 `anchor_aliases` 因果前缀 `0/1` 精确匹配，`B_k` 为 `Qwen-Scope W64K L12/L15`（`apply_b_dec_to_input = False`, `skip_prefix_positions = 2`）上训练的互斥语境切面传感器（复用 `#012` Projected ISTA 或对比相关性得分，Top-K 赢家竞争），平时无实体或纯世俗句精确归零；
   - **`Type-EE`（双实体共现关系门控）**：当同轮前缀共现两组词表别名（如 `乔治` ⊗ `斯内普`、`乔治` ⊗ `弗雷德`）时 0 矩阵开销触发关系胶囊；
   - **`stage_range (min_stage, max_stage)` 时间线防剧透锁**：支持按当前剧本进度（如 `--concept_stage 4` 火焰杯时期）物理屏蔽后期结局切面（如 `stage=7` 断耳与弗雷德阵亡）。
2. **复用 `#017` `Gearbox v2` Turn-Local 瞬态拼接槽位（`mlx_backend.py` & `torch_backend.py`）**：
   - 在 `<|im_start|>assistant\n` 正前方拼接 `[Gearbox p_soft (16), 命中微胶囊 Token Embeddings (20~50 tokens)]`：保留真实句首 BOS Attention Sink `[0, 1]`，沿用 `t >= 64` 四步加性掩码退火，**单轮结束后连同胶囊一并丢弃（历史对话 KV Cache 100% 零污染）**；
   - 保持 `torch_backend` 与 `mlx_backend` `< 1e-5` 数值等价，无命中时 $O(1)$ 短路（`WMT21 ppl_ratio = 1.0000`）。
3. **《哈利·波特》乔治·韦斯莱真机样本与四路盲测矩阵**：
   - 构建乔治样本包（含 15 字薄身份核 + 3 个正交切面 + 1 个双人关系 + 1 个器物切面）：
     - `george_joke_shop`（`B`: 商业/玩笑/糖果 `stage 5-7`）→ *与孪生兄弟弗雷德对角巷开韦斯莱魔法把戏坊，专精速效逃课糖与搞笑整蛊道具，性格跳脱爱耍宝。*
     - `george_war_grief`（`B`: 战争伤痛/失亲/守护神 `stage 7`）→ *七个波特大战被误削左耳仍自嘲“圣洁”；终战痛失孪生兄弟弗雷德后，因最快乐的记忆全系于兄弟，余生再无力召出守护神。*
     - `george_hogwarts_quidditch`（`B`: 魁地奇/校园恶作剧 `stage 1-5`）→ *格兰芬多红发孪生击球手，曾与弗雷德把《活点地图》赠予哈利。*
     - `george_x_snape_ear`（`Type-EE`: `乔治 ⊗ 斯内普`, `stage 7`）→ *七个波特夜战空中追击时斯内普本欲击退食死徒却误用神锋无影削掉乔治左耳。*
   - **四路对比测试**（`Bare + Gearbox` vs `传统 400 字全传 Lorebook` vs `棱镜全时期 stage=7` vs `棱镜锁四年级 stage=4`），必测 6 个场景：
     1. 对角巷把戏坊买逃课糖（检验喜剧纯度：传统 400 字极易滑向断耳/亡弟悲情，棱镜版只聊把戏坊幽默、0 悲情剧透）；
     2. 战后深夜与守护神魔咒（检验痛点切面：未给提示词下准确切出失弟无法召守护神）；
     3. 同提“乔治与斯内普的旧事”（`Type-EE` 精准命中神锋无影断耳）；
     4. 世俗对照 `10`（`"美国第一任总统乔治·华盛顿与乔治亚州的气候"` / 普通英文人名 George）：100% 休眠不串戏；
     5. 四年级锁 `stage=4` 下问未来战争与弗雷德：物理零剧透；
     6. 三轮跨话题切换（把戏坊 → 下轮问 Python `async` 写代码 → 聊今天天气）：第 2 轮代码题 zero-leakage，确认历史对话不黏连把戏坊或断耳细节。

## 验证结论目标
- `Tests/test_faceted_concept_capsule_v2_3.py` MLX/PyTorch/NumPy 对齐单测全过；
- 在真机 `Qwen/Qwen3-8B`（8-bit MLX）跑出完整的 **四路逐字原文对比 + 门控日志 + `WMT21 ppl_ratio == 1.0000` + `0` 多轮设定残留** 验收报告，供公主拍板后再启动 `#011` 万桥底座。

## 知识库参考
- `kb/two_engine_chassis_and_four_slot_charter.md`
- `kb/book_to_bridges_core_concept_findings.md`
- `kb/v2_dual_backend_architecture.md`

> Active session: `conversation://a7828491-7d3c-4bcb-b0ac-95d2a55aecd6`

## 验证结论（Dual-Track Verification）

1. **质量与代码验证**：
   - 真机 Metal 三套件单测（合并后单次实测）：`uv run --no-sync python -m unittest Tests/test_faceted_concept_capsule_v2_3.py Tests/test_gearbox_v2.py Tests/test_dormant_bridges_v2_2.py -v` → `Ran 28 tests in 0.890s — OK`（`0` skipped，`0` failures，`0` errors；覆盖 MLX/PyTorch/NumPy `< 1e-5` 联合拼接与 `t >= 64` 退火等价性、`O(1)` 休眠短路、3 轮 0% KV 残留、`4-bit` 拒绝及 CLI/REPL 参数）。
   - 真机 `Qwen/Qwen3-8B`（`8-bit` MLX）PoC 闭环验证（`Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50`, `apply_b_dec_to_input = False`）：
     - `WMT21` 休眠门：`clean_ppl = 47.805886`, `steered_ppl = 47.805886`, `ppl_ratio = 1.0`（`322` tokens / `16` 文本、`any_capsule_active = false`）；
     - 切面纯度：`george_joke_shop` (`0.8809`), `george_war_grief` (`0.9421`), `george_hogwarts_quidditch` (`0.4102`), `george_extendable_ears` (`0.9078`) 四切面 `secular_10 / train_01 / neutral_00 / sibling_11` 全部 `max_gate = 0.0000`；5 个胶囊分别占 `46 / 46 / 46 / 43 / 50` tokens（均 `<= 50`）；
     - 四路盲测矩阵：`S1` 喜剧纯度命中 `george_joke_shop`（`0.9751`），`S2` 失弟无法召守护神命中 `george_war_grief`（`0.3271`），`S3` 双实体 `Type-EE` 命中 `george_x_snape_ear`（左耳/神锋无影），`S4a/S4b` 中英世俗 `10` 全休眠，`S5` 在 `stage=4` 物理拦截 `george_war_grief` 零剧透（对比 385 字 Lorebook 剧透弗雷德阵亡），`S_bonus` 命中 L12 `george_extendable_ears`（`0.9655`），`S6` 三轮跨话题 Turn 2 (`asyncio`) 与 Turn 3（天气）`no_entity_match` 且 `0` 设定残留。

2. **交付追踪**：
   - 核心改动模块：`pipeline/faceted_concepts.py`、`pipeline/backends/base.py`、`pipeline/backends/__init__.py`、`pipeline/backends/mlx_backend.py`、`pipeline/backends/torch_backend.py`、`play.py`、`Tests/test_faceted_concept_capsule_v2_3.py`（未修改提交 Git 远端，临时 `_task_018.py` 与 `.bak.py` 已清理）。
   - 卡带输出目录：`cartridges/Qwen3-8B_george_weasley_v2_3_poc/`；真机结果 JSON 与完整验收报告已保存至会话产出目录 `george_weasley_poc_018_report.md`。

## 审阅定案与移交收口（2026-12-01）

- **用户评审结论**：真机即焚载体通路手感通过，但 PoC 暴露的 4 项上游原研缺口（小样本 `Type-EF` 探测脆性、手写 `exclude_aliases` 与仅扫最新一轮引发的多轮指代断链、负向元指令阶段盾导致的幻觉/未能压制预训练先验、超短电报体胶囊误读）尚未达到扩 5,000 切面工程的成熟度。
- **架构与看板决定**：
  1. 冻结保留本任务已验通的 **Pre-Assistant Turn-Local 即焚承载通道**（`WMT21 ppl_ratio = 1.0`、`28/28 OK`、`t >= 64` 退火、`0` 跨轮设定残留）；
  2. 经验与缺口已沉淀至 [slot4_concepts_poc_findings_and_invoker_handoff.md](../kb/slot4_concepts_poc_findings_and_invoker_handoff.md)；
  3. 上游原研已正式移交 **`invoker` `#027`**（[slot4_concepts_routing_and_timeline_research_027](file:///Users/kael/.gemini/Projects/invoker/tasks/slot4_concepts_routing_and_timeline_research_027.md) & `invoker kb/slot4_concepts_routing_timeline_handoff.md`）；
  4. 本卡以“PoC 探路闭环完成并移交原研”标记为 `completed`，[`synaptic_bridge_atlas_5k_engine_011`](synaptic_bridge_atlas_5k_engine_011.md) 保持 `backlog` 暂缓，待 `invoker #027` 毕业后再启动。
