---
id: tree_speculative_mlx_tile_saturation_015
title: Milestone 3：超小草稿 / EAGLE-3 树状验证吃满 MLX L=16..32 Tile 平台
status: backlog
priority: high
tags:
- milestone-3
- tree-attention
- eagle3
- speculative
- lossless
session: null
---

# Milestone 3：超小草稿 / EAGLE-3 树状验证吃满 MLX L=16..32 Tile 平台

## 任务目标与背景
Milestone 3 探索方向 2：利用 Apple Silicon MLX 4-bit `qmm` 在 `L=6..32` 处于免费 32-row Tiled 平台期（耗时恒约 101–114 ms，均摊低至 3.37 ms/tok，理论 5.3× 吞吐）的底层硬件规律，实现全任务通用无损加速。
核心候选路线：
1. 超小草稿模型（如 `Qwen/Qwen3-0.6B` Q4, ~0.35 GB）或轻量 EAGLE-3 / Draft 头，将 $c_{\text{draft}}$ 压至 $\le 0.08$；
2. 树状投机验证（Tree-Attention Parallel Verify），单次验证并行核验 16–32 个候选分支节点，把免费 32-row Metal Tile 吃满，在通用推理/写作/代码上都打出 `>1.3×` 甚至更高无损加速。
参考知识库：kb/mlx_qmm_l6_cliff_and_pld_optimal_defaults.md、kb/graveyard/training_free_block_skip_self_spec_nogo.md。
交接备注：来自会话 6626c5dd-3e30-49a7-82f7-b805bbd3de9d 讨论立项，尚未启动。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
