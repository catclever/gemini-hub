---
title: Qwen3 结构化真剪枝实证铁律与校准规范
description: Qwen3 结构化真剪枝三大实证铁律（BOS 注意力汇保护、残差 Putri 岭回归防过拟合、ChatML 非思考边界校准）与 MLX 64对齐
  4-bit 落盘规范。
date: '2026-12-23'
---

## 1. BOS 注意力汇（Attention Sink）神经元保护铁律
- **现象**：Qwen3 浅层（`L0–L2`）存在专门在序列位置 0（BOS）触发超大激活的 FFN 神经元，用于为后续所有 Token 锚定注意力汇。
- **实证教训**：若在通道重要性打分（`sq_sum`）或 Gram 矩阵中跳过位置 0（`[:, 1:, :]`），这些神经元得分归零被误剪，直接导致 `L05–L25` 重构 MSE 暴涨 4×（`37 → 144`）、ICL 召回从 `95.7%` 跌至 `0.0%` 并全线乱码。
- **工程铁律**：校准打分、Gram 累加与局部重构**必须包含位置 0 全序列**，并通过浅层低剪枝权重（`0.15`）保护前 ~15% 浅层及末两层。

## 2. 残差岭回归（Residual Putri）与 `N/P` 过拟合防护律
- **零中心岭回归的坑**：普通岭回归 `(X^T X + λI) W^T = X^T Y` 在异常值层（如 Qwen3 `L02`）会因阻尼过大把权重拉向 `0`，导致 MSE 反升 10×。
- **正确做法**：求解以原始切片权重 $W_0$ 为锚点的残差方程 `(X_P^T X_P + λI) ΔW^T = X_P^T (Y - X_P W_0^T)` 并返回 `W_0 + ΔW`，叠加**严格单调守卫**（`mse_ridge >= mse_naive` 时自动回退）。
- **过拟合阈值**：当校准 Token 总数 $N$ 与存活通道数 $P$ 比值偏低（如 $N/P < 5$）时，过小阻尼（`rel_lambda = 1e-3`）会严重过拟合校准集（校准 MSE 更低，但泛化 PPL 与生成崩坏）。生产默认配置必须使用 `rel_lambda = 0.05` 与 `calib_samples >= 128`（配合温和的 `recon_lr = 5e-5` 能量归一化 `AdamW` 局部微调）。

## 3. Thinking 指令模型 ChatML 边界校准律
- **现象**：若校准集仅含纯文章段落而不含 Qwen3 的推理期对话模板边界（`<|im_start|>assistant\n<think>\n\n</think>\n\n`），负责抑制非思考模式下独白泄漏的 FFN 通道在校准期间几乎零激活而被误剪，导致开放生成输出 `</think>` 循环或思考独白泄漏（如 `"Okay, I need to..."`）。
- **工程铁律**：对 Qwen3 架构执行物理剪枝时，校准集必须混入约 **25% 经 `apply_chat_template([user], add_generation_prompt=True, enable_thinking=False)` + 直接回答拼接的 ChatML 双语样本**（其余约 25% 英文散文/技术语料 + 50% 中文通用语料，严禁与任何评测集重叠）。
- **实测效果（`Qwen3-1.7B` 25% FFN 剪枝 → 4-bit g64）**：混入 ChatML 校准后，虚构盲测达 **100.0%（23/23 事实全中、0 复读）**，开放生成复读率从 `100%` 归零至 **`0.0%`**，同时物理权重 `-15.3%`、Prefill `+36.7%`、Decode `+32.7%`。

## 4. Qwen3 + MLX 异构 4-bit 落盘约束
- 存活 FFN 宽度必须强制 **64 对齐（`P % 64 == 0`）**，以零填充兼容 `mlx.nn.quantize(..., bits=4, group_size=64)`。
- 异构每层维度统一记录于 `pruned_config.json`（含 `kept_layer_indices`、`layer_intermediate_sizes`、`layer_kv_heads`、`layer_q_heads`、`quantization`），由 `structural_pruning/io.py` 负责 `strict=True` 无损落盘与重载。
