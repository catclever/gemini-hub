---
title: Slot 2 × Slot 3 v2.6 共栖与制卡已证伪禁区 (#033)
description: 禁止回退旧 SAE Slot 2、将文学/`sieved_neutral`压入死区、在 L20/22 裸叠 Slot 2×3，以及 Hook
  遗漏 TurnProbeIsolationSpec 字典归一化。
date: '2026-12-11'
---

# Graveyard Guard：Slot 2 × Slot 3 v2.6 共栖与制卡已证伪禁区 (`#033`)

> **来源任务**：[`slot2_multitopic_engine_and_slot3_decoupled_cohab_integration_033`](../tasks/slot2_multitopic_engine_and_slot3_decoupled_cohab_integration_033.md)

## 1. 禁止回退为旧版 SAE + 合成改写作为默认 Slot 2
- **禁区**：将 `Qwen-Scope W64K L15+L18` 静态 SAE 切片（`--legacy_sae_cognition`）或 LLM `y_base` 合成对照重新设为默认 Slot 2 产卡主路径。
- **原因**：已由 `invoker #043/#046` 与本仓 `#033` 实证推翻；新版零合成多话题残差引擎（`slot2_cognition.py`）直接消费原著零合成语录并锁定 `raw_energy` + `causal_ema` + 解耦慢路由 + 双极收缩，无全局 `softplus`。

## 2. 严禁把文学语料 / `sieved_neutral` 塞入 `tau` / `max_off` 死区上限
- **禁区**：在 Slot 2 `tau` 校准中混入原著文学语录或 `V_lit`，或在 Slot 3 Value Forest 编译的 `max_off` 死区约束中压入 `sieved_neutral`。
- **原因**：`sieved_neutral` 仅能用于估算 `format_axis_dst`；将书内温和场景压入硬死区上限会抹平条件触发动态范围，使 `Story/Dilemma` 门控钝化；`tau` 与 `max_off` 死区必须严格锁定纯客观 `d_off` 语料。

## 3. 严禁 Slot 2 与 Slot 3 在 `L20/L22` 无解耦裸叠
- **禁区**：同时挂载占 `L20/L22` 的 Slot 2 与占 `L20/L22/L24` 的 Slot 3 而不执行 Mode A 正交+联合限幅（`res_scale=0.75, joint_max_delta_ratio=0.18`）或 Mode B 硬错层分离（`L15/18`）。
- **原因**：`#044` 实测裸叠余弦重叠高达 `~0.50`（实机验证达 `0.4892 / 0.5033`），导致 Slot 2 门控漂移 `+52.8%` 且 `rep4` 升至 `0.0246`（超过 `<= 0.020` 红线）。

## 4. 严禁在 Hook 中假定 `TurnProbeIsolationSpec` 必为类实例
- **禁区**：在 `reset_turn` / `set_turn_probe_isolation` 仅判断 `isinstance(isolation, TurnProbeIsolationSpec)` 而不转换 `.to_dict()` 产物。
- **原因**：`backend` / `player` 链路会传递字典形态 isolation；裸 `isinstance` 会静默丢弃 `user_probe_span`，导致 `prefill_lead_token_mask` 退化、`Token-0` 零触发且隐性失效。
