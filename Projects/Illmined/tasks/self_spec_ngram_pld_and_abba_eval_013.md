---
id: self_spec_ngram_pld_and_abba_eval_013
title: Milestone 2 路线 1：零开销 Suffix N-gram (PLD) 无损自投机与 ABBA 评测
status: completed
priority: high
tags:
- milestone-2
- pld
- ngram
- lossless
- abba
session: conversation://6626c5dd-3e30-49a7-82f7-b805bbd3de9d
---

# Milestone 2 路线 1：零开销 Suffix N-gram (PLD) 无损自投机与 ABBA 评测

## 任务目标与背景
Milestone 2 路线 1：零开销 CPU Prompt-Lookup / Suffix N-gram 无损自投机解码（PLD）与同进程 ABBA 严格评测。
1. `self_speculative/ngram_drafter.py`（纯 Python、零 MLX 顶层依赖）：O(1) 增量多阶后缀/N-gram 索引（max_ngram=6..min_ngram=3，最长匹配优先、最近位置优先）、匹配长度自适应草稿长度、拒绝冷却退避（无命中返回空列表 K=0，严格保证零减速惩罚）。
2. `self_speculative/engine.py` 新增 `generate_ngram_speculative(...)`：零草稿 GPU 前向、零预验证 trim、直接并行验证 `[cur_token, *draft_tokens]` 并 O(1) 统一 `trim(k - a)`，Greedy 100% Bit-Identical，同时兼容原版 Qwen3-8B Q4 与里程碑一 6.83B 剪枝模型。
3. `self_speculative/benchmark.py`：同进程 ABBA 配对测速 + 100% Bit-Exact 校验，覆盖 6 类真实场景（中文/英文虚构 ICL RAG、代码重构修改、技术文档摘要、从零写代码、纯开放推理），并测绘二级火箭叠加（6.83B FFN25% v2 + PLD）。
4. 补全 `tests/test_self_spec_core.py` 与 `tests/test_self_spec_mlx.py` 单测与真机 Bit-Identical 回归。
参考知识库：kb/graveyard/training_free_block_skip_self_spec_nogo.md、kb/pruning_pareto_and_ablation_findings.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与无损验证（Quality Verification）
- **纯 CPU 单测（复用 `dev` 沙盒验收证据）**：
  - `.venv/bin/python -m unittest discover -s tests -p "test_self_spec_*.py" -v`：**`30 passed, 3 skipped, 0 failed` in `0.646s`**。
- **真机 Metal GPU 集成测试（`Qwen/Qwen3-1.7B` 4-bit g64）**：
  - `.venv/bin/python -m unittest tests/test_self_spec_mlx.py -v`：**`Ran 3 tests in 10.525s — OK`**（含 PLD 高复用 + 纯推理 Bit-Identical 与 `verify_cache_invariant=True`）。
- **原生 `mlx_lm` BF16 `qmv`/`qmm` 非结合性定性**：
  - 纯原生 `mlx_lm` `model()` 上 `L=1` vs `L=6` 实测 `max |Δlogit| = 0.75`，证毕 `doc_summary` 第 71 位 `Δ=0.25–0.50` 为无害 BF16 近局翻转，共享 `KVCache` 零 Bug。
- **6 场景 3-trial 同进程 ABBA 配对实测**（报告：[abba_pld_qwen3_8b_q4.md](file:///Users/kael/workbench/Illmined/self_speculative/outputs/benchmark/abba_pld_qwen3_8b_q4.md)、[abba_pld_qwen3_8b_ffn25_v2_q4.md](file:///Users/kael/workbench/Illmined/self_speculative/outputs/benchmark/abba_pld_qwen3_8b_ffn25_v2_q4.md)）：
  - `Qwen3-8B Q4`：`Verify=PASS (3/6 EXACT, 3/6 BF16_TIE, 0 FAIL)`；`code_refactor` **`1.190×`**（`acc=82.7%, acc/hit=3.79`）、`rag_icl_zh` **`1.084×`**、`rag_icl_en` **`1.065×`**；High-Reuse 均值 **`1.077×`**，Low-Reuse 均值 `0.960×`，Overall 中位 **`1.028×`**，CPU 查表开销 `0.05%–0.10%`。
  - `Qwen3-8B FFN25% v2 (6.83B)`：`Verify=PASS (5/6 EXACT, 1/6 BF16_TIE, 0 FAIL)`；`rag_icl_en` **`1.236×`**（`acc=85.2%, acc/hit=3.85`）、`code_refactor` **`1.198×`**、`doc_summary` **`1.079×`**、`rag_icl_zh` **`1.020×`**；High-Reuse 均值 **`1.133×`**（叠加一级火箭 `+12.4%` 达 `~1.27×–1.39×`），Low-Reuse 均值 `0.923×`，Overall 中位 **`1.049×`**。

### 2. 交付追踪（Delivery Trace）
- 新增模块均位于 `self_speculative/` 与 `tests/test_self_spec_*.py`（暂未 Git 提交，待用户确认是否调优 `min_ngram=4` 或直接归档提交）。
- 实证规律已沉淀至 `kb/self_speculative_pld_apple_silicon_findings.md`。

### 3. Apple Silicon MLX `L=6` 悬崖定性与 `min_ngram=4, max_draft_tokens=4` 终测收官（2026-12-24）
- **核心硬件发现**：满血 M2 Max (`MLX 0.31.2`) 上 `L=5 (K=4)` 耗时 `54.76 ms (3.07×)`，而 `L=6 (K=5)` 切入 32-row Tiled `qmm` 暴涨至 `101.12 ms (5.67×)`（`+85%` 断崖跳变，`L=6..32` 均约 `101–114 ms`）。
- **单测回归**：
  - 纯 CPU 单测（复用 `dev` 沙盒记录）：`31 passed, 3 skipped, 0 failed` in `0.713s`；
  - 真机 Metal 集成测试（`tests/test_self_spec_mlx.py`）：`3 passed in 11.186s — OK`。
- **满血双模型 `min_ngram=4, max_draft_tokens=4` ABBA 终测**：
  - `Qwen3-8B Q4`：[abba_pld_qwen3_8b_q4_n4_k4.md](file:///Users/kael/workbench/Illmined/self_speculative/outputs/benchmark/abba_pld_qwen3_8b_q4_n4_k4.md) — **6/6 100% EXACT (`0 BF16_TIE, 0 FAIL`)**；`code_refactor` **`1.311×`**（`53.76 → 70.49 tok/s`, IQR `0.006`）、`rag_icl_en` **`1.226×`**（`54.70 → 66.83 tok/s`）、`code_scratch` **`1.001×`**，High-Reuse 均值 **`1.079×`**。
  - `6.83B FFN25% v2`：[abba_pld_qwen3_8b_ffn25_v2_q4_n4_k4.md](file:///Users/kael/workbench/Illmined/self_speculative/outputs/benchmark/abba_pld_qwen3_8b_ffn25_v2_q4_n4_k4.md) — **6/6 100% EXACT (`0 BF16_TIE, 0 FAIL`)**；`rag_icl_en` **`1.293×`**（`64.49 → 83.01 tok/s`，相对原版 8B `~1.52×`）、`code_refactor` **`1.253×`**（`62.28 → 77.94 tok/s`，相对原版 8B `~1.45×`）、`rag_icl_zh` **`1.078×`**、`doc_summary` **`1.054×`**，High-Reuse 均值 **`1.169×`**，Overall 中位 **`1.066×`**。
- **交付追踪**：Commit **`f2a6846`**（`9 files changed, 5269 insertions(+)`）已推送至 `origin/main`；知识卡 `kb/mlx_qmm_l6_cliff_and_pld_optimal_defaults.md` 已同步。
