---
title: Soft Prompt KL 蒸馏流形超球壳锚定规范
description: Stage B Top-K KL 蒸馏中必须设置 AdamW(weight_decay=0.0) 并启用保角超球壳信赖域投影 [(1-b)r_0,
  (1+b)r_0]，防止温度放大梯度导致 Soft Token 径向漂移。
date: '2026-11-13'
---

# Soft Prompt KL 蒸馏流形超球壳锚定规范 (Manifold Sphere Anchoring)

## 背景与踩坑根因
在 `pipeline/logic_trainer.py` Stage B（温度缩放 Top-K Forward KL 蒸馏）中，Soft Prompt 初始位于基座词表嵌入均值 L2 范数超球面 $r_0 = \frac{1}{|V|}\sum_i \|W_{\text{emb}}[i]\|_2$ 上。若直接使用默认 `AdamW`：
1. **原点权重衰减冲突**：`mlx.optimizers.AdamW` 与 `torch.optim.AdamW` 的默认解耦 `weight_decay=0.01` 将参数拉向原点 `0`，与流形正则项 $\lambda_{\text{norm}}(\|p_t\|_2 - r_0)^2$ 形成反向对抗。
2. **温度放大与自适应步长拉伸**：KL 散度项带有 $T^2$ 梯度补偿（如 $T=2.0 \Rightarrow T^2=4.0$），配合 Adam 逐坐标 $m/\sqrt{v}$ 归一化步长，优化器倾向于沿径向拉伸个别 Soft Token 模长（在无早期 RMSNorm 抑制或较大 `lr` 下可达 $2 r_0$）以放大 `Q @ K^T` 注意力打分。

## 强制架构约束
1. **显式关闭原点衰减**：在 `MLX` 与 `PyTorch` 双端的 Soft Prompt 优化器中必须显式指定 `AdamW(..., weight_decay=0.0)`。
2. **保角超球壳信赖域投影 (`manifold_band_ratio`)**：在每次 `optimizer.update` / `optimizer.step()` 之后（MLX 置于 `@mx.compile` 闭包内，PyTorch 置于 `with torch.no_grad():` 内），对每个 Soft Token 行向量的 L2 模长夹紧至区间 $[(1 - b) r_0, (1 + b) r_0]$（默认 $b = 0.25$，可通过 `--manifold_band 0.0` 关闭），在 100% 保留学习到的方向角对齐的同时严格杜绝径向发散，并将 `manifold_band_ratio` 持久化至 `manifest.json["logic"]`。
