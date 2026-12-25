---
id: slot2_zero_summary_book_activator_and_chassis_ism_valve_046
title: 'Slot 2 接入 #055 零摘要整书 BookActivator（L18/20/22 切面分流）与机身可选 ISM 视角阀'
status: completed
priority: medium
tags:
- slot2
- book-activator
- chassis
- ism
- v2.7
session: conversation://705a9043-63f8-4e5f-8c90-5cd9c2329172
---

# Slot 2 接入 #055 零摘要整书 BookActivator（L18/20/22 切面分流）与机身可选 ISM 视角阀

## 任务目标与背景
承接 invoker #055（零摘要单书粗粒度书籍激活器 `BookActivator`）与 #056（跨书通用自限幅 `ISM` 视角解耦阀）双盲终审成果，升级 Cartridge v2.7 制卡管线与机身视角能力：
1. **Slot 2 新增零摘要整书制卡通路（`forge.py` + `cognition_book_activator.py`）**：
   - 支持直接消费原生原著 `.txt`（无需 LLM 预先摘录 345 句）跑 `chapter_window` 整章滑动掩码目标句池化（`window_tokens=1024, min_left_tokens=256`，保留 Attention Sink 排除与 `outlier_multiplier=5.0`）、拟合期前景 L2 单位归一化、`K=32` 动态选 K 与早层词面/跨章分散度过滤；
   - **严格执行「认知切面 vs 情节切面」分流契约**：仅过跨章分散度筛的认知切面编入 Slot 2 深承诺层 **`L18/20/22`**（零推断 SAE），单章剧情/设定切面严禁直接注入 Slot 2（仅留给解释图谱或辅助 Slot 4 世界观锚定）；
   - 保留现有 `BookSoulLedger` 通路（专注服务需要正反双极对的 Slot 3，并向后兼容旧 Slot 2 卡带）。
2. **机身（Chassis）接入可选自限幅 `ISM` 视角解耦阀**：
   - 将 `#056` 在轮次边界与代词位置抽取的跨书通用非文学 `v_ism`（`chassis_axes.safetensors`）作为可选视角预设纳入 `chassis/`，仅作用于 `Token-0` 与短前导承诺窗（`lead_window=8~16`），采用自限幅 `deficit = clip(target - proj, 0, target)` 推力并通过 1D `active_delta` 与同层 Slot 2/3 正交；
   - **剂量红线**：默认轻剂量 **`gamma_ism = 0.15~0.18`**（或仅在角色扮演 / 沉浸戏剧档开启，避免 `0.25` 过度柔化纯观点直问题的首句反妥协锋利度）。
3. **明确架构边界**：`#056/#057` 中归属 `inner_vision` 的单世界物理禁忌卡与离散资源算术账本（`WorldStateLedger`）**不**塞入 Cartridge 核心四真槽协议。

*上游溯源*：`invoker/orrery/book_activator.py`、`invoker/orrery/book_activator_steer.py`、`invoker/kb/book_activator_stage1_fullbook_context_findings.md`、`invoker/kb/book_activator_055_final_l1_l2_signoff.md`、`invoker/kb/world_constraint_concise_bipolar_and_ism_findings.md` (#056)。

## 实施要点
- **Wave 1 独立新模块**：
  - `pipeline/runtime/book_activator.py`（`BookActivatorLayerParam`, `BookActivatorSlot2Bank`, `BookActivatorSlot2Hook`）：规范格式 `cartridge_v2_7_book_activator_slot2_v1` 并无损兼容上游 `book_activator_stage2_steer_bank_v1`；复用 `#045` 双中心归零 + Chat User-Span 因果均值锁存 + 后置操纵掩码 + `O(1)` 休眠短路；NumPy / PyTorch / MLX 三端对等。
  - `pipeline/miners/cognition_book_activator.py`（`mine_book_activator_slot2_bank`）：`chapter_window` 滑动掩码池化、`fit_shell_basis_v_lit`、`fit_ccs_subspace`、拟合期 L2 归一化 `fit_bipolar_1d_activator`（`K=32`）、规则 3 自动剪枝 + `cog_score = chapter_entropy_norm * pn_invariance_cos` 认知/情节切面分流、零 LLM 零 SciPy。
  - `pipeline/runtime/chassis_ism.py`（`ChassisISMValveConfig`, `ChassisISMValveHook`, `extract_chassis_ism_valve`, `load_chassis_ism_valve`）：16 组非文学等语域平行三元组、纯 NumPy AUROC、默认 `gamma_ism=0.16`、`lead_window_tokens=12`、`gated_with_slots`、`O(1)` 裸文 `WMT21` 零改动、复用 `project_out_active_delta_1d` 动态正交。
- **Wave 2 全链路接线（`v2.7`）**：
  - `pipeline/runtime/cohab_decoupling.py`（保留 `BookActivatorSlot2Bank` 原生 `L18/20/22` 剂量 `{18:0.14, 20:0.16, 22:0.16}`）、`bundle_io.py`（`version="2.7"` 与解耦 `ism_*` 运行时字段，修复 `backend_abc ↔ bundle_io ↔ chassis_ism` 循环依赖）、`soul_assembler.py`、`mlx_backend.py` & `torch_backend.py`（多态 `slot2_hook` + 可选 `ism_hook` + 1D 正交 + 联合限幅 + `ism` 遥测）、`forge.py`（`--slot2_source book_activator` 与增量 `--base_card --slots cognition`）、`player.py`（`--ism` 与 `/ism` REPL 热控）及 `pipeline/config.yaml`。

## 交付验收清单
- [x] 新增零摘要整书 `BookActivator` Slot 2 运行时与编译器（`L18/20/22`、`K=32`、认知/情节切面分流，保留 `BookSoulLedger` 双通路）
- [x] 新增机身可选自限幅 `ISM` 视角解耦阀（`chassis/chassis_axes.safetensors`，`gamma_ism=0.16`、`lead_window=12`、1D `active_delta` 正交）
- [x] 完成 `cohab_decoupling` / 双后端 / `bundle_io` / `forge` / `player` / `config.yaml` 全链路接线与向后兼容校验
- [x] 全仓单测（Apple Metal GPU 实跑）通过（316/316）
- [x] `Qwen/Qwen3-8B` 8-bit MLX 实机验收并沉淀 `kb/book_activator_v2_7_and_chassis_ism_spec.md`

## 验证结论
1. **质量与功能验证（Apple Metal GPU 全仓单测 + `Qwen/Qwen3-8B` 8-bit MLX 实机出厂验收）**：
   - **全仓单测**：宿主机 Apple Metal GPU 执行 `uv run --no-sync python -m unittest discover -s Tests -p "test_*.py" -v` -> **`Ran 316 tests in 17.392s — OK`（`0 failures, 0 errors, 0 skipped`）**，含新增 `test_book_activator_slot2_046`（10 项）、`test_chassis_ism_valve_046`（14 项）、`test_v2_7_integration_046`（6 项，含真机 Metal MLX 3-way 联合限幅与正交校验）。
   - **白盒对等与不变性（`Qwen/Qwen3-8B` 8-bit MLX 4096 维实机张量）**：`BookActivator MLX vs Torch = 7.63e-6 (< 1e-5)`、`ISM MLX vs Torch = 1.49e-7 (< 1e-5)`、`chunked_prefill_max_diff = 0.0 (<= 1e-5)`、`ba_prefix_and_spliced_delta = 0.0`、`ism_spliced_delta = 0.0`、`S2 vs ISM cos_after = 1.40e-8 (< 1e-6)`、`S2 vs S3 cos_after = 8.27e-9 (< 1e-6)`。
   - **实机红线指标（`chassis/chassis_axes.safetensors` + `cartridges/Qwen3-8B_小王子_v2_7_book_act_mode_a/`）**：
     - **`ISM` 提取质量**：耗时 `12.7s`，`L18/20/22` `AUC = 0.9883 / 0.9922 / 0.9922`；
     - **零摘要整书编译**：耗时 `131.1s`（0 LLM 调用），`K=32` 自动剪枝 `dead=[12,29], local=[6,13,21,23]`，分流 `15` 个认知切面入 `L18/20/22`、`17` 个情节/局部切面隔离，无损复用既有 Slot 1/3/4；
     - **官方 32 条 `wmt21_en_zh`（`722` valid tokens）**：`slot2_ba_only = 1.000478`、`slot2+slot3 = 0.999795`、`slot2+slot3+ism = 0.999795`、`full_4slot+ism = 0.999607`（Pre-Assistant `0.956852`，胶囊误触 `0/32`），全部远低于 `1.015`；
     - **`story_tech`（3 题，挂载 `ISM gated_with_slots`）**：`0/3` 误触、`ism_active_steps = 0`、解码短路率 `1260/1260 = 100.0%`、实体泄漏 `0.0%`；
     - **保留率与 `rep4`**：4-Form 共激活 `2,217` tokens，有效保留率 `99.01%–99.75%`；出厂门禁 `4x64` `char_rep4 = 0.01436, token_rep4 = 0.0, leakage = 0.0%`；`modern_transfer 8x140` 去标点 `cjk_rep4 = 0.0199 (no ISM) / 0.0181 (ISM 0.16)`；6 道真实 `dramatic_scene` 上 `ISM` 零 OOC 并将中位 `rep4` 由 `0.0170` 降至 `0.0118`（场景 0: `0.034 -> 0.011`、场景 5: `0.066 -> 0.012`），同时记录 `temp=0.0` 下 `dramatic_scene_4` 贪心排比回环边界（`0.1646`，故默认维持 `ism_enabled=False` 可选热挂）。
2. **交付与知识库流向**：
   - 资产落盘：`chassis/chassis_axes.safetensors`（+ `_config.json`）、`cartridges/Qwen3-8B_小王子_v2_7_book_act_mode_a/`；
   - 正式代码与单测：`pipeline/runtime/{book_activator,chassis_ism,cohab_decoupling,bundle_io,player}.py`、`pipeline/miners/{cognition_book_activator,soul_assembler}.py`、`pipeline/backends/{mlx_backend,torch_backend}.py`、`pipeline/forge.py`、`pipeline/config.yaml`、`Tests/{test_book_activator_slot2_046,test_chassis_ism_valve_046,test_v2_7_integration_046}.py`；
   - 知识库同步：新增 `kb/book_activator_v2_7_and_chassis_ism_spec.md` 并同步 `kb/knowledge.md`。
