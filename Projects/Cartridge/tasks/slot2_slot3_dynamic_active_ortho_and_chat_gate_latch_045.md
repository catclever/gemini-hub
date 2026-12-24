---
id: slot2_slot3_dynamic_active_ortho_and_chat_gate_latch_045
title: Slot 2×3 运行时 1D active_delta 动态正交与 Slot 2 Chat User-Span 门控锁存升级
status: active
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
- **`pipeline/runtime/cohab_decoupling.py`**：新增 `project_out_active_delta_1d` / `project_slot2_orthogonal_to_active_slot3`（NumPy/PyTorch/MLX 三端对等，`||d3|| <= 1e-7` 时 100% 精确保范数，`||d3|| > 1e-7` 时两遍 1D Gram-Schmidt 投影剔除 `u3 = d3/||d3||` 使 `cos_after < 1e-6`）、`calibrate_slot2_natural_low_dose`（静态补偿高剂量回退自然低剂量 `0.10/0.12/0.12`）与 `validate_cohab_contract`；将 `apply_cohab_mode_to_banks(cohab_mode="mode_a")` 默认策略切换为 `ortho_strategy="dynamic_active_delta"`（`parallel_clean_readout=True, dynamic_ortho_mode="active_delta"`，不再静态截肢 `u_stance`/`v_neg`），并在 `compose_decoupled_multi_slot_hooks` 中确保同层 `slot2` 与 `slot3` 并行干净读出且严格保持 `L24` `style_before_attitude` 与零变化位精确原值保留（`spliced_delta == 0.0`）。
- **`pipeline/backends/mlx_backend.py` & `pipeline/backends/torch_backend.py`**：双后端对称接入同层并行干净读出 + 逐 token 1D `active_delta` 动态正交 + `cohab_dynamic_ortho_audit_by_layer` 遥测（保留 `L24` `style_before_attitude` 及 `0.18 / 0.28` 逐位联合限幅）。
- **`pipeline/runtime/slot2_cognition.py` & `pipeline/miners/cognition_multitopic.py`**：
  - `Slot2LayerBank` 扩充 `mu_raw_obj` 与 `mu_chat_obj`，`Slot2LayerClusterParam` 扩充 `tau_chat` 与 `sat_chat`（向后兼容旧 `.safetensors` 自动回退 `mu_neu` / `tau` / `sat`）；
  - 编译期对话校准严格用 `TurnProbeIsolationSpec` 切取 `[u0, u1)` 用户段内容 token（彻底剔除 `<|im_end|>\n<|im_start|>assistant\n` Token-0 巨幅尖峰对 `tau` 的污染，并加入与评测集严格不相交的叙事壳技术/客观校准样本），Mode A 默认锁定自然低剂量 `{15: 0.10, 20: 0.12, 22: 0.12}`（即使 `beta_neg > 0` 也不再拉高至 `0.14/0.16/0.16`）；
  - `Slot2CognitionHook` 在 `chat` 模式（`self._isolation is not None`）下对输入减 `mu_chat_obj`，严格仅在 `u0 <= gpos < u1` 有效用户 token 上累积因果 `uniform_mean`（分块不变下三角掩码求和 `prev_sum + L_mat @ x_c`），在 `gpos >= u1`（`Token-0` 与全部 Assistant decode 步）冻结锁存门控与路由状态，休眠轮次进入 decode 后 `O(1)` 直接返回原张量；裸文模式（`WMT21`，`isolation=None`）减 `mu_raw_obj` 走因果 EMA + `tau`。
- **`pipeline/runtime/bundle_io.py` & `pipeline/runtime/player.py`**：接入 `validate_cohab_contract` 与 `chat_gate_mode` Manifest 兼容校验（兼容旧版静态 Mode A 与新版动态 `active_delta` Mode A 卡带），修复 `player.py` `load_cartridge` 不再因 `cohab_orthogonalized_against_slot3 == False` 触发冗余重编译，更新 `/cohab stats` 遥测展示。

## 交付验收清单
- [ ] `cohab_decoupling.py` + `mlx_backend.py` + `torch_backend.py` 实现并行干净读出与 1D `active_delta` 动态正交及自然低剂量回归
- [ ] `slot2_cognition.py` + `cognition_multitopic.py` 实现双中心归零（`mu_chat_obj` / `mu_raw_obj`）与 Chat User-Span 因果均值锁存
- [ ] `bundle_io.py` + `player.py` 完成 Manifest 兼容校验与跨卡免重编译混搭支持
- [ ] 全量单测（含新增 `#045` 专项白盒单测：三端数值对等 `< 1e-5`、分块前填不变 `<= 1e-5`、`spliced_delta == 0.0`、休眠 100% 保留与激活 `cos_after < 1e-6`、decode EMA 零漂移锁存）通过
- [ ] `Qwen/Qwen3-8B` 8-bit MLX 真机红线验证（`WMT21 PPL <= 1.015`、`rep4 <= 0.020`、`story_tech 0/3` 误触与生成期短路率 `>= 99%`）通过并更新 `kb/slot2_slot3_v2_6_decoupled_cohab_spec.md`
