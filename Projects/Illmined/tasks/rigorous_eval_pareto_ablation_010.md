---
id: rigorous_eval_pareto_ablation_010
title: 构建防噪严格评测、纯量化帕累托对照与三档剪枝消融实验
status: completed
priority: high
tags:
- milestone-1
- eval
- pareto
- ablation
session: conversation://6626c5dd-3e30-49a7-82f7-b805bbd3de9d
---

# 构建防噪严格评测、纯量化帕累托对照与三档剪枝消融实验

## 任务目标与背景
在正式跑 Qwen3-8B 前，先完成四项严谨度补强与实证对照：
1. 修复评测可信度：实现同进程交替重复（5 轮，中位数 + IQR）的配对速度基准，消除发热/降频假加速；升级完整评测默认规模（HellaSwag 500 题、WikiText-2 16K tokens、6 篇虚构盲测明确拆分 dev 3 篇 + holdout 留出 3 篇独立报告）。
2. 纯量化帕累托对照：支持 3-bit (g64/g32) 与 4-bit 等纯量化基线，绘制“物理内存 / KV Cache — PPL / HellaSwag / Holdout ICL — 真实配对速度”帕累托曲线，验证剪枝相对纯量化是否有净收益。
3. 最小三档消融实验：新增 `--no-ridge` 开关，实测对比直接切片 vs +残差岭回归 vs +局部重构三档贡献，决策局部重构去留。
4. 补齐随机小 Qwen3 MLX 端到端集成测试，并交由 `ops` 规范提交 Milestone 1 代码。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证（70/70 测试 + 10 组全量严格评测 + 6 组 ABBA 配对测速 + 三档消融）**：
   - 合并后全量单测与 Metal GPU 集成测试：`.venv/bin/python -m unittest discover -s tests -v` **70/70 passed**（`1.797s`，0 skipped，含随机小 Qwen3 三维剪枝→4-bit 落盘→`strict=True` 重载前向集成测试）。
   - 全量严格评测（`Qwen/Qwen3-1.7B`，500 题 HellaSwag + 16,384 Token PPL + 3 Dev / 3 Holdout 虚构盲测 + 6 题开放生成 + 5 轮 ABBA 同进程配对测速，全程 22m11s）：
     - **纯量化帕累托**：`Q3 g32`（`0.801 GB`, `PPL 31.90`, `HellaSwag 45.2%`, `Holdout ICL 100%`, Decode `+0.8%`）静态质量全面领先剪枝；`FFN 25% + Ridge`（`0.764 GB`, `PPL 35.40`, `HellaSwag 41.4%`, `Holdout ICL 100%`, `0/6` 复读）反超 `Q3 g64`（`0.701 GB`, `PPL 40.88`, `HellaSwag 39.6%`）。
     - **真实 ABBA 配对速度**：`Q3 g32/g64` 几乎零加速（Decode `+0.8%/+1.7%`）；`FFN 25%` Prefill `+15.0%` / Decode `-1.4%`；`Drop 2L` Prefill `+9.3%` / Decode `+7.9%`；`3D` Prefill **`+19.6%`** / Decode **`+14.0%`** 且 KV `-16.5%`。
     - **三档消融定论（FFN 25%）**：Tier 1 直接切片（`PPL 38.51`, `Holdout 71.4%`, `6/6` 复读崩塌）→ Tier 2 残差岭回归（**`PPL 35.40`, `HellaSwag 41.4%`, `Holdout 100.0%`, `0/6` 复读**）→ Tier 3 +25 步 AdamW（`PPL 35.67`, `HellaSwag 40.2%`, `Holdout 90.5%`, `1/6` 复读，呈过拟合净负收益，决定在快速流程中默认关闭局部重构）。
2. **交付与环境流向**：
   - 本地 Git 提交：`8754426`（`main`，22 个 `.py` 文件，`10931` 行，工作区干净，未推送远端）。
   - 知识库沉淀：`kb/pruning_pareto_and_ablation_findings.md`；完整汇总报告：`structural_pruning/outputs/eval/rigorous_1p7b/pareto_and_ablation_summary.md`。
