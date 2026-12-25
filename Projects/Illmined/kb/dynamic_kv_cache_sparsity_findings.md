---
title: 记忆空间动态虚室：Apple Silicon MLX 动态 KV Cache 稀疏驱逐实证定论
description: Apple Silicon MLX 零量化免训练动态 KV Cache 稀疏驱逐 (kv_sparsity) 实证定论：Qwen3-8B
  32K 省 3.59GB UMA (-80% KV) 并提速 3.15x、8K 虚构大海捞针 100% 满贯、20 轮长对话 Peak UMA 降 1.42GB
  召回 88.9%，及 Gemma-4 SafeRotatingKVCache 泄漏修复。
date: '2026-12-25'
---

# 记忆空间动态虚室：Apple Silicon MLX 动态 KV Cache 稀疏驱逐实证定论 (`kv_sparsity/`)

> **实证日期**：2026-12-25 | **硬件**：Apple Silicon M2 Max (64 GB UMA, `MLX 0.31.2`) | **模型**：`Qwen/Qwen3-8B` (Q4 g64)、`Qwen/Qwen3-1.7B` (Q4 g64)、`google/gemma-4-E4B-it` (Q4 g64) | **关联任务**：`dynamic_kv_cache_sparsity_017`。

## 1. 核心架构与工程铁律

1. **逻辑 RoPE 位置与物理显存长度严格解耦 (`SparseKVCache`)**：
   - 严禁直接修改原生 `KVCache.offset` 做切片（会破坏后续 Token 的 RoPE 旋转位置编码）。
   - `SparseKVCache` 对外暴露 `offset -> self.rope_offset`（逻辑总长度），内部以 `_physical_len` 维护物理紧凑缓冲；每次留白通过 `mx.take_along_axis` + `mx.contiguous()` 切断旧大张量视图并 `mx.clear_cache()`，确保 Apple Silicon UMA `mx.get_active_memory()` 真实回落。
   - **Prefill 全序列 `logits` 显存陷阱**：`model(x, cache=cache)` 返回的 `[1, L, vocab_size]` BF16 张量在 151K–262K 词表下高达 `260–600 MB`，必须在 `prefill_and_evict` 内部立刻执行 `mx.contiguous(chunk_logits[:, -1:, :])` 截断并释放整块 `chunk_logits`，否则会掩盖 KV 留白腾出的显存。
   - 原生兼容 `mx.fast.scaled_dot_product_attention(mask="causal" / None)`、PyramidKV 逐层异构物理长度与 `self_speculative` PLD（`L ≤ 5`）。

2. **零 $O(L^2)$ 观察窗 GQA 逐头留白 + 多轮防干扰打分律**：
   - 严守墓地反模式 2：Prefill 阶段保持 100% 满血 Dense FlashAttention；仅取末尾观察窗 `W_obs`（单轮 `post_prefill`）或块内均匀采样因果查询（多轮 / 流式分块）计算每 KV 头独立 Top-K 重要度，配合 `1D Avg Pooling (kernel=5)` 保护完整多词专有名词，严格钉死 `[pos 0..3 BOS 注意力汇]`（铁律 #1）+ `[近邻窗口 W_recent]`，并按升序时间序重排。
   - **多轮/流式防遗忘铁律（Always-Score + `active_mean` + `max_decay`）**：若等到超预算才首次打分，早期轮次埋下的事实在无历史分时会被无关干扰轮的观察窗直接误驱逐（`Qwen3-1.7B` 10 轮多轮压测召回从 `88.9%` 跌至 `61.1%`、`Exact 0.0%`）。改为**超预算前每轮/每块必累积因果注意力分 + 去 BOS `active_mean` 尺度归一化 + `maximum(cur_norm, 0.90 * hist_norm)`** 后，`Qwen3-1.7B` 10 轮召回立刻恢复 **`88.9% / Exact 66.7%`**（与 `Full KV` 100% 追平），`Qwen3-8B` 20 轮（`12K` token）在丢弃 `82.9%` KV 后仍保持 **`88.9%`** 早期虚构事实召回！

3. **Gemma-4 `SafeRotatingKVCache` 投机泄漏根治**：
   - 替代 `self_speculative/engine.py` 中将 `RotatingKVCache(512)` 退化为无限增长 `KVCache` 的临时绕过；以 `max_size + max_rollback`（`512 + 16`）时间序紧凑缓冲实现 O(1) 无污染 `trim(n)`。
   - 实测：`Gemma-4-E4B-it` 在 `4K` 上下文下 20 层滑动窗口恒定锁在 **`23.12 MB`**（对比无限泄漏 `160.00 MB` 省 **`-85.5%`**，`32K` 下省 **`-98.2%`**），`code_refactor`（prompt `686 > 512`）保持 **`100% Bit-Exact`** 且 PLD 提速至 **`100.83 tok/s` (`1.559×`)**。

## 2. `Qwen3-8B` Q4 主战场实证数据（零量化、免训练）

### 2.1 长上下文 ABBA 配对内存 / 速度 / 续写 PPL（`-80%` KV 预算）

| 长度 | 策略 | 原始 KV | 留白后 KV (峰值 KV) | 整机 Active UMA (净省) | Prefill 提速 | ABBA Decode 提速 (IQR) | 续写 PPL (Δ) |
|---:|---|---:|---:|---:|---:|---:|---:|
| `8K` | `pyramid_post_20pct` | `1152.0 MB` | **`230.3 MB`** (`-80.0%`) | `5.42 → 4.52 GB` (**`-0.90 GB`**) | `0.987×` | **`1.147×`** (`0.017×`) | `2.953 → 2.808` (**`-0.144`**) |
| `8K` | `pyramid_stream_20pct` | `1152.0 MB` | **`230.3 MB`** (Peak `518.3 MB`, `-55%`) | `5.42 → 4.52 GB` (**`-0.90 GB`**) | **`1.107×`** | **`1.211×`** (`0.019×`) | `2.953 → 3.956` (`+1.004`) |
| `16K` | `pyramid_stream_20pct` | `2304.0 MB` | **`460.8 MB`** (Peak `748.8 MB`, `-67.5%`) | `6.54 → 4.75 GB` (**`-1.79 GB`**) | **`1.095×`** | **`1.592×`** (`0.246×`) | `8.082 → 8.423` (`+0.341`) |
| `16K` | `pyramid_post_20pct + PLD` | `2304.0 MB` | **`460.8 MB`** (`-80.0%`) | `6.54 → 4.75 GB` (**`-1.79 GB`**) | `0.962×` | **`1.289×`** (`0.154×`) | `8.082 → 8.251` (`+0.169`) |
| `32K` | `pyramid_post_20pct` | `4608.0 MB` | **`921.7 MB`** (`-80.0%`) | `8.79 → 5.20 GB` (**`-3.59 GB` / `-40.8%`**) | `1.026×` | **`2.065×`** (`15.4 → 30.0`) | `6.879 → 8.499` (`+1.620`) |
| `32K` | **`pyramid_stream_20pct`** | `4608.0 MB` | **`921.7 MB`** (Peak **`1209.7 MB`**, **`-73.7%`**) | **`8.79 → 5.20 GB`** (**`-3.59 GB` / `-40.8%`**) | **`1.326×`** | **`3.147×`** (**`14.4 → 44.0`**) | **`6.879 → 7.292` (`+0.413`)** |
| `32K` | `pyramid_post_20pct + PLD` | `4608.0 MB` | **`921.7 MB`** (`-80.0%`) | `8.79 → 5.20 GB` (**`-3.59 GB` / `-40.8%`**) | `1.013×` | **`2.708×`** (`14.3 → 37.5`) | `6.879 → 8.499` (`+1.620`) |

### 2.2 虚构大海捞针 (`8K` NIAH, `-80%` KV) 与 20 轮长对话压测 (`12K` token, `budget=2048`)

- **`Qwen3-8B` `8K` 中英双语虚构大海捞针（10% / 50% / 90% 全深度）**：
  - `full_kv`: `100.0%` recall / `100.0%` exact | KV `1152.0 MB` | `40.9 tok/s`
  - **`uniform_post_20pct` / `pyramid_post_20pct`**: 双双 **`100.0%` recall / `100.0%` exact** | KV **`230.3 MB` (`-80.0%`)** | Active **`4.52 GB` (`-0.90 GB`)** | Decode **`49.2 / 46.3 tok/s` (`+13%~+20%`)**！
  - `pyramid_stream_20pct`: Peak KV 砍至 `518.3 MB` (`-55%`)，但在无问题先验的盲驱逐下 `8K` 大海捞针召回跌至 `16.7%`。
- **`Qwen3-8B` 20 轮滚动长对话（累计 `12,098` token，`budget=2048`）**：
  - `full_kv`: KV `1720.0 MB` | Peak UMA `6.63 GB` | Final Decode `38.5 tok/s` | Recall `100.0%`
  - **`pyramid_post_b2048` / `pyramid_stream_b2048`**: Final KV **`324.0 MB` (`-81.2%`)** | Peak KV **`431.4 MB` (`-74.9%`)** | Peak UMA **`5.21 GB` (`-1.42 GB`)** | Final Decode **`47.3 / 49.4 tok/s` (`+23%~+28%`)** | 跨 20 轮早期虚构事实召回 **`88.9%`**！

## 3. 生产模式选型边界定论

1. **单轮长文档问答 / RAG / 代码库精准检索（问题在末尾）** → 必须选用 **Mode 1 (`post_prefill`, `keep_ratio=0.20..0.25`)**：先完整看清问题再留白，实现 **`100.0%` 虚构大海捞针零损 + `-80%` 常驻 KV + `1.15×–2.71×` 解码提速**。
2. **多轮长对话（16–30+ 轮）** → 选用 **Mode 1/2 每轮整理（Always-Score + `active_mean` + `max_decay=0.90`）**：**峰值 KV 直降 `-75%`、最终 KV 直降 `-81%`、整机峰值 UMA 省 `1.4+ GB`**，同时保住 `88.9%` 跨轮虚构记忆。
3. **32K+ 超长续写 / 峰值显存极限受限场景** → 选用 **Mode 2 (`chunked_streaming`)**：**峰值 KV 暴降 `-73.7%`（`-3.32 GB`）、Prefill 提速 `1.33×`、Decode 狂飙 `3.15×`（`14.4 → 44.0 tok/s`）、续写 PPL 仅 `+0.413`**；但**严禁**用于“问题在超长干草堆最末尾才出现”的盲检索任务。
