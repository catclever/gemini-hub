---
title: Apple Silicon MLX L=5→L=6 qmm 内核悬崖与 PLD 最优默认参数定论
description: Apple Silicon MLX 4-bit qmm 的 L=5 (54.8ms) -> L=6 (101.1ms, +85%) 内核断崖铁律，以及固化
  min_ngram=4 / max_draft_tokens=4 后 12/12 100% Bit-Exact、代码重构 +31.1% (70.5 tok/s)
  与二级火箭 RAG 83.0 tok/s (~1.52x) 的终测定论。
date: '2026-12-24'
---

# Apple Silicon MLX `L=5 → L=6` `qmm` 内核悬崖与 PLD 最优默认参数定论

> **实证日期**：2026-12-24 | **硬件**：满血 Apple M2 Max (64 GB UMA, `MLX 0.31.2`) | **模型**：`Qwen/Qwen3-8B` (4-bit g64) & `6.83B FFN25% v2` (4-bit g64)。

## 1. 关键硬件底层发现：MLX 4-bit `qmm` 的 `L=6` 断崖跳变

在满血 `Qwen/Qwen3-8B` (4-bit g64) 上实测并行验证前向延迟 `T(L)`（256-token prefilled cache, 9 repeats median）：

| L (tokens) | K (drafts) | Median (ms) | `beta(K) = T(L)/T(1)` | 均摊 `ms/tok` | 内核执行区间 |
|---:|---:|---:|---:|---:|---|
| 1 | 0 | 17.82 | 1.00× | 17.82 | `qmv` 向量内核 |
| 2 | 1 | 25.72 | 1.44× | 12.86 | 小 M 向量批处理 |
| 3 | 2 | 35.36 | 1.98× | 11.79 | 小 M 向量批处理 |
| 4 | 3 | 43.91 | 2.46× | 10.98 | 小 M 向量批处理 |
| **5** | **4** | **54.76** | **3.07×** | **10.95** | **甜区边界（`L ≤ 5` 最高性价比）** |
| **6** | **5** | **101.12** | **5.67×** | **16.85** | **悬崖跳变（+85% 耗时！切入 32-row Tiled `qmm`）** |
| 8 | 7 | 108.75 | 6.10× | 13.59 | 32-row Tiled `qmm` 平台期 |
| 16 | 15 | 113.72 | 6.38× | 7.11 | 32-row Tiled `qmm` 平台期 |
| 32 | 31 | 107.79 | 6.05× | 3.37 | 32-row Tiled `qmm` 满载甜点 |

**工程铁律**：在 Apple Silicon MLX 4-bit 投机解码中，**严禁设置 `max_draft_tokens = 5`（导致 `L = 6` 踩中 101 ms 悬崖）**！要么锁定 **`K ≤ 4`（`L ≤ 5`，`≤ 54.8 ms` 且完全不触发 `qmm` Tiled 浮点差异，实现 100% Bit-Exact 零 `BF16_TIE`）**，要么在极长确定性复制场景直接跨过悬崖使用 `K = 15..31`（`L = 16..32`）。

## 2. 固化最优默认参数（`min_ngram=4, max_draft_tokens=4`）满血 ABBA 终测

完整报告：[abba_pld_qwen3_8b_q4_n4_k4.md](file:///Users/kael/workbench/Illmined/self_speculative/outputs/benchmark/abba_pld_qwen3_8b_q4_n4_k4.md)、[abba_pld_qwen3_8b_ffn25_v2_q4_n4_k4.md](file:///Users/kael/workbench/Illmined/self_speculative/outputs/benchmark/abba_pld_qwen3_8b_ffn25_v2_q4_n4_k4.md)。

| 场景 | `Qwen3-8B Q4` (`min_n=4, max_k=4`) | `6.83B FFN25% v2` (`min_n=4, max_k=4`) | 二级火箭总速（vs 原版 8B `~54 tok/s`） | 校验状态 |
|---|---:|---:|---:|---|
| `code_refactor` | **1.311×** (`53.76 → 70.49 tok/s`, IQR `0.006`) | **1.253×** (`62.28 → 77.94 tok/s`) | **~1.45×** (`77.9 tok/s`) | `EXACT` / `EXACT` |
| `rag_icl_en` | **1.226×** (`54.70 → 66.83 tok/s`, IQR `0.020`) | **1.293×** (`64.49 → 83.01 tok/s`) | **~1.52×** (`83.0 tok/s`) | `EXACT` / `EXACT` |
| `rag_icl_zh` | `0.848×` (`acc/hit=0.83`) | **1.078×** (`65.02 → 69.90 tok/s`) | **~1.29×** (`69.9 tok/s`) | `EXACT` / `EXACT` |
| `doc_summary` | `0.930×` (`acc/hit=1.47`) | **1.054×** (`63.92 → 66.96 tok/s`) | **~1.23×** (`67.0 tok/s`) | `EXACT` / `EXACT` |
| `code_scratch` | **1.001×** (`54.79 → 55.52 tok/s`) | `0.927×` (`63.49 → 58.90 tok/s`) | `~1.08×` (`58.9 tok/s`) | `EXACT` / `EXACT` |
| `pure_reasoning` | `0.920×` (`acc/hit=1.29`) | `0.952×` (`64.57 → 61.42 tok/s`) | `~1.13×` (`61.4 tok/s`) | `EXACT` / `EXACT` |
| **高复用 4 题均值** | **1.079×** | **1.169×** | **~1.37×** | **12/12 100% EXACT** |

- 对照注记：`K=15 (L=16)` 在 `code_refactor` 单题最高冲到 **`1.412×`（`75.50 tok/s`，`acc/hit=8.57`）**，但低复用场景掉至 `0.59×–0.76×`，故生产默认严格锁定 `min_ngram=4, max_draft_tokens=4`。
