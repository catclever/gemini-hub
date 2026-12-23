---
title: 结构化剪枝帕累托对照、ABBA 配对测速与三档消融定论
description: Qwen3-1.7B 防噪严格评测（500 HellaSwag / 16K PPL / Holdout ICL / ABBA 配对测速）、纯量化帕累托对照与三档剪枝消融实证定论。
date: '2026-12-23'
---

## 1. ABBA 同进程配对测速物理规律（Apple M2 Max, `Qwen3-1.7B` vs Q4 g64）
单次跨时段测速会被 macOS GPU 发热降频放大出虚假的 +30%–44% 提速；**必须使用同进程 ABBA 5 轮交替配对中位数（`structural_pruning/eval/paired_speed.py`）**：
- **纯 3-bit 量化（`Q3 g32` / `Q3 g64`）**：权重分别缩减 `-11.2%` / `-22.3%`，但 3-bit 反量化开销抵消了带宽收益，实测速度几乎为零增益（Prefill `-2.3%` / `-0.5%`，Decode `+0.8%` / `+1.7%`）。
- **纯宽度剪枝（`FFN 25%`）在小模型（1.7B, 0.76 GB）上**：Prefill 与 FLOPs 线性提速 **`+15.0%`**，但 Decode 受限于 28 层 Metal Kernel 发射开销，提速仅 **`-1.4%`**（几乎持平）。
- **删层与三维合体（`Drop 2L` / `3D`）**：物理减少层数直接削减每步 Kernel Dispatch 次数——`Drop 2L` 实测 Prefill `+9.3%` / Decode **`+7.9%`**；`3D (Drop2L+GQA10+FFN15)` 实测 Prefill **`+19.6%`** / Decode **`+14.0%`** 且 KV Cache **`-16.5%`**。

## 2. 纯量化帕累托对照结论（500 题 HellaSwag + 16K PPL + 3 Dev / 3 Holdout 虚构盲测）
- **静态权重体积—精度帕累托**：在 `Qwen3-1.7B` 上，`Q3 g32`（`0.801 GB`）以 `PPL 31.90`、`HellaSwag 45.2%`、`Holdout ICL 100%` 全面压制同体积剪枝 4-bit；但 `FFN 25% + 残差岭回归`（`0.764 GB`, `PPL 35.40`, `HellaSwag 41.4%`, `Holdout ICL 100%`, `0/6` 复读）**反超 `Q3 g64`**（`0.701 GB`, `PPL 40.88`, `HellaSwag 39.6%`, `Dev ICL 82.6%`）并落于帕累托前沿。
- **结构化真剪枝相对纯量化的净收益定位**：**不在静态权重压缩率本身**，而在纯权重化无法触及的三个维度——① **真实 Prefill/Decode 加速**（尤其删层减少 Dispatch 深度）；② **长上下文 KV Cache 物理缩减**（GQA + 删层）；③ **与 4-bit/3-bit 叠加时的下界互补**。

## 3. 三档消融定论（`Qwen3-1.7B` FFN 25% 同宽 1.457B / 0.764 GB）
- **Tier 1（仅直接切片 `--no-ridge --recon-steps 0`）**：`PPL 38.51`、`HellaSwag 40.8%`、`Holdout ICL 71.4%`、开放生成 **`6/6` 全部复读崩塌**。
- **Tier 2（+ 残差 Putri 岭回归 `--recon-steps 0`）**：`PPL 35.40`、`HellaSwag 41.4%`、**未见 Holdout ICL `100.0%`（21/21）**、开放生成 **`0/6` 复读**，剪枝耗时仅 ~75s——**残差岭回归是核心收益来源**。
- **Tier 3（+ 25 步局部 AdamW 重构）**：`PPL 35.67`（退化）、`HellaSwag 40.2%`（`-1.2 pp`）、`Holdout ICL 90.5%`（`-9.5 pp`）、`1/6` 复读，且多花 60% 时间——**128 样本 25 步小步数 AdamW 属于校准集过拟合，呈净负收益**。
- **生产决策**：在快速剪枝（`calib_samples <= 256`）工作流下，默认关闭小步数局部重构（`--recon-steps 0`），仅保留残差 Putri 岭回归；若未来需开启局部重构，须按 Free-Lunch 论文扩展至千级样本多轮重构。
