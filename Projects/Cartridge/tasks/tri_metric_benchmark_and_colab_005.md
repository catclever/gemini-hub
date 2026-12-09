---
id: tri_metric_benchmark_and_colab_005
title: 三维量化基准评测管线与 Colab Qwen3.5 一键炼卡工坊
status: completed
priority: medium
tags:
- v2
- benchmark
- colab
session: null
---

# 三维量化基准评测管线与 Colab Qwen3.5 一键炼卡工坊

## 任务目标与背景
1. 升级 pipeline/evaluate.py（并将 pipeline/evaluate_pt.py 收敛为 --backend torch 薄兼容包装），支持 --backend {auto,mlx,torch} 批量评测 Base vs Cartridge v1 (RepE+CE) vs Cartridge v2 (SAE Slice+KL)，新增三项硬指标：
   - 跨场景话题泄漏率（Topic Leakage Rate）：在无关现代场景题上统计原样本高频具象实体词出现率；
   - 去人工截断保护后的 256 Token 4-gram 复读坍缩率（4-gram Repetition Rate）；
   - LLM Pairwise 盲评胜率（隐藏标签由裁判模型对修辞神韵与逻辑自然度盲评），导出结构化 JSON 与 Markdown 对比报表。
2. 提供面向 Google Colab（Qwen3.5-27B + Qwen-Scope）的一键制卡/蒸馏/评测工作流 notebooks/colab_qwen35_v2_factory.ipynb 及跨场景测试集 pipeline/input/modern_transfer_30.txt，同步更新 README.md。
3. 在 Tests/test_evaluate_v2.py 编写单元测试验证三项指标统计逻辑与报表生成。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (Dual-Track Substantive Verification)
- **质量验证 (Quality Verification)**:
  - 执行命令: `uv run --no-sync python -m unittest Tests/test_evaluate_v2.py -v`
  - 实证结果: **`Ran 9 tests in 2.486s — OK`**（9/9 全部通过，0 skip），覆盖 `modern_transfer_30.txt` 30 条现代跨域零实体泄漏测试集校验、Topic Leakage Rate (TLR) 判定（自动排除 Prompt 已提及词）、4-gram Repetition Rate (RR) 退化检测、Position-Swap 双盲 LLM Judge 位置偏置抵消、`MLXBackend` 与 `TorchBackend` 端到端三维评测报表导出、`evaluate_pt.py` 向后兼容转发，以及 `notebooks/colab_qwen35_v2_factory.ipynb` JSON 结构完整性与零硬编码密钥扫描。
- **交付追踪 (Delivery Trace)**:
  - 已由 `merger` 合入主工作区并清理 `_task_005` 临时草稿：`pipeline/evaluate.py`、`pipeline/evaluate_pt.py`、`pipeline/input/modern_transfer_30.txt`、`notebooks/colab_qwen35_v2_factory.ipynb`、`README.md`、`Tests/test_evaluate_v2.py`。

- **v2.0 基线 Commit**：`main@834093622c71b399129df009e0d6a1dbfa63e764` (`8340936`, 36 files changed, zero `.env` / `.bak` / `_task_*`)。
