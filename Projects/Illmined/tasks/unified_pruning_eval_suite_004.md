---
id: unified_pruning_eval_suite_004
title: 构建结构化剪枝五维评测基座与多篇虚构知识盲测门禁
status: completed
priority: high
tags:
- milestone-1
- eval
- icl
session: conversation://6626c5dd-3e30-49a7-82f7-b805bbd3de9d
---

# 构建结构化剪枝五维评测基座与多篇虚构知识盲测门禁

## 任务目标与背景
构建 `structural_pruning/eval/` 统一五维评测基座，解决历史评测脚本漏洞（PPL L>1 回退、MT-Bench 缺 apply_chat_template、校准集泄漏、缺少真实 tok/s 与内存追踪），作为三维真剪枝（Milestone 1）的硬性验收尺。

核心组件与验收要求：
1. 多篇虚构知识盲测套件（Fictional ICL Blind Test）：内置 5~6 篇全新虚构设定短文（含原“泽塔星/晶体瘟疫/光流盾”及多领域虚构专有名词/因果/数值细节），配自动化关键事实抽取与严格事实命中率评分，验证 Prefill ICL 无失忆。
2. WikiText-2 真实滑动窗口 PPL：复用 `dynamic_sparsity/benchmark/data/wikitext_test.txt`，正确计算 token-level NLL（支持可配置 stride 与 max_tokens）。
3. 防泄漏 HellaSwag 评测：复用 `dynamic_sparsity/benchmark/data/hellaswag_val.jsonl`，支持指定 offset/limit（跳过任何可能用于校准的区间）与长度归一化 log-likelihood 评分。
4. 开放生成质量与防复读检测：复用 `dynamic_sparsity/benchmark/question.jsonl`（正确套用 `tokenizer.apply_chat_template` 且禁用/控制 thinking 噪音），自动计算 Distinct-2/3、最大连续 n-gram 重复率、退化循环判定标志，并可选输出待评文本。
5. 物理资源与速度基准：精确统计模型总参数量、常驻/峰值 MLX 统一内存（GB）、长上下文理论/实测 KV Cache 占用（MB）、Prefill TTFT (tok/s) 与 Decode 吞吐 (tok/s)。
6. CLI 入口与双格式报告输出（JSON + Markdown 汇总表），支持直接传入标准 HF/MLX 模型或自定义 loader；编写完整纯 Python 单元测试在沙盒中验证所有评分器、PPL 数学、重复度检测与报告生成逻辑。

参考知识库：`/Users/kael/.gemini/Projects/Illmined/kb/asymmetric_sparsity_architecture.md`、`/Users/kael/.gemini/Projects/Illmined/kb/playbook.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证（单测 + M2 Max 实机 GPU 冒烟）**：
   - `dev` 沙盒纯 Python 语法检查与单测：`.venv/bin/python -m py_compile structural_pruning/...` 退出码 `0`；`.venv/bin/python -m unittest discover -s tests -v` **16/16 passed** (`0.017s`)。
   - M2 Max Metal GPU 实机冒烟（`Qwen/Qwen3-1.7B`, `--fast`）：
     - BF16（23s）：`1.721B` 参数 / `3.205 GB` 权重 / `224.00 MB` KV@2K / 虚构盲测 **100.0% PASS (0 loops)** / WikiText-2 PPL `20.855` / HellaSwag `45.00%` / Prefill `700.6 tok/s` / Decode `54.2 tok/s`。
     - 4-bit g64 对照（16s，`--compare`）：权重降至 `0.902 GB`（`-71.9%`），Decode 提速至 `121.3 tok/s`（`+123.7%`），虚构盲测 **100.0% PASS**，差异对比表正确输出。
2. **交付产物**：
   - 评测包：[structural_pruning/eval/](file:///Users/kael/workbench/Illmined/structural_pruning/eval/)（`fictional_icl.py`、`metrics.py`、`benchmarks.py`、`report.py`、`runner.py`）与单测 [test_eval_suite.py](file:///Users/kael/workbench/Illmined/tests/test_eval_suite.py)。
   - 冒烟报告：`structural_pruning/outputs/eval/qwen3_1.7b_bf16_fast.{json,md}` 与 `qwen3_1.7b_q4_fast.{json,md}`（outputs 目录已 gitignore）。
