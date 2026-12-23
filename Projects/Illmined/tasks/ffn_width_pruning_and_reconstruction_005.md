---
id: ffn_width_pruning_and_reconstruction_005
title: 维度一：FFN 64对齐宽度剪枝、局部重构与4-bit导出加载
status: completed
priority: high
tags:
- milestone-1
- ffn-pruning
- 4bit
session: conversation://6626c5dd-3e30-49a7-82f7-b805bbd3de9d
---

# 维度一：FFN 64对齐宽度剪枝、局部重构与4-bit导出加载

## 任务目标与背景
Milestone 1 Step 2（维度一）：实现 Qwen3 FFN 64 对齐结构化宽度剪枝 + Putri 闭式岭回归 down_proj 更新 + Free-Lunch 单 Transformer Block 局部 AdamW 激活重构 + 异构剪枝模型导出/加载与一键 4-bit 量化（group_size=64）。先在本地 Qwen/Qwen3-1.7B 上冒烟跑通并过五维评测。设计文档：/Users/kael/.gemini/Projects/Illmined/design/2026-12-23_two_stage_structural_pruning_plan.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证（单测 + M2 Max 实机 4-bit 物理剪枝与五维评测）**：
   - `dev` 沙盒纯 Python 语法检查与单测：`.venv/bin/python -m py_compile ...` 退出码 `0`；`.venv/bin/python -m unittest discover -s tests -v` **37/37 passed** (`0.063s`)。
   - M2 Max Metal GPU 实机全链路验收（`Qwen/Qwen3-1.7B`，25% `gentle_middle` 64对齐 FFN 剪枝 + 残差 Putri 岭回归 `lambda=0.05` + 单块 `AdamW` 局部重构 + ChatML 双语校准 + 4-bit 落盘重载，全程 `122.2s`）：
     - 物理瘦身：逻辑参数 `1.721B -> 1.457B`（`-15.3%`），4-bit 权重 `0.902 GB -> 0.764 GB`（`-15.3%`），活跃统一内存 `1.029 GB -> 0.892 GB`（`-13.3%`），`strict=True` 磁盘重载无损。
     - 质量门禁：虚构盲测 **100.0% PASS（23/23 事实全命中、8/8 整题通过、0 复读，与 4-bit 原版 Δ+0.0 pp）**；开放生成 `Distinct-2 = 0.750`、`Distinct-3 = 0.836`、复读率 **`0.0%`**；WikiText-2 PPL `38.006`；HellaSwag `30.00%`。
     - 端到端速度：Prefill `1214.3 -> 1660.4 tok/s`（**`+36.7%`**），Decode `121.3 -> 160.9 tok/s`（**`+32.7%`**）。
2. **交付产物**：
   - 核心引擎：`structural_pruning/{schedules.py, calibration.py, io.py, ffn_pruner.py, prune_cli.py}` 与单测 [test_ffn_pruning.py](file:///Users/kael/workbench/Illmined/tests/test_ffn_pruning.py)，已打通 `eval/runner.py` 自动识别 `pruned_config.json`。
   - 验收报告与成品：`structural_pruning/outputs/pruned/qwen3_1.7b_ffn25_gentle_chatml_q4/` 与 `structural_pruning/outputs/eval/qwen3_1.7b_ffn25_gentle_chatml_q4_fast.{json,md}`。
