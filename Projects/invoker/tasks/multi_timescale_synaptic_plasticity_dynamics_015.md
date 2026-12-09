---
id: multi_timescale_synaptic_plasticity_dynamics_015
title: 设计并验证多时间尺度门槛衰减巩固、侧向情绪对冲抑制与闭环防自激动力学律
status: backlog
priority: high
tags:
- scheme-c
- plasticity-dynamics
- handoff-from-cartridge
session: null
---

# 设计并验证通用对话器机身「Afterglow」引擎（多时间尺度余温巩固、侧向抑制与闭环防自激）

## 任务目标与背景
承接来自 `Cartridge` `#007` 与 2026-12-01「双引擎机身 × 四真槽卡带」分工定案（详见 `invoker kb/chassis_afterglow_and_attitude_handoff_charter.md` & `kb/negative_q85_gate_and_plasticity_handoff.md`）：
**情绪与潜意识跨轮余温不应作为单本书的卡槽，而是所有角色通用的对话器机身心理底座（`Afterglow` Engine，与 `#021 Gearbox v2` 并列）**。本任务负责在 `invoker` (`orrery/afterglow.py`) 原研打透底层多通道动力学并导出通用声明式资产 `vault/cards/afterglow/qwen3_8b_afterglow_v1.safetensors`。

## 四大核心原研支柱 + 机身接口契约
1. **多情绪通道正交底座（`sorrow / vigilance / warmth / irritation`）**：
   - 在 `Qwen/Qwen3-8B`（`8-bit MLX` / `bf16 Torch`，严禁 4-bit）+ `Qwen-Scope W64K L15/L18`（`apply_b_dec_to_input=False`，保留负向 `q85_neutral` 跨零门控，严禁全局 `softplus_floor`）上分离互不打架的通用情绪通道切片。
2. **快/慢双时间尺度巩固与再强化（Fast/Slow Consolidation）**：
   - 建模短程即时余波（1–3 轮快速平复）与深层情绪基底（慢衰减），包含二次触发非线性增益与不应期饱和保护。
3. **正负情绪特征侧向对冲抑制（Lateral Dipole Inhibition）**：
   - 当正向安抚/暖意信号与负向戒备/悲伤信号交替出现时，构建侧向抑制偶极子加速冲刷对立态余温（而非两路情绪并存人格分裂）。
4. **多轮闭环防自激相图稳定性（Closed-Loop Anti-Runaway Stability）**：
   - 在模型自身生成文本保留进历史对话的真实闭环下，验证不发生 `s_t = 1.0` 自激锁死；保持无冲突基准轮 `WMT21 ppl_ratio <= 1.25`、`rep4 <= 0.02` 与技术排障零泄漏。
5. **标准化机身脉冲接口（`afterglow_impulse` Contract）**：
   - 定义供下游 `Cartridge` 第 3 槽 `Attitude` 与第 4 槽 `Concepts` 调用的声明式脉冲注入规则——**支持「概念事实微胶囊单轮撤走后，仅由机身 `Afterglow` 延续 2–4 轮克制沉静或戒备情绪余波，且零设定字面泄漏」**。

## 前置依赖与参考
- `#013`（`false_free_will_dynamic_threshold_poc_013` 单标量已验证基线）与 `#014`（`sparse_synaptic_bridge_poc_014`）
- `kb/chassis_afterglow_and_attitude_handoff_charter.md`
- `kb/negative_q85_gate_and_plasticity_handoff.md`
- `kb/sparse_synaptic_bridge_m_world_findings.md`

## Stage-0 承接备忘（2026-12-01 · 承接 `#013` 核销归档）
- `#013`（`false_free_will_dynamic_threshold_poc_013`）已基于下游 `Cartridge #007` 实测凭证独立核销归档（`completed`）；其单标量负向 `q85_neutral` 跨零门控原语（`active_pos = pre_pos > theta_eff_pos`，`G_j = max(theta_base_j - q85_neutral_j, 0)`）尚未落入 `magician` 源码，由本任务 Stage-0 在新建 `orrery/afterglow.py` 时首步迁入并作为多通道 `Afterglow` 引擎的底层基线。
