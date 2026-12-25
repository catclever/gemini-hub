---
id: dynamic_kv_cache_sparsity_017
title: Milestone 4（方向 2）：记忆空间动态虚室 — BOS 锚定动态 KV Cache 稀疏驱逐 (SnapKV / PyramidKV)
status: completed
priority: high
tags:
- milestone-4
- kv-sparsity
- snapkv
- pyramidkv
- vram-saving
- training-free
session: conversation://1201f567-cf0d-4ef8-a256-e9904c9f1955
---

# Milestone 4（方向 2）：记忆空间动态虚室 — BOS 锚定动态 KV Cache 稀疏驱逐 (SnapKV / PyramidKV)

## 任务目标与背景
《虚室生白》方向 2（记忆空间动态虚室）：在 100% 满血 Dense Prefill 保持无损上下文吸收的前提下，实现免训练的 Apple Silicon MLX 原生动态 KV Cache 稀疏驱逐引擎（`kv_sparsity/`），在长对话、长文档问答与 Agent 工具链场景（8K–32K+）下物理削减 70%–85% 动态 KV 显存并加速长上下文 Decode。

核心架构与交付目标：
1. `SparseKVCache`：严格解耦逻辑 RoPE 位置（`offset` -> `rope_offset`）与物理压缩张量长度（`_physical_len`），每次留白通过 `mx.contiguous` 释放旧大缓冲并 `mx.clear_cache()`，原生兼容 `mx.fast.scaled_dot_product_attention(mask="causal"/None)`、PyramidKV 逐层异构预算及 PLD 投机验证（`L <= 5`）。
2. 零 O(L^2) 观察窗 GQA 逐头打分：截取末尾 `W_obs` 个 post-RoPE Query 与 Prefix Key 计算 GQA 分组注意力得分 + 1D Pooling（保护完整多词实体短语），硬性钉死 `[pos 0..3 BOS 注意力汇]` + `[近邻窗口 W_recent]` + `[各 KV 头独立筛选且按时间序排列的 Top-K Heavy Hitters]`，并支持浅层宽/深层窄的 PyramidKV 预算曲线。
3. 双运行模式：Mode 1（Post-Prefill + 多轮对话每轮整理）与 Mode 2（Chunked Streaming Prefill 分块流式边读边留白，同步压降峰值 KV 显存）。
4. 跨架构修复：根治 `self_speculative/engine.py` 中 `RotatingKVCache(512)` 退化为无限 `KVCache` 的长文本显存泄漏（新增安全环形回滚），并兼容 Gemma-4 的 4 层全局注意力层。
5. 严格评测验证：`Qwen3-1.7B` 冒烟 + `Qwen3-8B`（8K / 16K / 32K 虚构大海捞针 Fictional Needle-in-a-Haystack、多轮长对话 20 轮显存/召回追踪、长上下文 PPL 与 ABBA 配对内存/Decode 速度对比）。

设计文档：/Users/kael/.gemini/Projects/Illmined/design/2026-12-25_dynamic_kv_cache_sparsity_plan.md
参考知识库：kb/qwen3_structural_pruning_laws.md、kb/asymmetric_sparsity_architecture.md、kb/gemma4_e4b_cross_arch_findings.md、kb/graveyard/prefill_pruning_and_delta_sparsity.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（双轨验收 — 待公主最终验收确认）

### 1. 质量与实证验证（Quality & Empirical Verification）
- **CPU 单元测试（沙盒一次性跑通）**：
  - `.venv/bin/python -m py_compile` 全部 8 个新建/修改文件 `0 errors`；
  - `tests/test_kv_sparsity_core.py`：**19/19 passed in 0.117s**；
  - `tests/test_self_spec_core.py`：**31/31 passed in 0.638s**。
- **Metal 真机集成回归**：
  - `tests/test_kv_sparsity_mlx.py`：**3/3 passed in 7.579s**（验证 NumPy↔MLX 数值一致性、`SafeRotatingKVCache` 严格等价与无损 `trim(n)`、以及 `Qwen3-1.7B` 真实 `nbytes` 与 UMA `get_active_memory()` 同步下降）；
  - `tests/test_self_spec_mlx.py`：**3/3 passed in 9.344s**；
  - **`Gemma-4-E4B-it` `SafeRotatingKVCache` 泄漏修复验证**：`4K` 下 20 层滑动窗口恒定锁在 **`23.12 MB`（相比原无限 `KVCache` 泄漏 `160 MB` 省 `-85.5%`，`32K` 省 `-98.2%`）**，`code_refactor`（prompt `686 > 512`）保持 **`100% Bit-Exact`** 且 PLD 提速至 **`100.83 tok/s` (`1.559×`)**。
- **`Qwen3-1.7B` 冒烟与打分升级验证**：
  - `NIAH 8K` (`pyramid_post_25pct`)：召回 **`88.9%`**（反超 `full_kv` `83.3%`），KV `896 → 224 MB (-75%)`，Active UMA `1.78 → 1.12 GB`，ABBA Decode **`1.330×`**；
  - `MultiTurn` 10 轮升级前后对照：`61.1% / Exact 0.0%` → **`88.9% / Exact 66.7%`**（100% 追平 `full_kv`）。
- **`Qwen3-8B` Q4 主战场长上下文实测（零量化、免训练）**：
  - **20 轮长对话（`12,098` token, `budget=2048`）**：Final KV **`1720.0 → 324.0 MB (-81.2%)`**，Peak KV **`1720.0 → 431.4 MB (-74.9%)`**，整机 Peak UMA **`6.63 → 5.21 GB (-1.42 GB)`**，终轮 Decode **`+22.9%~+28.3%` (`38.5 → 47.3/49.4 tok/s`)**，跨 20 轮早期虚构事实召回 **`88.9%`**；
  - **`8K` 中英双语虚构大海捞针（`-80%` KV，10%/50%/90% 深度）**：`uniform_post_20pct` / `pyramid_post_20pct` 双双 **`100.0%` 召回 / `100.0%` Exact**，KV **`1152.0 → 230.3 MB (-80.0%)`**，Active UMA **`5.42 → 4.52 GB (-0.90 GB)`**，Decode **`+13.2%~+20.3%`**；
  - **`8K / 16K / 32K` ABBA 配对内存/速度/PPL**：`32K` 下 KV **`4608.0 → 921.7 MB (-80.0%)`**，整机 Active UMA **`8.79 → 5.20 GB (-3.59 GB / -40.8%)`**；`pyramid_stream_20pct` 同步将 Peak KV 砍 **`-73.7%` (`4608 → 1210 MB`)**、Prefill 提速 **`1.326×`**、Decode 提速 **`3.147×` (`14.4 → 44.0 tok/s`)** 且续写 PPL 仅 **`+0.413`**；`pyramid_post_20pct + PLD` Decode 提速 **`2.708×` (`14.3 → 37.5 tok/s`)**。

### 2. 交付与环境留痕（Delivery Trace）
- **新增代码模块**：`kv_sparsity/{__init__,scoring,cache,engine,eval_long_context}.py`、`tests/test_kv_sparsity_{core,mlx}.py`；
- **合并改动**：`self_speculative/engine.py`（通过 `merger` 替换 `_make_speculative_cache` 为 `SafeRotatingKVCache`，原文件已备份至会话 scratch）；
- **评测报告产物**：`kv_sparsity/outputs/qwen3_8b_q4_multiturn20_b2048.md`、`kv_sparsity/outputs/qwen3_8b_q4_abba_8k_16k_32k.md`、`kv_sparsity/outputs/qwen3_8b_q4_niah_8k_20pct.md`、`kv_sparsity/outputs/smoke_qwen3_1_7b_q4.md`；
- **知识库沉淀**：`kb/dynamic_kv_cache_sparsity_findings.md`；
- **Git 状态**：代码已就绪于本地工作区，待公主验收确认后委托 `ops` 提交推送并关闭任务卡。

### 3. 正式关单与知识沉淀补录（2026-12-25）
- **知识库同步**：已记录正向定论 `kb/dynamic_kv_cache_sparsity_findings.md`、负向墓地 `kb/graveyard/blind_streaming_kv_eviction_and_prefill_logits_trap.md` 与运维手册 `kb/playbook.md`。
- **任务状态**：公主已确认关单（`completed`）；本地代码保持就绪，未执行远端 `git commit/push`（如需同步 GitHub 可随时安排 `ops` 提交推送）。

- **Git 同步补录**：已随 Commit **`1dda1bd`** 一并推送至 `origin/main`（`https://github.com/catclever/Illmined.git`）。
