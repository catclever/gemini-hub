---
id: pruned_model_qlora_distill_recovery_014
title: Milestone 3：剪枝后轻量恢复蒸馏 / MLX QLoRA Recovery
status: backlog
priority: high
tags:
- milestone-3
- recovery
- qlora
- distillation
session: null
---

# Milestone 3：剪枝后轻量恢复蒸馏 / MLX QLoRA Recovery

## 任务目标与背景
Milestone 3 探索方向 1：给离线物理剪枝补齐“最后一公里”——基于已落盘的 `structural_pruning/outputs/pruned/qwen3_8b_ffn25_sens_v2_q4`（6.83B, 3.58 GB, +12.4% Decode / +18.5% Prefill）做轻量恢复训练（KL 知识蒸馏 / MLX QLoRA Recovery）。
目标：修复纯 training-free 剪枝在 HellaSwag (-9.4 pp) 和 WikiText-2 PPL (+8.52) 上的静态知识损失，验证能否造出「3.5 GB + 真快 +12%~18% + 精度追平甚至超过原版 Q3/Q4」的端侧真瘦身模型；后续如验证通过，还可评估 `sens v2 + max_consecutive_drops=2` 下的 3D 联合剪枝 + 恢复微调。
参考知识库：kb/qwen3_8b_pruning_empirical_verdict.md、kb/graveyard/training_free_aggressive_3d_pruning_boundary.md。
交接备注：来自会话 6626c5dd-3e30-49a7-82f7-b805bbd3de9d 讨论立项，尚未启动。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
