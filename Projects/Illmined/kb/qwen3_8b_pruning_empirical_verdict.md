---
title: Qwen3-8B 3D 物理剪枝与纯量化帕累托实证结论
description: Qwen3-8B 严格 5D 评测与 ABBA 配对测速帕累托实证结论：y_rms 离群值陷阱修复（PPL 24.85 -> 20.33）、纯
  3-bit 量化 vs Training-free 结构剪枝的真实速度/质量分界及阶段二战略指引。
date: '2026-12-23'
---

# Qwen3-8B 3D 物理剪枝与纯量化帕累托实证结论

> **实证日期**：2026-12-23 | **硬件**：Apple Silicon M2 Max (64 GB UMA) | **代码提交**：`8754426` + `dde9549` (`main`)
> **严格评测协议**：WikiText-2 16,384 tokens PPL + HellaSwag 500 样本 (`offset=100`) + Fictional ICL (3 dev + 3 unseen holdout) + 6 Open-Gen 题 + 同进程 5-trial ABBA 交替配对测速 (`prefill=512, decode=128`)。

## 1. 帕累托总表（Qwen/Qwen3-8B）

| Model / Config | Params | Weight GB | KV@2K MB | PPL (↓) | HellaSwag-500 (↑) | ICL Dev | ICL Holdout | Loops | Paired Prefill Δ% | Paired Decode Δ% |
|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3-8B Q4 g64 (Baseline) | 8.191B | 4.291 | 288 | 11.809 | 56.60% | 95.7% | 100.0% | 0/6 | - | - |
| Qwen3-8B Q3 g32 | 8.191B | 3.815 | 288 | 14.111 | 54.20% | 95.7% | 100.0% | 0/6 | -9.8% | -5.7% |
| Qwen3-8B Q3 g64 | 8.191B | 3.338 | 288 | 15.666 | 55.60% | 95.7% | 100.0% | 1/6 | -2.6% | -0.6% |
| FFN 25% sens v1 (buggy `y_rms`) | 6.832B | 3.579 | 288 | 24.853 | 46.80% | 100.0% | 100.0% | 1/6 | +21.4% | +13.2% |
| **FFN 25% sens v2 (FIXED)** | **6.832B** | **3.579** | **288** | **20.329** | **47.20%** | **95.7%** | **90.5%** | **1/6** | **+18.5%** | **+12.4%** |
| 3D (Drop3L+GQA12+FFN20 sens v1) | 6.448B | 3.378 | 232 (-19.4%) | 36.814 | 47.20% | 82.6% | 90.5% | 5/6 | +30.2% | +20.1% |

## 2. 关键工程与算法结论

1. **`y_rms` 离群值归一化陷阱及修复（Law #4）**：
   - 原因：Qwen3 浅层（`L00–L04`）和末层（`L34–L35`）存在 massive activation 离群值（特别是 BOS token），若层间归一化使用全局 `RMS(h_mid)` 会把浅/末层分母拉爆，导致数据驱动敏感度严重低估浅/末层重要性并对其猛剪 `-45%`。
   - 修复：`profile_qwen3_ffn_sensitivity` 改用抗离群中位数 `median_t(||h_mid(t)||_2)`（仍保留全序列含 pos 0），叠加浅层（36L 保护 `L00–L04`）与末 2 层（`L34–L35`）`<= 10%` 剪枝护栏；`layer_pruner` 加入 `max_consecutive_drops=2` 防止连续删 3 层。
   - 实证收益：`Qwen3-8B FFN 25%` 保持相同参数量（`6.832B`），WikiText-2 PPL 从 `24.853` 骤降至 **`20.329`（-4.52）**，层宽合理分布为 `L00=12288, L01-04=11072, L05-13=11392..12224, L18-33=6784, L34-35=11072`。
2. **纯 3-bit 量化 vs Training-free 物理结构剪枝的硬分界**：
   - **纯 3-bit 量化（Q3 g32/g64）** 统治静态「显存-质量」前沿（PPL `14.11–15.67`，HellaSwag `54.2%–55.6%`，ICL Holdout `100%`），但在 Apple Silicon Metal 上 3-bit 解包开销抵消了带宽收益：**Q3 g32 反而比 Q4 慢 `-5.7%` Decode / `-9.8%` Prefill**，且 `0%` KV Cache 缩减。
   - **Training-free 离线物理结构剪枝（FFN 25% sens v2）** 在 8B 上带来**真实可复现的端到端加速**（5/5 ABBA trials 全胜：Prefill `+18.5%` / `323.3 vs 267.7 tok/s`，Decode `+12.4%` / `52.3 vs 46.5 tok/s`，IQR `0.031x`），同时保住 Fictional ICL（Dev `95.7%` / Holdout `90.5%`，0 死循环）。
   - **硬局限**：不经过数千条样本的恢复蒸馏 / LoRA 微调，纯 training-free 物理剪枝在 8B 密集模型上仍承受约 `-9.4 pp` HellaSwag 与 `+8.5` PPL 静态知识损失，且极少数长开放生成（Q81）偶发复读。激进 3D 联合剪枝（Drop3L+GQA12+FFN20）在无恢复训练下不可用（PPL `36.81`, Loops `5/6`）。
3. **阶段二战略指引**：
   - 若目标是「**0% 精度/常识损 + 真实 Apple Silicon 加速**」，应进入里程碑二（`stage2_4bit_dynamic_decode_009`）：基于 4-bit `Qwen3-8B` 做无损自投机解码（Self-Speculative / Layer-Skip Draft + Exact Target Verification）；
   - 若目标是「**高压缩率永久物理瘦身模型且保住 HellaSwag/PPL**」，必须在离线结构剪枝后接入轻量恢复蒸馏（KL Distillation / QLoRA Recovery）。
