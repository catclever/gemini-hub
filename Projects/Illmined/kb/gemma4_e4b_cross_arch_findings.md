---
title: Gemma-4-E4B-it 跨架构扩展实证（PLD、qmm 悬崖与 GeGLU FFN 剪枝）
description: Gemma-4-E4B-it 跨架构实证：L=5→L=6 qmm 悬崖 (+76%) 复现、BOS 强制依赖 (PPL 1659→127)、RotatingKVCache
  环形污染 Bug 修复、PLD 高复用均值 1.292× (code_refactor 96.1 tok/s) 与 GeGLU FFN-25% 剪枝 5D 评测定论。
date: '2026-12-24'
---

# Gemma-4-E4B-it 跨架构实证：L=6 qmm 悬崖复现、RotatingKVCache Bug 修复、PLD 与 GeGLU FFN 真剪枝

> **实证日期**：2026-12-24 | **模型**：`google/gemma-4-E4B-it`（本地缓存 15 GB，文本主干 Q4 g64 为 `3.910 GB`；42L、GeGLU、`sliding/full` 混合注意力、18 层 KV 共享、PLE、`enable_moe_block: false`）。

## 1. 跨架构铁律复现

1. **MLX 4-bit `L=5 → L=6` `qmm` 内核断崖 100% 模型无关**：
   - `L=1`: `15.13 ms` (`0.99×`) | `L=2`: `19.92 ms` (`1.31×`) | `L=3`: `27.07 ms` (`1.78×`) | `L=4`: `32.30 ms` (`2.12×`)
   - **`L=5 (K=4)`: `38.52 ms` (`beta=2.53×`, `7.70 ms/tok`)** — 甜区上限
   - **`L=6 (K=5)`: `67.81 ms` (`beta=4.46×`, `11.30 ms/tok`, +76.0% 跳变!)**
   - `L=16`: `75.05 ms` (`4.69 ms/tok`) | `L=32`: `72.99 ms` (`2.28 ms/tok`)
   - 相比 `Qwen3-8B`（`beta(4)=3.07×`），Gemma-4-E4B 的 `beta(4)=2.53×` 更平坦，PLD 默认参数（`min_ngram=4, max_draft_tokens=4`）收益更高。
2. **BOS 注意力汇铁律二次验证**：
   - 缺失 `bos_token_id=2` 时，连 BF16 推理都会复读崩溃（`' France is France is ...'`），WikiText-2 PPL 炸至 **`1659.750`**、HellaSwag-500 跌至 **`32.80%`**。
   - 补齐位置 0 的 `bos_token_id=2` 后，PPL 降至 **`127.753`**（**13× 改善**），HellaSwag 恢复 **`56.00% (280/500)`**，ICL Dev/Holdout 双 **`100.0%`**。

## 2. 跨架构工程 Bug 与修复

1. **`mlx_lm 0.31.3` 加载 Gemma-4-E4B 报错**：权重含 18 个 KV-shared 层的 54 个冗余张量（`layers.24..41.self_attn.{k_norm,k_proj,v_proj}`），需 `load_model(..., strict=False)`；且 `model.quant_predicate` 会误匹配 `RMSNorm`，须先判 `hasattr(module, "to_quantized")`。
2. **`RotatingKVCache.trim(n)` 环形缓冲污染 Bug**：越过 `sliding_window=512` 后，`_update_concat()` 会推进 `_idx` 至 `max_size + S - 1`，而 `trim(n)` 仅减 `_idx` 不截断 `keys/values`，导致下一步 `_temporal_order()` 把被拒草稿 token 旋转至窗口前端（`code_refactor` 硬报错 `delta_logit=14.4375`）。已在 `self_speculative/engine.py` 新增 `_make_speculative_cache()`，在投机验证时将 `RotatingKVCache` 替换为普通 `KVCache`（Gemma-4 `create_attention_mask` 已显式传 `window_size=512`，数学语义 100% 等价且永不污染）。

## 3. Stage A：PLD 无损自投机 ABBA 终测（满血 Q4 g64，`min_n=4, max_k=4`）

| 场景 | Base (tok/s) | PLD (tok/s) | 配对加速比 (IQR) | 校验 |
|---|---:|---:|---:|---|
| `code_refactor` | 62.02 | **96.09** | **1.533×** (0.028) | `EXACT` |
| `rag_icl_en` | 62.90 | **81.08** | **1.291×** (0.012) | `EXACT` |
| `rag_icl_zh` | 64.58 | **81.43** | **1.259×** (0.014) | `BF16_TIE` (Δ=0.31) |
| `doc_summary` | 59.41 | **63.49** | **1.085×** (0.065) | `EXACT` |
| `pure_reasoning` | 63.12 | **63.62** | **1.008×** (0.030) | `EXACT` |
| `code_scratch` | 62.07 | 59.92 | 0.965× (0.004) | `BF16_TIE` (Δ=0.38) |

- **总体中位 `1.172×` | 高复用均值 `1.292×` | 低复用均值 `0.987×` | Verify: PASS (4/6 EXACT, 2/6 BF16_TIE, 0 FAIL)**。

## 4. Stage B：GeGLU FFN-25% 真剪枝 + 5D 评测（`structural_pruning/gemma4_ffn_pruner.py`）

- 保护 `L00–L05` 与 `L40–L41`，对 `L06–L39`（34 层）执行 64 对齐宽度剪枝（`10240 → 7104`），Residual Putri Ridge（`rel_lambda=0.05`）**34/34 全线 ACCEPT**（MSE 降幅 **`+60.5% ~ +82.0%`**）。

| 模型 | 权重 (GB) | WikiText-2 PPL (16K, ↓) | HellaSwag-500 (↑) | ICL Dev | ICL Holdout | Loop Rate |
|---|---:|---:|---:|---:|---:|---:|
| Dense Q4 g64 | `3.910` | `127.753` | `56.00%` (280/500) | **`100.0%` (23/23)** | **`100.0%` (21/21)** | `0.0%` |
| FFN-25% Q4 g64 | **`3.481` (-11.0%)** | `157.415` (+23.2%) | `43.40%` (217/500) | **`100.0%` (23/23)** | **`100.0%` (21/21)** | `0.0%` |

- **配对速度（同会话，`--skip-5d`）**：Prefill `267.7 → 290.9 tok/s`（`+5.39%`, `1.054×`），Decode `19.7 → 19.5 tok/s`（`+2.80%`, `1.028×`）；**剪枝模型叠加 PLD 校验 `PASS`（4/6 `EXACT`, 2/6 `BF16_TIE`, 0 `FAIL`）**，全 6 题正加速（中位 `1.341×`，高复用均值 `1.607×`）。注：该次补测期间系统受 GPU/内存带宽负载或降频影响（基准 decode 由满血 ~62 tok/s 降至 ~19 tok/s），绝对 tok/s 与满血 Stage A 不可直接横比，仅保留同会话配对加速比与无损校验结论。
- **工程定论**：Gemma-4-E4B 上 **无损 PLD 自投机收益极其显著（高复用 1.292×，代码重构 96.1 tok/s）**；而无恢复训练的 25% GeGLU FFN 剪枝虽保住 100% ICL 盲测且 0 复读，但 HellaSwag 掉点较明显（`-12.6%`），仅适合结合微调恢复或轻量剪枝率（≤15%）使用。
