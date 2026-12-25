---
id: slot2_slot3_dynamic_active_ortho_and_chat_gate_latch_045
title: Slot 2×3 运行时 1D active_delta 动态正交与 Slot 2 Chat User-Span 门控锁存升级
status: completed
priority: high
tags:
- slot2
- slot3
- cohab
- dynamic-ortho
- runtime
session: conversation://705a9043-63f8-4e5f-8c90-5cd9c2329172
---

# Slot 2×3 运行时 1D active_delta 动态正交与 Slot 2 Chat User-Span 门控锁存升级

## 任务目标与背景
承接 invoker #048（并行干净读出 + 运行时 1D active_delta 动态按需正交）与 #055（Chat User-Span 门控锁存 + 双中心归零）实证成果，对 Cartridge v2.6 运行时合居层与 Slot 2 门控做轻量加固：
1. **替换 Mode A 编译期静态全量并集正交**：当前 `#033` Mode A 静态正交将 Slot 2 在 `L20/L22` 的范数截肢至 `46.6% / 49.5%` 且锁死特定 Slot 3 权重；改在 `pipeline/runtime/cohab_decoupling.py` 中实现 `#048` 同层并行干净读出 + 逐 token 运行时 1D `active_delta` 动态按需正交（Slot 3 休眠位 100% 保留、激活位仅剥离 1 维活跃方向，保留率回升至 ~93.7%，支持跨卡免重编译混搭与后续叠加 `ISM`），配合 `joint_max_delta_ratio` 联合限幅与自然低剂量回归校准。
2. **修复 Slot 2 生成期 EMA 漂移与模板偏移**：遵循 `invoker` Graveyard `chat_decode_ema_drift_in_book_activator.md`，在 `pipeline/runtime/slot2_cognition.py` 中升级门控为 **双中心归零**（对话输入减 `μ_chat_obj`，裸文 `WMT21` 减 `μ_raw_obj`）+ **Chat User-Span 因果均值锁存**（严格仅在 `gpos < user_probe_end` 累积，进入 `Token-0` 与全部 decode 步冻结锁存，严禁将 Assistant decode token 喂入门控 EMA），同时保持 `exclude_spliced` 与 `TurnProbeIsolationSpec` 字典形态兼容。

**验收红线**：
- 双后端（MLX Metal + PyTorch/NumPy）数值对等（`< 1e-5`）、分块前填不变（`<= 1e-5`）、`spliced_delta == 0.0`；
- `WMT21 PPL <= 1.015`（理想 `1.000`–`1.014`）、`rep4 <= 0.020`、`story_tech` 长故事技术题 `0/3` 误触（生成期门控短路率 `>= 99%`）；
- 全量单测通过，更新 `kb/slot2_slot3_v2_6_decoupled_cohab_spec.md` 与 `Manifest` 兼容校验。

*上游溯源*：`invoker/kb/slot2_slot3_parallel_dynamic_active_ortho_findings.md` (#048)、`invoker/kb/book_activator_stage2_l18_20_22_and_ism_findings.md` (#055)、`invoker/kb/graveyard/static_union_ortho_amputates_slot2.md`、`invoker/kb/graveyard/chat_decode_ema_drift_in_book_activator.md`。

## 实施要点
- **`pipeline/runtime/cohab_decoupling.py`**：新增 `project_out_active_delta_1d` / `project_slot2_orthogonal_to_active_slot3`（NumPy/PyTorch/MLX 三端两遍 `float32` 1D Gram-Schmidt 对等原语，`||d3|| <= 1e-7` 逐位 `100%` 精确保范数，`||d3|| > 1e-7` 剥离活跃 `u3 = d3/||d3||` 使 `|cos_after| < 1e-6`，原语同时支撑下游 `#046 ISM` 叠加）、`calibrate_slot2_natural_low_dose`（`{15: 0.10, 20: 0.12, 22: 0.12}` 自然低剂量回归）与 `validate_cohab_contract`；默认 `apply_cohab_mode_to_banks(cohab_mode="mode_a")` 切换为 `ortho_strategy="dynamic_active_delta"`（`parallel_clean_readout=True, dynamic_ortho_mode="active_delta"`，磁盘 `100%` 无损保留 `u_stance`/`v_neg`），并保留显式 `ortho_strategy="static_union"` 向后兼容。
- **`pipeline/backends/mlx_backend.py` & `pipeline/backends/torch_backend.py`**：双后端对称接入同层并行干净读出（`Slot 2`、`Style` 与 `Slot 3 probe` 并行读干净 `h_in`，`Slot 3 steer` 基于 `h_after_style`，在 `L24` 严格保持 `style_before_attitude`）+ 逐 token 1D `active_delta` 动态正交 + `0.18 / 0.28` 联合限幅 + `cohab_dynamic_ortho_audit_by_layer` 遥测，零增量位 `where(d_norm > 0)` 逐比特保真（`spliced_delta == 0.0`）。
- **`pipeline/runtime/slot2_cognition.py` & `pipeline/miners/cognition_multitopic.py`**：
  - 扩充 `mu_raw_obj` / `mu_chat_obj`、`tau_chat` / `sat_chat`、`chat_gate_mode="user_span_causal_mean_latch"` 与 CLT 前缀方差稳态长度 `chat_ref_tokens`（旧 `.safetensors` 自动回退 `mu_neu` / `tau` / `sat` / `1.0`）；
  - `extract_chat_user_span_sequences` 严格按 `TurnProbeIsolationSpec.user_probe_span = [u0, u1)` 切取 `d_off_objective + 28 条评测不相交叙事壳技术/客观问答` 用户段（彻底剔除 `<|im_end|>\n<|im_start|>assistant\n` Token-0 巨幅尖峰对 `tau` 的 40× 污染）；同时修复 `partition_value_quotes_multitopic` 的 `mu_neu` 预去中心化与 `n_all > 120` 自适应 `K`（345 句母库均衡涌现 `17` 簇）；
  - `Slot2CognitionHook` 在 `chat` 模式下减 `mu_chat_obj`，严格仅在 `u0 <= gpos < u1` 累积因果均值（CLT 缩放 $\min(1, \sqrt{c/L_{\text{ref}}})$），用户提问区与拼接区 `[0, max(u1, s1))` 精确 `0.0` 增量不污染提问半句 KV，进入 `gpos >= max(u1, s1)`（`Token-0` 与全部 decode 步）冻结锁存门控/路由；休眠轮次进入 decode 后 `O(1)` 零矩阵乘短路。
- **`pipeline/runtime/bundle_io.py` & `pipeline/runtime/player.py`**：接入 `validate_cohab_contract`、`chat_gate_mode` Manifest 兼容校验、`compose_cartridges` 已缩放 `cohab_res_scale` 幂等保护、`player.py` 跨卡免重编译加载及 `/cohab stats`、`/slot2 stats` 遥测面板。

## 交付验收清单
- [x] `cohab_decoupling.py` + `mlx_backend.py` + `torch_backend.py` 实现并行干净读出与 1D `active_delta` 动态正交及自然低剂量回归
- [x] `slot2_cognition.py` + `cognition_multitopic.py` 实现双中心归零（`mu_chat_obj` / `mu_raw_obj`）与 Chat User-Span 因果均值锁存
- [x] `bundle_io.py` + `player.py` 完成 Manifest 兼容校验与跨卡免重编译混搭支持
- [x] 全量单测（含新增 `#045` 专项白盒单测：三端数值对等 `< 1e-5`、分块前填不变 `<= 1e-5`、`spliced_delta == 0.0`、休眠 100% 保留与激活 `cos_after < 1e-6`、decode EMA 零漂移锁存）通过
- [x] `Qwen/Qwen3-8B` 8-bit MLX 真机红线验证（`WMT21 PPL <= 1.015`、`rep4 <= 0.020`、`story_tech 0/3` 误触与生成期短路率 `>= 99%`）通过并更新 `kb/slot2_slot3_v2_6_decoupled_cohab_spec.md`

## 验证结论
1. **质量与功能验证（Apple Metal GPU 全量单测 + `Qwen/Qwen3-8B` 8-bit MLX 实机红线闭环）**：
   - **全仓单测**：宿主机 Metal GPU 执行 `uv run --no-sync python -m unittest discover -s Tests -p "test_*.py" -v` 及新增专项回归套件 `uv run --no-sync python -m unittest Tests/test_dynamic_ortho_and_chat_latch_045.py Tests/test_slot2_slot3_engines.py Tests/test_layer_finder_v2_6.py -v` -> **全仓累计 `286` 项单测 `286 passed, 0 failures, 0 errors`（退出码 `0`）**。
   - **实机白盒对等与不变性（`Qwen/Qwen3-8B` 8-bit MLX 4096 维活跃张量）**：`Slot2CognitionHook` `MLX vs Torch = 3.81e-6 (< 1e-5)`、`Torch vs NumPy = 0.0`；1D 动态正交 `project_out_active_delta_1d` `MLX vs Torch = 2.98e-8 (< 1e-5)`、`max_abs_cos_after = 6.79e-9 (< 1e-6)`；不规则跨边界分块前填 `chunked_prefill_max_diff = 0.0 (<= 1e-5)`；`spliced_delta == 0.0`、`sink_delta == 0.0`。
   - **实机 `Qwen/Qwen3-8B`（8-bit MLX，《小王子》345 句 `BookSoulLedger` 重编，`K=17` 簇）红线指标**：
     - **官方 32 条 `wmt21_en_zh`（`722` valid tokens）**：`slot2_only = 1.001831`（旧版 `#033` `1.0168`）、`slot3_only = 1.000303`、`slot2+slot3 = 1.002080`（旧版 `1.0176`）、`full_4slot_raw = 1.002187`（Pre-Assistant `1.005981`，胶囊误触 `0/32`），全线落入理想区间 `1.000–1.014 <= 1.015`；
     - **`story_tech` 长故事技术题（3 题）**：**`0/3` 误触**（前填与解码 `tokens_fired = 0`），**生成期门控短路率 `1440 / 1440 = 1.0000`（`100.0% >= 99%`）**，实体泄漏 `0.0%`；
     - **动态 1D 正交保留率 & `rep4`**：磁盘 `u_stance` 范数 `100.0%` 无损保留（旧版静态截肢 `46.56% / 49.48%`）；4-Form 生成实测休眠位 `100.0%` 保留、总体平均保留率 **`93.78%`（最差 `79.19%`，`max_abs_cos_after = 3.91e-8 < 1e-6`）**；`Slot 2+3` 4-Form `char_rep4 = 0.01599 <= 0.020`（去标点 CJK `0.01216`，Token 4-gram `0.00274`，较无操纵基座 `0.02971` 下降 `46.2%`；3 槽 `Style+S2+S3` Token 4-gram `0.00212`；`forge` 出厂门禁 `char_rep4 = 0.00236, token_rep4 = 0.0, leakage = 0.0%`）。
2. **交付与知识库流向**：
   - 正式代码与单测交付：`pipeline/runtime/{cohab_decoupling,slot2_cognition,bundle_io,player}.py`、`pipeline/miners/cognition_multitopic.py`、`pipeline/backends/{mlx_backend,torch_backend}.py`、`Tests/{test_dynamic_ortho_and_chat_latch_045,test_slot2_slot3_engines,test_slot2_slot3_cohab_v2_6,test_layer_finder_v2_6}.py`（零 `_task_045` / `.bak` 残留，未触碰既有 `concept_atlas_v2.py` / `test_concept_atlas_v2_4.py` 改动）。
   - 知识库同步：已通过 `knowledge-manager` MCP 更新 `kb/slot2_slot3_v2_6_decoupled_cohab_spec.md` 并同步 `kb/knowledge.md`。
