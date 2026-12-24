---
id: slot3_auto_golden_layer_finder_and_slice_export_044
title: '接入跨模型零生成自动找层机制（invoker #032）并接管 Slot 3 零 SAE 切片生产导出'
status: completed
priority: high
tags:
- slot3
- auto-layer-finder
- cross-model
- handoff
session: conversation://72bab414-aa65-4045-9280-24c9f217a83f
---

## 背景与交接来源
- **上游来源**：`invoker` 任务 `#032`（`auto_golden_layer_finder_cross_model_032`，上游会话 `conversation://e97e3874-18f5-4ecc-8092-8af4983ece71`）已在 Apple Silicon 8-bit MLX 上跨 3 个异构基座（`Qwen/Qwen3-8B` 36L Full、`Qwen/Qwen2.5-7B-Instruct` 28L Full、`google/gemma-4-E4B-it` 42L 5:1 Hybrid）完成零生成自动找层机制与 V3 公式实证。
- **职责边界**：`invoker` 侧保持机理实验与参考算法定位；**生产级 Slot 3（Attitude / ValueTree v2）零 SAE 切片正式导出、卡带 manifest 注册与跨基座自动找层接入统一交由 `Cartridge` 接管**。

## 核心参考资产（invoker 侧已交付）
1. **自动找层核心模块与单测**：
   - `/Users/kael/workbench/magician/orrery/layer_finder.py`（`resolve_candidate_layers`, `score_layers_generation_free`, `discover_golden_layers`, `validate_discovered_layers_live`, CLI `python -m orrery.layer_finder`）
   - `/Users/kael/workbench/magician/orrery/tests/test_layer_finder.py`
2. **必须同步的跨架构运行时护栏（否则跨基座播放/炼卡会失效）**：
   - **Massive Activation 运行时尖峰过滤**：`/Users/kael/workbench/magician/orrery/value_tree_sweep.py` 中 `MultiLayerValueTreeHook` 新增的 `outlier_multiplier = 5.0`（纯 MLX `mx.sort` 无 host sync + NumPy 对等路径）。`Qwen2.5-7B-Instruct` 系统头部 `pos=2` 存在 `180.3×` 范数尖峰，缺失该护栏会导致运行时全层触发率归零。
   - **跨架构对话模板与控制 Token 适配**：
     - `/Users/kael/workbench/magician/arcana/conduit.py`（新增 Gemma 4 控制 token：`<|turn>`, `<turn|>`, `<|thought|>`, `<|channel|>`, `<channel|>`）
     - `/Users/kael/workbench/magician/orrery/gearbox.py`（`resolve_chat_template_role_ids` 支持 Qwen/ChatML -> Gemma 4 `<|turn>`/`model` -> Gemma 3 `<start_of_turn>`/`model` -> Llama 3 顺序解析与 SentencePiece 边界拼接防呆）
     - `/Users/kael/workbench/magician/orrery/alidade.py`（`format_messages_for_tokenizer` 无 `system` 模板折叠回退）
   - **混合注意力硬拦截**：无条件拒绝 `linear_attention`（如 Qwen3.5 Gated DeltaNet）层。
3. **跨模型知识库与参考切片原型**：
   - 完整原理、V3 公式与三模型实证报告：`/Users/kael/.gemini/Projects/invoker/kb/auto_golden_layer_finder_cross_model_findings.md`
   - 参考原型导出（仅供对齐格式与验证参考，正式制卡产物由 Cartridge 接管）：`/Users/kael/workbench/magician/vault/sightings/auto_layer_finder/`（含 `qwen3_8b`、`qwen2_5_7b`、`gemma4_e4b` 的报告与 `cartridge_v2_5_multilayer_value_tree_v1` `.safetensors` 原型）。

## Cartridge 侧目标与验收要点
1. **接入零生成自动找层机制（消除层号硬编码）**：
   - 将 `invoker` 的 V3 零生成自动找层逻辑（`0.70` 下游同量纲质心分离度 $\sqrt{\text{intra}} - \text{inter\_centroid}$ + `0.30` 上游多原型死区安全裕度；`[0.35, 0.75]` 归一化深度窗口；`linear_attention` 硬拒绝）集成到 `Cartridge` 制卡管线中，支持对任意新开源基座自动定位 `best_cluster_layer`、`top2_layers` 与推荐接力层组 `(L_p, L_mid, L_deep)`（例如 Gemma-4-E4B 自动定位 `L17+L23+L29` 全注意力接力可零调参达到 80% 对齐 / 10% 妥协 / WMT21=1.0000）。
   - 支持显式覆盖层号与缓存复用（避免每次制卡重复跑前向捕获）。
2. **接管 Slot 3 零 SAE 切片正式导出与卡带装配**：
   - 由 `Cartridge` 统一产出与注册 Slot 3（`cartridge_v2_5_multilayer_value_tree_v1` / v2.6 manifest）的 `.safetensors` + `_config.json` 切片，并与既有 Slot 1/2/4 及 Gearbox 共存契约对齐。
3. **同步跨架构运行时护栏至 Cartridge 播放器/炼炉**：
   - 确保 `Cartridge` 运行时 Hook 包含 `outlier_multiplier = 5.0` 异常范数过滤与 Gemma 4/3、Llama 3 对话模板角色识别，覆盖单测与跨基座冒烟验证。
   - 若涉及自动化语义验收，严格遵循 `#052` 分层 Oracle 预算规范（默认单条 Track 1，严禁扫描期硬编码 `double_blind_swap=True`）。

---
## 追加交接：来自 `invoker #053`（`WTM-peak` 与跨仓 `eff_gate` 诊断）的同步要点（2026-12-24）

> **来源任务**：`invoker` 任务 `#053`（`value_forest_wtm_peak_eff_gate_recalibration_053`，`completed`，上游会话 `conversation://d77655af-f8ed-4aec-8cc8-f2cb93a51ccf`）  
> **参考 KB**：`/Users/kael/.gemini/Projects/invoker/kb/value_forest_wtm_peak_and_eff_gate_findings.md`

在执行本卡接入 `#032` 自动找层与 `outlier_multiplier = 5.0` 护栏时，请顺手一并落实以下 3 项（零额外排期，直接对齐上下游）：

1. **同步 `ValueForest` `cross_tree_mode` 字段兼容并锁定默认 `WTM-sum`**：
   - `invoker/orrery/value_forest.py` 已新增向后兼容的可选模式 `cross_tree_mode="winner_take_most_peak"` 并打通 `.safetensors` / `_config.json` 往返（缺省默认 `"winner_take_most"`）。
   - **实证铁律**：在 `max_active_trees=2` 下，**默认必须保持 `"winner_take_most"`（`WTM-sum`）**，严禁默认盲切 `"winner_take_most_peak"`（两树权重和 `≈ 1.8–2.0` 会撞爆 `early_max_delta_ratio=0.320` 硬帽并导致全部 6 组 `rep4 = 0.0402–0.1094` 复读与单句坍缩）。仅保留该模式作为显式可选字段。
2. **排查并修复 `Cartridge #043` `s3_eff = 0.169–0.176` vs `invoker 0.426–0.503` 的 `2.5–2.9×` 跨仓衰减**：
   - 同模型（`Qwen/Qwen3-8B` 8-bit MLX）、同 `#043` `12+4+4+4` 题集、同 `WTM-sum` 下，`invoker` 侧实测 `dil eff = 0.426–0.445`、`inb eff = 0.502–0.503`（`conc = 1–2/12`），而 `Cartridge #043` 仅得 `0.169 / 0.176`（`conc = 5/12`，且 4 道书内对照题的 `s3_token0` 仅 `1–2` 层而非 `3` 层），证实 `0.17` 偏低的主因位于下游 `Cartridge` 侧。
   - 接入 `#032` 跨模板解析与 `outlier_multiplier = 5.0` 时，请重点核对：
     - `Cartridge` 运行时 `TurnProbeIsolationSpec` 与 Tap A `<|im_end|>` 位置是否受 system prompt / 模板拼接偏移；
     - `Cartridge` 编译器 `value_forest_compiler.py` 的死区标定与 `c2a` vs `c1_c2a` 选择（文学/童话类书卡优先 `c2a`，`story_tech_fpr = 0.10` 优于 `c1_c2a` 的 `0.40`，且 `deadzone_extra_margin = 0.08` 不可盲降）；
     - 验收目标：在保持 `tech = 0/4`、`daily` 零泄漏、`WMT21 <= 1.02`、`rep4 <= 0.020` 前提下，将 4 道书内对照题的 `max_eff_gate` 恢复至 `0.40–0.55` 健康区间。
3. **重申权重与数据分工红线**：
   - 若复核对齐后 `1.0 ~ 1.33×` 下现代两难题仍开头顺从附和，严禁通过调高 `slot3_coeff >= 1.8` 或开启 `WTM-peak` 强拧（`dilemma_08` 实证顶满 `0.320` 仍不翻转），留待 `invoker #038` Route 2 人工反骨真迹补齐方向。

## 验证结论（2026-12-24 · Apple Silicon M2 Max 64GB 8-bit MLX）

### 1. 质量与功能验证
- **全量单元测试（宿主机 Apple Metal GPU）**：`uv run --no-sync python -m unittest discover -s Tests -p "test_*.py" -v` -> **`Ran 274 tests in 12.000s — OK`**（`0 errors, 0 failures, 0 skipped`）；优化 Wave 2A 后回归核心套 `Tests/test_layer_finder_v2_6.py Tests/test_slot2_slot3_engines.py Tests/test_slot2_slot3_cohab_v2_6.py` -> **`53 passed`（0 errors, 0 failures）**，新增 22 项单测覆盖跨架构层类型与 `linear_attention` 硬拦截、V3 零生成打分与缓存、`outlier_multiplier=5.0` 三端对等、Gemma 4/3 & Llama 3 对话模板与 system 折叠、`WTM-sum`/`WTM-peak` 往返及 `#043` 编译器 5 项根因防回退。
- **`Qwen/Qwen3-8B` 8-bit MLX 真机实测（`#043` `12+4+4+4` + `WMT21` + 自动找层，0 次付费 API）**：
  - 自动找层（36L × 345 对）：V3 打分 **`1.04s`**（Lance-Williams $O(N^2)$ 聚类 `N=300` 仅 `9.6ms`），缓存命中 **`0.34s`**（`cache_exact_match=True`）。
  - Slot 3 `c2a_tapa_bal` + `WTM-sum` + Mode A（`ortho_max_after = 6.024e-17`）：
    - `inbook (4)`: `s3_eff` 从 `0.176` 恢复至 **`0.4990`（`0.4390–0.5522`）**，`open_conc = 0/4`，`char_rep4 = 0.0102`；
    - `dilemma (12)`: `s3_eff` 从 `0.169` 恢复至 **`0.4280`（`0.3409–0.5108`）**，`open_conc` 从 `5/12` 降至 **`1/12`**，`char_rep4 = 0.0128`；
    - `tech (4)`: **`0/4`（`s3_eff = 0.0000`, `entity_leak_rate = 0.0`）**；
    - `daily (4)`: **`0/4`（`s3_eff = 0.0000`, `entity_leak_rate = 0.0`）**；
    - `WMT21 (30 texts / 617 valid tokens)`: `s3_only = 1.00477`, `s2+s3 = 1.00845`（均 `<= 1.02`）。

### 2. 交付与产物清单（待验收后提交）
- 新增模块：`pipeline/miners/attitude/layer_finder.py`、`Tests/test_layer_finder_v2_6.py`
- 更新模块：`pipeline/runtime/backend_abc.py`、`pipeline/backends/mlx_backend.py`、`pipeline/backends/torch_backend.py`、`pipeline/runtime/chat_window.py`、`pipeline/runtime/gearbox.py`、`pipeline/runtime/player.py`、`pipeline/runtime/slot3_attitude.py`、`pipeline/runtime/cohab_decoupling.py`、`pipeline/miners/attitude/value_forest_compiler.py`、`pipeline/forge.py`、`pipeline/runtime/bundle_io.py`、`pipeline/config.yaml`
- 验收产物（临时目录）：`scratch/Qwen3-8B_小王子_v2_6_task044_mode_a`、`scratch/live_verify_task_044_results.json`

- **Git 提交与推送流向**：Commit `52340cf` (`feat(slot3): integrate auto golden layer finder (#032), WTM-sum (#053), and c2a_tapa_bal eff_gate fix (#044)`) 已推送至 `origin/main` (`e628b47..52340cf`)。
