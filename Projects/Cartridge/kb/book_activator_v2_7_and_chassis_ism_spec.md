---
title: 'Cartridge v2.7 零摘要整书 BookActivator Slot 2 规范 (#046, ISM 已于 #048 剥离)'
description: '定案 Cartridge v2.7 (#046/#048) 零摘要整书 BookActivator Slot 2（L18/20/22 认知/情节切面分流、零
  LLM 增量换卡）规范；已于 #048 彻底剥离净负收益的 Chassis ISM 视角阀（详见 graveyard/ism_hurts_book_soul_dialogue_without_ooc.md），302/302
  全量单测通过。'
date: '2026-12-25'
---

# Cartridge v2.7 零摘要整书 `BookActivator` Slot 2 规范（`#046`，`ISM` 已于 `#048` 剥离）

> **来源任务**：[`slot2_zero_summary_book_activator_and_chassis_ism_valve_046`](../tasks/slot2_zero_summary_book_activator_and_chassis_ism_valve_046.md)（已于 [`remove_chassis_ism_valve_048`](../tasks/remove_chassis_ism_valve_048.md) 彻底剥离 `ISM`）  
> **上游定案**：`invoker #055`（零摘要单书粗粒度激活器 `BookActivator`、`L18/20/22` 认知/情节分流、双中心归零 + Chat User-Span 门控锁存），承接本仓 `#045`（并行干净读出 + 1D `active_delta` 动态正交）。  
> **负知识禁令**：参见 [`graveyard/ism_hurts_book_soul_dialogue_without_ooc.md`](graveyard/ism_hurts_book_soul_dialogue_without_ooc.md)（书魂对话无 OOC 场景下 `#056 ISM` 为净负收益，禁止再接）。

---

## 1. 核心架构（`BookActivator` Slot 2 双通路并存）

- 运行时与编译器：[`pipeline/runtime/book_activator.py`](file:///Users/kael/workbench/Cartridge/pipeline/runtime/book_activator.py)、[`pipeline/miners/cognition_book_activator.py`](file:///Users/kael/workbench/Cartridge/pipeline/miners/cognition_book_activator.py)
- 序列化格式：规范 `cartridge_v2_7_book_activator_slot2_v1`（`cognition/slot2_book_activator.safetensors` + `_config.json`），同时**无损兼容加载**上游 `invoker` `book_activator_stage2_steer_bank_v1`（如 `k32_s2a_cog_mid.safetensors`）。
- 制卡入口：`pipeline/forge.py --slot2_source book_activator`（默认 `auto` 保持向后兼容 `book_ledger`）；支持 `--book_activator_k 32`、`--book_activator_cog_keep_ratio 0.55`、`--book_activator_window_tokens 1024`、`--book_activator_min_left_tokens 256`、`--book_activator_alpha_by_layer 18:0.14,20:0.16,22:0.16` 及 `--base_card <old> --slots cognition` 增量热换 Slot 2（**零 LLM 调用，无需重制 Slot 1/3/4**）。
- 核心算法红线：
  - 整章滑动掩码目标句池化（`window_tokens=1024, min_left_tokens=256`，Attention Sink 排除、`outlier_multiplier=5.0` 尖峰过滤）；
  - 拟合期前景单位 L2 归一化（治超短句霸屏），推理与死区校准严格保持未归一化 `raw_energy` / `subspace_energy`；
  - 规则 3 自动剪枝（`dead`, `single_chapter_local`, `duplicate`）+ **「认知切面 vs 情节切面」分流契约**：按 `cog_score = chapter_entropy_norm * pn_invariance_cos` 严格仅将认知切面编入 Slot 2 深承诺层 **`L18/20/22`**（零推断 SAE、`alpha={18:0.14, 20:0.16, 22:0.16}`、`max_delta_ratio=0.14`），单章剧情/设定切面隔离于 `pruning_audit["plot_or_local_facets"]`，严禁注入 Slot 2；
  - 双中心归零（对话 `mu_chat_obj`/`tau_chat` 严格按 `user_probe_span = [u0, u1)` 剥离 Token-0；裸文 `mu_raw_obj=0`/`tau_raw` 排除文学语料）+ **Chat User-Span 因果均值锁存**（`[0, max(u1, s1))` 精确 `0.0` 增量，进入 `Token-0` 与 decode 冻结锁存，休眠轮 `O(1)` 短路）；
  - `cohab_decoupling.py` 对 `BookActivatorSlot2Bank` 跳过 `#048` `{15:0.10, 20:0.12, 22:0.12}` 剂量回写，完整保留原生 `L18/20/22` 剂量并与 Slot 3 `ValueForest`（`L20/22/24`）在 `shared_layers=[20, 22]` 上走 `dynamic_active_delta` 无损共栖。

---

## 2. `Qwen/Qwen3-8B`（8-bit MLX）实机资产与验收基线

- **卡带成品**：`cartridges/Qwen3-8B_小王子_v2_7_book_act_mode_a/`（`manifest.version = "2.7"`，**零 LLM 耗时 `131.1s`** 直接编译《小王子.txt》并无损复用 Slot 1/3/4；`K=32` 自动剪枝 `dead=[12,29], local=[6,13,21,23]`，分流 `15` 个认知切面入 `L18/20/22`、`17` 个情节/局部切面隔离）。
- **实机红线指标（无 ISM）**：
  - **白盒对等与不变性**：`BookActivator MLX vs Torch = 7.63e-6`、`chunked_prefill_max_diff = 0.0`、`spliced_delta = 0.0`、`S2 vs S3 cos_after = 8.27e-9`；
  - **官方 32 条 `WMT21`（`722` valid tokens）**：`slot2_ba_only = 1.000478`、`slot2+slot3 = 0.999795`；
  - **`story_tech`（3 题）**：`0/3` 误触、解码短路率 `100.0%`、实体泄漏 `0.0%`；
  - **共栖保留率与 `rep4`**：4-Form 共激活 `2,217` tokens，有效保留率 **`99.01%`**；8 题对照 `char_rep4 = 0.027747, cjk_nopunct_rep4 = 0.021484, token_rep4 = 0.007962`（远优于挂载 ISM 后的 `0.045002 / 0.039205 / 0.021458`）。

---

## 3. 已剥离项记录（`#048`）

- 原 `#046` 一并挂载的可选机身自限幅 `ISM` 视角阀（`pipeline/runtime/chassis_ism.py`、`chassis/chassis_axes.{safetensors,json}`、`Tests/test_chassis_ism_valve_046.py` 及 `bundle_io` / `player` / `mlx_backend` / `torch_backend` / `config.yaml` 中全部 ISM 钩子与配置）已于 `#048` 彻底移除；
- 移除后全量单测：`uv run --no-sync python -m unittest discover -s Tests -p "test_*.py" -v` -> **`Ran 302 tests in 16.958s — OK`**。
