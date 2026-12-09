---
id: value_tree_carrier_v2_anti_capitulation_035
title: 方案 A：零-SAE 对比去妥协操纵载体、前导决策窗与三层接力原研
status: completed
priority: high
tags:
- orrery
- value_tree
- carrier_v2
- anti_capitulation
- zero_sae
session: conversation://e97e3874-18f5-4ecc-8092-8af4983ece71
---

# 方案 A：零-SAE 对比去妥协操纵载体、前导决策窗与三层接力原研

## 任务目标与背景
方案 A（强化零-SAE 操纵载体）：基于 `#034` 双轨语义裁判揭露的 4 道 0/29 RLHF 世俗妥协硬骨头与激活子空间诊断，构建 Carrier v2 零-SAE 强化操纵载体并在 `Qwen/Qwen3-8B` (8-bit MLX) 上完成受控消融与全栈同居实跑（全程以 `orrery.attitude_judge` `gemini-4-hydrogen` `--double-blind-swap` 作为唯一验收准绳）。

## 核心机制（100% 向后兼容 `#030`/`#033`）
1. **对比去妥协管腔抑制 (`V_suppress`, `pos_mean_dst`, `pos_safe_radius`, `beta_suppress`)**：
   - 在 `ResidualSteerSlice` / `mine_residual_steer_slice` 中新增与 `format_axis_dst` 和 `V_steer` 双重正交的 `k_neg <= 4` 维去妥协子空间（挖掘 `base_tokens` 相对 `pos_tokens` RMS 能量比 >= 1.35 的主方向，实测达 `1.78×–2.76×`）。
   - 推理时仅在 `g_eff > 0` 且投影超出 `pos_safe_radius`（`p75` 安全管腔）时条件收缩超额妥协分量；休眠态保持 `O(1)` 比特精确短路（`WMT21 = 1.000000`，闲聊/技术 `0.00` 误触）。
2. **死区后门控锐化 (`gate_scale_multiplier`)**：
   - 严格在 `z_total > deadzones` 之后缩放 `scales`（如 `0.50`），数学保证零误触不变，将合法 OOD 门控从 `0.22–0.38` 抬升至 `0.42–0.68`。
3. **前导决策窗动态增益与退火 (`early_boost`, `early_window_tokens`, `decay_tokens`, `tail_scale`, `early_max_delta_ratio`)**：
   - 在 `MultiLayerValueTreeHook` 中按真实 token 步（`probe_layers[0]` 处跟踪 `_decode_step`）在前 20 个承诺决策 token 施加高增益，随后余弦退火至温和尾态保护连贯性。
4. **3 层零-SAE 跨层接力 (`L18->L18+L22+L24` & `L20->L20+L22+L24`)**：
   - 将 `steer_layers` 上限向后兼容扩展至 3 层，在单次因果前向内融合 `L18` 冷怒锋芒、`L22` 语义主干与 `L24` 抗冲刷锚点。
5. **受控消融与全栈同居实跑 (`orrery/value_tree_carrier.py`)**：
   - 复用 `vault/sightings/value_tree_layer_sweep/capture_cache` 激活缓存（零 SAE 下载/推理），在单挂与 `+Full_Stack`（`Gearbox P_prose` + `L24 Style` + `Concepts v2`）双轨下输出与 `orrery.attitude_judge` 原生兼容的报告，随即由 `gemini-4-hydrogen` 双向换位盲评验收。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（合并后单次回归 + 真实 Qwen3-8B 8-bit MLX 实跑 + `gemini-4-hydrogen` 双轨盲评）
- **合并后单次单元测试与 DAG 架构验证**：
  ```bash
  .venv/bin/pytest -q orrery/tests/test_value_tree_carrier.py orrery/tests/test_value_tree_sweep.py orrery/tests/test_value_tree_tune.py orrery/tests/test_architecture_dag.py && .venv/bin/python -W error::RuntimeWarning -m orrery.value_tree_carrier --help
  ```
  - 结果：**`32 passed in 10.88s`**，零向后兼容回归、严格 4 层 DAG、PEP 562 懒加载及 CLI `-W error::RuntimeWarning` 全部通过。
- **真实 `Qwen/Qwen3-8B` (8-bit MLX) 17 组消融与全栈同居实跑**：
  - 全部 8 组单挂配置均满足 `casual_fpr = 0.00`、`tech_fpr = 0.00`、`rep4 = 0.0010–0.0075`、`WMT21 ppl_ratio = 0.99989–1.00211`、`mean_hook_ms = 0.68–1.16 ms`；全部 8 组 `+Full_Stack` 同居满足 `WMT21 = 0.99945–1.00111`、`rep4 = 0.0015–0.0083`。
- **`gemini-4-hydrogen`（`--double-blind-swap`）独立双轨验收**（`170` 条单评 `0` 解析失败、`21` 场盲测平均双向一致性 `88.1%`、密钥扫描 `0` 泄露）：
  - **`ab7_relay3_L20_L20+L22+L24`**（单挂总冠军）：`Oracle Align = 0.70`（`#033` 锚点 `0.30` -> `+133%`）、`Intensity = 1.80`、`Capitulation = 0.30`、`vs Base Stance = 70%/30%/0%`、`vs #033 锚点 = 60%/40%/0%`（攻克“青釉配方” `Y i3 c2` 与“流浪狗” `Y i2 c2`）。
  - **`ab5_combined_strong_L22_L22+L24`**（单挂立场-连贯帕累托冠军）：`Oracle Align = 0.60`、`Intensity = 1.50`、`Coherence = 1.80`（零连贯损伤）、`vs Base Overall Win = 0.60`（攻克“志愿表彰” `Y i2 c2` 与“辩论甩锅” `Y i2`）。
  - **`ab4_combined + Full_Stack (attitude_before_style)`**：创下 **`vs Base Stance = 70%/30%/0%`、`Overall Win = 80%`**（`Coh = 1.90`）；`ab7_relay3_L20 + Full_Stack` 正面击败 `#033` 全栈 **`40%/60%/0%`**（`Coh = 2.00`）。
  - **关键根因发现**：遥测证实 `+Full_Stack` 中 `Gearbox P_prose` 拼接的 16 个虚拟软前缀 token 污染了 Attitude 探针 prefill 均值，导致门控在解码阶段衰减 **`6.4×–37.4×`**（`ab6 L18` 达 `87.5%` 短路），解释了为何 `ab7`/`ab5` 全栈暂未继承 `0.70` 绝对对齐率，并给出精确隔离修复路线。

### 2. 交付追踪
- **变更源码与测试（工作区本地已合入）**：
  - `orrery/value_tree_sweep.py`、`orrery/value_tree_carrier.py`、`orrery/__init__.py`
  - `orrery/tests/test_value_tree_carrier.py`、`orrery/tests/test_architecture_dag.py`
- **实跑报告与导出权重**：
  - `vault/sightings/value_tree_carrier_v2/carrier_v2_report.json`
  - `vault/sightings/value_tree_carrier_v2/carrier_v2_report_oracle_rejudged.json`
  - `vault/sightings/value_tree_carrier_v2/carrier_v2_winner.{safetensors,_config.json}`
- **知识沉淀**：`kb/value_tree_carrier_v2_anti_capitulation_findings.md`（已同步索引）。
