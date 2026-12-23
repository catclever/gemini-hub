---
title: 禁区：Training-Free 激进 3D 联合剪枝与 3D v1 产物边界
description: 严禁使用 Qwen3-8B 3D v1 产物及无恢复训练的激进 3D 联合剪枝（三重根因：y_rms 误剪浅末层、L30-32 连续删 3
  层、0 训练硬叠三维）；同时界定 v2 修复版 + 恢复蒸馏/QLoRA 仍属未证伪边界。
date: '2026-12-23'
---

# 禁区：Training-Free 激进 3D 联合剪枝与 `3D v1` 产物边界

> **定论日期**：2026-12-23 | **证据来源**：`structural_pruning/outputs/eval/rigorous_8b/qwen3_8b_3d_drop3_gqa12_ffn20_sens_q4.json`

## 1. 实测崩坏证据（`Qwen3-8B 3D v1`）

- 配置：`Drop3L + GQA12% + FFN20%`（`sens v1`，`6.448B`，Weight `3.378 GB`，KV@2K `232 MB (-19.4%)`）
- 结果：
  - **Fictional ICL Gate**：`FAIL`（整体召回 `86.4%`，较基线 `-11.4 pp`；Dev `82.6%` / Holdout `90.5%`；Exact Pass 暴跌至 `57.1%`）
  - **WikiText-2 16K PPL**：`36.814`（原版 `11.809` 的 `3.12×`）
  - **HellaSwag-500**：`47.20%`（`-9.4 pp`）
  - **Open-Gen**：**`5/6` 复读**（Loop Rate `83.3%`，Q83 Distinct-2 `0.121`、Q102 Distinct-2 `0.106`）

## 2. 崩坏的三重叠加根因

1. **`sens v1` 旧版 `y_rms` 离群值归一化陷阱**：将浅层 `L00–L04`、`L06`、`L16` 及末两层 `L34–L35` 全部误剪 `-45%`（`12288 → 6784`），严重破坏输入嵌入对齐与输出投影。
2. **连续删层（缺少 `max_consecutive_drops=2` 保护）**：`dropped_original_layers = [32, 31, 30]`，直接连续掏空 3 个深层并紧接被砍残的 `L34–L35`。
3. **Training-Free 硬叠三个维度**：在仅 128 条校准样本、零恢复训练（无 KL 蒸馏 / QLoRA）的前提下同时改动深度、GQA KV 头与 FFN 宽度，累积分布偏移远超闭式残差 Putri Ridge 的补偿能力。

## 3. 明确禁用边界 vs 尚未证伪边界

- **明确禁止使用**：
  - `qwen3_8b_3d_drop3_gqa12_ffn20_sens_q4`（`3D v1`）产物；
  - 任何 **不接恢复训练（Training-free）** 的激进 3D 联合剪枝（同时大幅删多层 + GQA + FFN）。参考单维 `FFN 25% sens v2`（修复后）单独已达 PPL `20.329` / HellaSwag `47.20%`，再叠删层与 GQA 在无微调下很难达到实用质量。
- **严谨尚未证伪（允许未来验证，但需明确前提）**：
  - 使用修复后的 `sens v2`（`median_t(||h_mid||_2)` + 浅/末层 `<=10%` 护栏）+ `max_consecutive_drops=2` 跑 3D 剪枝，**并且后续接入恢复蒸馏（KL Distillation）或 QLoRA 微调**；
  - 仅在明确追求 **KV Cache 缩减（如 `-19.4%`）+ Decode 真加速（`+20%`）** 且愿意投入微调恢复成本时，才值得重启该组合。
  - 若目标是不掉精度（0% PPL/HellaSwag 损失）的真提速，应绕开 training-free 3D 剪枝，直接走无损自投机解码路线（`stage2_4bit_dynamic_decode_009`）。
