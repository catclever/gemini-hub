---
title: '#076 零参数探针保留结论：992-D h_tokens 已含语序，系算术平均将其抵消'
description: 'Retained zero-parameter finding from #076 (rule-trained heads discarded
  per graveyard/rule_defined_struct_pooling_forced_repulsion_trap_076.md): P1 6-layer
  RoPE h_tokens (992-D complement) inherently preserves word-order signal, and only
  the final arithmetic mean pooling step cancels it out. Future pooling upgrades must
  use natural downstream reconstruction + teacher semantic anchoring rather than hand-crafted
  perturbation rules.'
date: '2026-11-21'
---

# [已作废归档至 Graveyard] #076 零参数探针保留结论说明

> **注意**：`#076` 中基于手写规则 + 强制负余弦训练的池化头已由用户评审废弃，完整复盘与防坑规则见 `graveyard/rule_defined_struct_pooling_forced_repulsion_trap_076.md`，对应实验脚本与单测已清理删除。

## 唯一保留的可靠实证结论（零新增参数）
在冻结 `charencoder_pt_v2_step_16000` 的 `992-D` 正交语义补空间（`||W_sub @ h_perp||_max = 5.78e-6`）上：
- 算术平均池化（`s_pool` / `z_god`）在 12 组主宾互换句对上余弦为 `+0.989` / `+0.988`；
- 不训练任何参数，直接计算 `h_perp` 的 1 阶时序斜率矩平均余弦降至 `+0.053`（典型如「消防员救出老人 vs 老人救出消防员」为 `-0.765`，而语序未变的肯定/否定句保持 `+0.834`）。
- **结论**：6 层 RoPE 编码器的 `h_tokens` 本身保留了句内位置与语序差异，系最后一步算术平均将其抵消。后续池化升级必须由**真实下游写字重建任务 + 语义锚定**或**自然语序敏感监督**驱动，禁止使用手写扰动规则强推负余弦。
