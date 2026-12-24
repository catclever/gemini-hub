---
title: Qwen-Scope 不减 b_dec 约定与 Gemma-4 现成 SAE 层覆盖约束
date: '2026-11-22'
description: Step 0.5 实测坑位记录：Qwen-Scope 编码不减 b_dec（apply_b_dec_to_input=False 将 Qwen3-8B
  L20 中文 FVU 从 0.9656 降至 0.4107，下游 Cartridge sae_loader 亦受影响）；decoderesearch/gemma-4-saes
  E2B 零 full_attention 层覆盖，E4B 仅 L35 覆盖且为纯英文 Pile 训练。
domain: substrate-sae-corpus
---

# Step 0.5 实测发现的预训练 SAE 物理约束

## 1. Qwen-Scope 编码不减 `b_dec`（`apply_b_dec_to_input = False`）
- **实测对象**：`Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50` Layer 20（`TopK=50`, `d_model=4096`, `d_sae=65536`）搭配本地 `Qwen/Qwen3-8B`（`bf16`）。
- **物理特征**：`||b_dec||_2 = 79.58`，而残差流中位模长 `||h||_2 ≈ 135.5`（10 段中国名家散文/古文）。
- **公式核对**：官方 `Qwen-Scope` `README.md` 与 `app.py` 编码为 `pre = residual @ W_enc.T + b_enc`（**编码前不减 `b_dec`**），解码为 `x_hat = f @ W_dec.T + b_dec`。
- **实测对比**（`Qwen3-8B bf16 L20`）：
  - `apply_b_dec_to_input=True`（SAELens 默认做法，**错误**）：中文 FVU = `0.9656`（`cos = 0.6675`），英文 FVU = `1.1498`（`cos = 0.6201`）。
  - `apply_b_dec_to_input=False`（`Qwen-Scope` 正确做法）：中文 FVU = `0.4107`（`cos = 0.8730`），英文 FVU = `0.4281`（`cos = 0.8757`）。
- **工程影响**：`alchemy/sae_forge` 及下游 `Cartridge/pipeline/libs/sae_loader.py` 加载 `.sae.pt` / `topk_sae` 时，除非配置显式声明 `apply_b_dec_to_input: true`，否则必须设为 `False`；而 `decoderesearch/gemma-4-saes`（`cfg.json` 显式声明 `"apply_b_dec_to_input": true`）维持 `True`。

## 2. `decoderesearch/gemma-4-saes` 层覆盖极窄
- E2B (`35` 层，`full_attention = [4, 9, 14, 19, 24, 29, 34]`)：现成 SAE 仅覆盖 `{6, 17, 28}`，**全部落在 `sliding_attention` 层，0 个 `full_attention` 层**。
- E4B (`42` 层，`full_attention = [5, 11, 17, 23, 29, 35, 41]`)：现成 SAE 仅覆盖 `{7, 21, 35}`，**仅 Layer 35（83.3% 末段深层）为 `full_attention`**，且训练集为纯英文 `pile-uncopyrighted`。
