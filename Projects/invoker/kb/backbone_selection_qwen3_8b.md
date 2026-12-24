---
title: 主力底座拍板：Qwen3-8B（Step 1 后决策）
description: Step 1 后拍板 Step 3 主力底座为 Qwen3-8B：全 36 层 full_attention 覆盖 L15–L27 风格密集区、低复读底噪
  (rep4=0.0106)、Colab L4 BF16 与 Mac MLX 8-bit 友好。
date: '2026-11-25'
domain: substrate-sae-corpus
---

# 主力底座拍板：`Qwen3-8B`

- **决策日期**：`2026-11-25`（公主拍板确认）
- **决策依据（Step 1 `#003` 三基座实测对比 `step1_backbone_comparison_report.md`）**：
  1. **架构全量可挂钩**：`Qwen3-8B` 全部 36 层均为标准 Dense GQA `full_attention`（`d=4096`），而 `L15–L27` 恰好是中文文学风格特征最密集的中深语义区，自训中文 SAE 不会受混合线性注意力层限制（对比 `Qwen3.5-9B` 仅 8 层 `full_attention`、`Gemma 4 E4B` 社区 SAE 仅覆盖 `L35`）。
  2. **基座生成底噪极低**：Clean 基座在 `WMT21 PPL = 51.33`，4-gram 复读率仅 `rep4 = 0.0106`（对比 `Qwen3.5-9B` Base `rep4 = 0.0871` 高出 8 倍）。
  3. **跨端硬件兼容性**：BF16 权重约 `16 GB`，Colab `L4`（`22.03 GiB`）单卡即可轻松加载并在线流式采集激活/自训 `PP-MSAE`（对比 `Qwen3.5-9B` 19.13 GiB 在 L4 OOM 必须升 A100）；本地 64GB Mac MLX 亦可宽裕运行 `8-bit` / `bf16`（严禁 `4-bit`）。
- **下游影响**：Step 3（`#005`）路线 2B `PP-MSAE` 与稀疏元丹炉及 Step 2（`#004`）主特征提取对齐 `Qwen3-8B`；仍通过 `BackboneAdapter` 保持抽象隔离。
