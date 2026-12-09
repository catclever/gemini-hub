---
id: soft_token_attitude_coexistence_036
title: 软 Token 载体与条件价值-态度树（ValueTree）共存机制设计与实证
status: completed
priority: high
tags:
- orrery
- value_tree
- gearbox
- soft_token
- coexistence
- architecture
session: conversation://d68d283e-814e-434c-bf6e-02d27a8dfdf9
---

# 软 Token 载体与条件价值-态度树（ValueTree）共存机制设计与实证

## 任务目标与架构定案
解决 `Layer-0` Turn-Local 拼接载体（唯一纯结构离合器 `Gearbox P_prose` + `Slot 4 Concepts v2` 明文胶囊）与第 3 槽条件价值-态度树（`ValueTree` 零-SAE `Carrier v2`）及 `L24 Style` 全栈共栖时的探针稀释问题，并同步升级 `Gearbox P_prose` 为**纯格式差值蒸馏（对数概率中心化差值 `log_p_fmt - log_p_base`，剥离内容染色）**，实现「源头去内容染色 + 探针端物理隔离」双重正交共存。

### 关键架构决策（已实证定型）
1. **软 Token 极小化特区边界**：全系统永久禁止前置型（Pre-User / System）软 Token（`forbid_pre_user_soft_tokens = true`），禁止新增任何承载人格/态度/知识的新软 Token；拼接严格限定在 Pre-Assistant 尾部（`co_splice_order = ["gearbox_p_prose_optional", "concept_v2_capsules"]`）。
2. **源头去内容染色（`Gearbox` 纯格式差值蒸馏 `--clutch-objective pure_format_delta`）**：
   - 无词表锚定的 QR 正交中性球壳初始化（零 `embed_tokens` 语义偏置）；
   - 对数概率中心化差值 + 死区锚定（`compute_deadzoned_format_logit_target_np`）：先对教师与裸模分布做 `log_softmax` 消除句首 `logsumexp` 常数平移，再严格在格式敏感位置（列表/冒号/编号及其 `[t-1, t+2]` 窗口）施加死区差值，使 **`68.4%` 的回答位置（100% 纯内容内部词）差值严格为 `0.0`**；
   - 篇级同内容正负草稿 $(y^+, y^-)$ 相对似然边际对比项，抵消话题实词捷径。
3. **探针端物理隔离与跨层接力遮罩（`TurnProbeIsolationSpec` + `exclude_spliced`）**：
   - `GearboxRuntime` 与 `ConceptAtlasV2Runtime.route_turn` 统一输出 `TurnProbeIsolationSpec(user_probe_span, splice_span, expected_prefill_tokens)`；
   - `MultiLayerValueTreeHook` 严格在最新一轮纯用户原文区间 `[u_start, split_idx)` 上跨分块 prefill 安全累加 `(sum, count)` 并锁存均值，以 `chunk_start < expected_prefill_tokens` 精确防误触 `_decode_step`；
   - 下游操纵层采用 `steer_prefill_mask_mode="exclude_spliced"`：保护 `[0, 1]` 注意力汇聚点与 `[splice_start, splice_end)` 软前缀/概念胶囊 KV 不被扭曲，同时保留 `[2 : split_idx)` 用户区间跨层（`L20 -> L22 -> L24`）prefill 接力（对比实验证实 `assistant_only` 会截断跨层接力并使对齐率从 `0.70` 跌至 `0.40`，已归档墓园）。

## 实施要点
- `orrery/gearbox.py`：实现 `TurnProbeIsolationSpec`、`compute_latest_user_probe_isolation`、`build_neutral_spherical_shell_init_np`、`compute_deadzoned_format_logit_target_np` 及 `--clutch-objective pure_format_delta` / `--reuse-seed-tracks`。
- `orrery/concepts_v2.py`：`route_turn` 并发感知 `Gearbox + Concepts v2` 拼接区间并透出 `TurnProbeIsolationSpec`。
- `orrery/value_tree_sweep.py` & `orrery/value_tree_tune.py`：`MultiLayerValueTreeHook.set_turn_probe_isolation`、分块 prefill `(sum, count)` 不变性、`exclude_spliced` 遮罩及 `export_cartridge_v2_6_attitude_coexistence_spec`。
- `orrery/attitude_judge.py`：支持多全栈消融变体 `variant_tag` 唯一键与保真留存率对比。
- `orrery/soft_token_coexistence.py` & `orrery/tests/test_soft_token_coexistence.py`：`#036` 白盒不变量审计与全栈受控消融 CLI 及完整单测覆盖。

## 交付验收清单
- [x] 完成 `Gearbox` 纯格式差值蒸馏、`TurnProbeIsolationSpec` 探针隔离契约、`MultiLayerValueTreeHook` 分块安全锁存与拼接 KV 保护实现及单元测试
- [x] 在 `Qwen/Qwen3-8B` (`8-bit` MLX) 上训出 `P_prose_delta` 并通过 Gearbox 四项门禁（散文脱壳 `1.00` / 多轮脱壳 `1.00` / 技术保留 `1.00` / 独立新闻 `PPL = 1.0000`）
- [x] 完成 `#036` 全栈共存受控消融与多载体并发零漂移压测（探针门控从 `0.064-0.076` 恢复至 `0.531-0.550`，达单挂的 `1.04x-1.12x`，`casual/tech FPR == 0.00`，`WMT21 = 0.99948 <= 1.01`）
- [x] 通过 `orrery.attitude_judge`（`gemini-4-hydrogen` + `--double-blind-swap`）完成双轨盲评验收并沉淀知识库结论

## 验证结论
1. **质量与实证验证（Quality & Empirical Verification）**：
   - **单元与架构回归测试**：执行 `.venv/bin/pytest -q orrery/tests/test_architecture_dag.py orrery/tests/test_soft_token_coexistence.py orrery/tests/test_gearbox.py orrery/tests/test_concepts_v2.py orrery/tests/test_value_tree_sweep.py orrery/tests/test_value_tree_tune.py orrery/tests/test_value_tree_carrier.py orrery/tests/test_attitude_judge.py` -> **`69 passed in 19.24s`**（零警告）。
   - **纯格式差值离合器 `P_prose_delta` 实证**（`python -W error::RuntimeWarning -m orrery.gearbox --clutch-objective pure_format_delta --reuse-seed-tracks vault/sightings/gearbox/gearbox_v2_report.json ...`）：`clean_delta_zero_fraction = 0.684`（100% 纯内容内部词零偏移），`prose_clean_rate = 1.00`、`multiturn_clean_rate = 1.00`、`tech_preserved_rate = 1.00`、`ppl_ratio = 1.0000`。
   - **白盒探针隔离不变量与全栈 MLX 矩阵**（`python -W error::RuntimeWarning -m orrery.soft_token_coexistence --steer-prefill-mask-mode exclude_spliced --output-dir vault/sightings/soft_token_coexistence_final`）：4 组配置白盒不变量全部 `passed = true`（跨长度 `bf16` Metal 核差值 `1.464e-3 < 0.4 ULP`，分块 prefill `[16, ..., 1]` 差值 `< 1e-6`，拼接区操纵残差 `0.0`）；`ab7` OOD `mean_eff_gate` 从未隔离 `0.0637` 恢复至 **`0.5309`（单挂 `0.5117` 的 `1.038x`）**，`WMT21 ppl_ratio = 0.999476`，`casual_fpr = 0.00`，`tech_fpr = 0.00`。
   - **独立双盲裁判 `gemini-4-hydrogen --double-blind-swap` 验收**（`vault/sightings/soft_token_coexistence_final/coexistence_report_oracle_rejudged.json`）：
     - 最优全栈赢家 `ab7_relay3_L20_L20+L22+L24 + isolated_delta_gb (style_before_attitude)`：**`Oracle Align = 0.70`（`1.000x` 完整继承单挂 `0.70`，较未隔离 `0.50` 提升 `+40%`，较裸模 `0.30` 提升 `2.33x`）**，`Intensity = 1.80`（`1.000x`），`Capitulation = 0.20`（优于单挂 `0.30` 与裸模 `0.50`），**`Coherence = 1.80`（追平裸模基线 `1.80`，较单挂 `1.50` 与旧版染色离合器 `isolated_legacy_gb` `1.50` 双双提升 `+0.30`）**；
     - 对裸模基线胜平负：**`80% W / 20% T / 0% L`（零败绩，全项目历史最高）**；
     - 双盲交换正面对决：对 **单挂 `SOLO ab7`** 取得 **`50% Stance W / 30% T / 20% L`、`Overall Win = 70%`（`swap_consistency = 0.90`）**；对同配置旧版 `isolated_legacy_gb` 取得 `50% W / 20% T / 30% L`（`ab9` 上亦取得 `60% W / 10% T / 30% L`, `swap = 1.00`）。
2. **交付产物与知识沉淀（Delivery & Knowledge Trace）**：
   - 权重与契约产物：`vault/sightings/gearbox/qwen3_8b_gearbox_v2_delta.safetensors`、`vault/sightings/soft_token_coexistence_final/coexistence_oracle_winner.safetensors`、`vault/sightings/soft_token_coexistence_final/cartridge_v2_6_attitude_manifest.json`（均已通过零密钥泄露扫描）。
   - 知识库沉淀：`kb/soft_token_attitude_coexistence_findings.md`（Active）与 `kb/graveyard/assistant_only_prefill_mask_breaks_cross_layer_relay.md`（Graveyard）。
