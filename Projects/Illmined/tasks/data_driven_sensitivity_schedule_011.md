---
id: data_driven_sensitivity_schedule_011
title: 实现数据驱动逐层敏感度剪枝调度、修复帕累托配对键并落地 Tier-2 默认值
status: completed
priority: high
tags:
- milestone-1
- schedule
- sensitivity
- bugfix
session: conversation://6626c5dd-3e30-49a7-82f7-b805bbd3de9d
---

# 实现数据驱动逐层敏感度剪枝调度、修复帕累托配对键并落地 Tier-2 默认值

## 任务目标与背景
上 Qwen3-8B 前完成三项收口改进：
1. 数据驱动逐层敏感度分配（`--schedule sensitivity`）：单遍校准前向统计各层能量归一化通道扰动分数，全局二分阈值自动分配 64 对齐的每层 FFN 宽度（替代手工拍权重），保留 `max_layer_prune_ratio=0.45` 安全上限。
2. 修复 `structural_pruning/eval/pareto_table.py` 同源模型（BF16/Q4/Q3）配对速度匹配键冲突 Bug（改为 `(path, bits, group_size)` + `label` 精确匹配，并同时展示 Paired Prefill Δ% 与 Paired Decode Δ%）。
3. 落地三档消融结论：将 `prune_cli.py` / `ffn_pruner.py` / `gqa_pruner.py` 的小步数局部重构默认值改为 `--recon-steps 0`、`--gqa-recon-steps 0`（默认纯 Tier 2 残差岭回归），保留删层邻接重构 `--layer-recon-steps 15`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - `dev` 沙盒单测 72/72 passed；`merger` 合入 7 个目标文件后，M2 Max 实机运行 `.venv/bin/python -m unittest discover -s tests -v` **74/74 passed**（`3.127s`，0 skipped，含实时 Metal GPU 集成测试与同源模型 `pareto_table.py` 零碰撞校验）。
2. **交付产物**：
   - 已合入 `structural_pruning/{schedules.py, ffn_pruner.py, gqa_pruner.py, prune_cli.py, eval/pareto_table.py}` 与 `tests/{test_ffn_pruning.py, test_rigor_eval.py}`（待 Step 5 结束后连同 8B 成果统一提交）。
