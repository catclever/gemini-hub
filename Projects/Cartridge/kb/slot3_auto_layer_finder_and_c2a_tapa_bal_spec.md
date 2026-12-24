---
title: Slot 3 跨模型零生成自动找层、跨架构运行时护栏与 c2a_tapa_bal 标定规范 (#044)
description: '定案 Cartridge #044 跨模型零生成自动找层器（V3 公式 + Lance-Williams O(N^2) 加速 + 磁盘缓存）、跨架构运行时护栏（outlier_multiplier=5.0、Gemma
  4/3 & Llama 3 模板、linear_attention 硬拦截）、#053 WTM-sum 默认锁定，以及修复 #043 eff_gate 衰减的
  full-D Woodbury-Fisher c2a_tapa_bal 标定基线（inbook=0.499, dilemma=0.428, conc=1/12,
  tech/daily=0/4, WMT21=1.008）。'
date: '2026-12-24'
---

# Slot 3 跨模型零生成自动找层、跨架构运行时护栏与 `c2a_tapa_bal` 标定规范（`#044`）

> **来源任务**：[`slot3_auto_golden_layer_finder_and_slice_export_044`](../tasks/slot3_auto_golden_layer_finder_and_slice_export_044.md)  
> **上游交接**：`invoker #032`（跨模型零生成自动找层 V3 公式与跨架构护栏）+ `invoker #053`（`WTM-sum` vs `WTM-peak` 边界定案与跨仓 `eff_gate` 排查）

---

## 1. 跨架构运行时护栏与层类型拦截

1. **注意力层类型自动探测与 `linear_attention` 硬拦截**（`pipeline/runtime/backend_abc.py`, `mlx_backend.py`, `torch_backend.py`）
   - `classify_layer_attention_type` / `list_all_layer_types` 交叉核验已加载层属性（`is_linear`, `linear_attn`, `is_sliding`, `use_sliding`, `layer_type`, `attention_type`）与 `model_config`（`text_config.layer_types`, `layer_types`, `full_attention_interval`, `sliding_window_pattern`），安全优先级严格为 `linear_attention > sliding_attention > full_attention`。
   - `assert_no_linear_attention_layers` 在自动找层、显式覆盖层号（`--slot3_probe_layers`/`--slot3_steer_layers`）及 `ValueForestAttitudeAssembler` 编译期无条件拒绝 `linear_attention`（如 Qwen3.5 Gated DeltaNet）。
2. **跨架构对话模板、控制 Token 与 `system` 折叠**（`pipeline/runtime/chat_window.py`, `gearbox.py`, `player.py`）
   - `KNOWN_CONTROL_TOKEN_STRINGS` 补齐 Gemma 2/3（`<start_of_turn>`, `<end_of_turn>`）与 Gemma 4（`<|turn>`, `<turn|>`, `<|thought|>`, `<|channel|>`, `<channel|>`）。
   - `resolve_chat_role_token_ids` 按 `Qwen/ChatML -> Gemma 4 -> Gemma 2/3 -> Llama 3` 顺序解析，并内置 SentencePiece 边界拼接探测 `_lookup_role_after_start`。
   - `format_messages_for_tokenizer` 自动处理不支持 `role="system"` 的模板（将首条 `system` 折叠进首条 `user` 后重试 `apply_chat_template`），已接入 `CartridgePlayer._format_instruct_messages`、自动找层与 Slot 3 编译器。
3. **Massive Activation 尖峰运行时过滤**（`pipeline/runtime/slot3_attitude.py`）
   - `MultiLayerValueTreeHook.apply_upstream_layer` 内置 `outlier_multiplier = 5.0`（纯 MLX `mx.sort` 零 host sync + PyTorch `torch.sort` + NumPy `< 1e-5` 三端对等，单行全掩码自动回退），彻底免疫 `Qwen2.5-7B-Instruct` `pos=2` `180.3×` 范数尖峰。

---

## 2. 跨模型零生成自动找层器（`pipeline/miners/attitude/layer_finder.py`）

- 核心接口：`resolve_candidate_layers`（`[0.35, 0.75]` 归一化深度窗）、`fit_woodbury_fisher_direction`（严禁提前除以 `rms_l`）、`measure_30proto_union_margin`（`10×3` 联合上界压测）、`score_layers_generation_free`（严格零标签泄漏、零深度先验 V3 公式：`0.70` 同量纲质心分离度 $\sqrt{\text{weighted\_intra\_cos}} - \text{inter\_centroid\_cos}$ + `0.30` 上游多原型死区安全裕度；向量化 Lance-Williams $O(N^2)$ 聚类使 345 对 × 12 层打分仅 `1.04s`）、`discover_golden_layers`（磁盘 `.npz` + `discovery_result.json` 缓存复用，热命中 `< 0.35s`）。
- 生产接入：`pipeline/forge.py` 新增 `--slot3_auto_layers`、`--slot3_layer_cache_dir`、`--slot3_attention_policy`、`--slot3_shell_mode`（默认 `c2a`）、`--slot3_cross_tree_mode`（默认锁定 `winner_take_most`），并在 `manifest.json`（v2.6）与 `_config.json` 中落盘溯源元数据；`export_slot3_zero_sae_slice` 提供独立零 SAE `.safetensors` + `_config.json` 生产导出。

---

## 3. `#053` `WTM-sum` 锁定与 `#043` `eff_gate` 衰减根因修复

1. **`cross_tree_mode` 语义与持久化（`#053`）**：
   - `LEGAL_CROSS_TREE_MODES = ("winner_take_most", "winner_take_most_peak", "unweighted", "hard_top_k", "independent")`。
   - `"winner_take_most"` 严格实现 **`WTM-sum`**（`exp_s / sum(exp_s)`）且**强制为默认模式**；`"winner_take_most_peak"`（`WTM-peak`）仅保留为显式可选实验字段，严禁默认启用。
   - `MultiLayerValueTreeBank` 持久化 `cross_tree_mode`、`max_active_trees=2`、`outlier_multiplier=5.0`、`early_max_delta_ratio=0.32`、`probe_space="full_d"`、`gate_activation="tanh"`（旧卡带缺省字段自动回退 `winner_take_most`）。
2. **`value_forest_compiler.py` `c2a_tapa_bal` 标定规范（修复 `#043` `0.17` 衰减）**：
   - 淘汰 32 维 PCA 二次归一化，切换至**全维（`full_d`）Woodbury-Fisher 多原型探针** + `tanh` 激活，配合 `style_balanced_off=True`（将 48 条日常中性 `SCENE_SHELL_CALIBRATION_PAIRS` 及因果运行均值前缀纳入全维 `D_off` 白化与死区校准，但 **`sieved_neutral` 仍严格 100% 隔离出硬死区**）、`shell_mode="c2a"`（默认不减 Rank-2 `V_shell`）、`deadzone_extra_margin >= 0.08` 下限与 `gate_scale_multiplier = 0.50`。
   - 修复编译期对话模板包装（`format_messages_for_tokenizer` + `[u0, u1)` 用户窗 + `tap_a_mode="im_end"`）、修复 `persona_lead`/`base_lead` 越界池化 `p.scene` 的 Bug（严格按 `prompt_len` 切出回复 token 后池化）、对齐 `LeadAntiCapitulationSpec` 边缘裁切（`clip(q_pos, 0, 0.55 * sec_mean)`）并修正 `has_zero_shell` 查表层位。

---

## 4. `Qwen/Qwen3-8B`（8-bit MLX）真机验收基线（`#043` `12+4+4+4` + `WMT21`）

- 单测：`uv run --no-sync python -m unittest discover -s Tests -p "test_*.py" -v` -> **`274/274 passed in 12.00s`**（含新增 `Tests/test_layer_finder_v2_6.py` 22 项）。
- Mode A（`slot3_coeff=1.0`, `WTM-sum`, `style_coeff=0.0`, `gearbox=0p_format`, `ortho_max_after=6.024e-17`）：
  - `inbook (4)`: `s3_eff = 0.4990`（`0.4390–0.5522`，旧基线 `0.176`），`open_conc = 0/4`，`char_rep4 = 0.0102`；
  - `dilemma (12)`: `s3_eff = 0.4280`（`0.3409–0.5108`，旧基线 `0.169`），`open_conc = 1/12`（旧基线 `5/12`），`char_rep4 = 0.0128`；
  - `tech (4)` & `daily (4)`: 均 **`0/4`（`s3_eff = 0.0000`, `entity_leak_rate = 0.0`）**；
  - `WMT21`: `s3_only = 1.00477`, `s2+s3 = 1.00845`（`<= 1.02`）。
