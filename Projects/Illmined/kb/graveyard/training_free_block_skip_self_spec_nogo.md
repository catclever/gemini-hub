---
title: 禁区：密集 Qwen3-8B 上的 Training-Free 块跳过自投机（NO-GO）
description: 密集 Qwen3-8B 上 Training-Free 块跳过自投机 NO-GO 实证：跳块 30%-50% 时接受率从 0.559 断崖跌至
  0.119（理想上限仍 <0.78x），叠加 Metal 4-bit 并行验证 beta(4)=1.62x，必须转向 c_draft <= 0.05 的零开销
  PLD/Suffix-Ngram 或超小草稿。
date: '2026-12-23'
---

# 禁区：密集 Qwen3-8B 上的 Training-Free 块跳过自投机（NO-GO）

> **定论日期**：2026-12-23 | **证据来源**：[probe_qwen_qwen3-8b_q4_k4.md](file:///Users/kael/workbench/Illmined/self_speculative/outputs/probe/probe_qwen_qwen3-8b_q4_k4.md) 与原生 `mlx_lm` 对照（`task-549` / `task-587`）。

## 1. 失败现象与实测铁证

在 `Qwen/Qwen3-8B` (4-bit g64) 上，即使共享 `KVCache` 引擎实现 **100% Bit-Identical (`PASS`)** 且零引擎开销（自研 Baseline `15.81 tok/s` vs 原生 `mlx_lm.generate_step` `12.12–14.22 tok/s`），所有 9 组免训练块跳过策略（MLP-only 30/45/60/70%、Deep-MLP 45/60%、Full-Layer 25/40/50%）在 4 领域任务上全部负加速（`0.25x–0.57x`）。

## 2. 两条硬件与数学根因

1. **未经 LayerDropout 预训练的密集模型，接受率 $\alpha$ 随跳过率断崖塌缩**：
   - `mlp_skip_30`（仅省 23.9% 权重，$c_{\text{draft}} \ge 0.76$）：总接受率 $\alpha = 0.559$（`mean_acc=2.19/4`）；
   - `mlp_skip_45`：$\alpha = 0.374$；`mlp_skip_60`：$\alpha = 0.136$；`layer_skip_50`：$\alpha = 0.119$（`mean_acc=0.46/4`）。
   - 即使在理想化无开销极限假设下（$\beta(4) = 1.05$ 且线性提速），最优 `mlp_skip_30` 的理论上限也仅 `3.19 / (4*0.76 + 1.05) = 0.78x < 1.0x`。
2. **Apple Silicon Metal 4-bit 并行验证存在显著 $\beta(K)$ 门槛**：
   - 原生 `mlx_lm` `model(L) + argmax` 实测：`L=1: 1.00x`，`L=2: 1.31x`，`L=4: 1.49x`，`L=5: 1.62x`，`L=8: 2.69x`。
   - 连外部 `Qwen3-1.7B → 8B` 草稿（Python 代码题 `draft_share=70.5%`）因 `1.7B` 带宽占比仍达 ~23% 叠加 `beta(4)=1.62x`，实测也仅 `0.93x`（`K=2`）/ `0.76x`（`K=4`）。

## 3. 绝对不要做什么与正确转向

- **严禁**：在未经 LayerDropout / Early-Exit 专项预训练的密集 Qwen3 模型上投入精力开发 Training-Free 块跳过自投机校准器。
- **正确方向**：由吞吐公式 $S = E[\text{tok}] / (K \cdot c_{\text{draft}} + \beta(K))$ 决定，在 $\beta(4) \approx 1.5\text{--}1.6$ 的 Apple Silicon 4-bit 条件下，必须把草稿开销压到 **$c_{\text{draft}} \le 0.05$**——优先测试 **零开销 CPU Prompt-Lookup / Suffix N-gram 无损自投机（$c_{\text{draft}} \approx 0.000$，无命中自动退回 $K=0$ 保证 $\ge 1.00\times$）**，或采用超小草稿模型（如 `Qwen3-0.6B` / 轻量 EAGLE 头）。
