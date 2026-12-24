---
id: stage2_4bit_dynamic_decode_009
title: Milestone 2 二级火箭：4-bit 瘦身模型叠加在线动态稀疏/自投机解码
status: completed
priority: low
tags:
- milestone-2
- 4bit
- dynamic-sparsity
session: conversation://6626c5dd-3e30-49a7-82f7-b805bbd3de9d
---

# Milestone 2 二级火箭：4-bit 瘦身模型叠加在线动态稀疏/自投机解码

## 任务目标与背景
Milestone 2（二级火箭）：在 Milestone 1 产出的 Qwen3 4-bit 物理瘦身模型基础上，实现在线 Decode 阶段原地 4-bit 动态稀疏（基于 mx.gather_qmm + SVDP 低秩门控，零额外内存）或无损稀疏自投机加速模式，并完成五维评测验证。设计文档：/Users/kael/.gemini/Projects/Illmined/design/2026-12-23_two_stage_structural_pruning_plan.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## Milestone 2 细化架构（2026-12-23，已通过 `kb_audit`）
- **设计文档**：[2026-12-23_stage2_self_speculative_decode_plan.md](file:///Users/kael/.gemini/Projects/Illmined/design/2026-12-23_stage2_self_speculative_decode_plan.md)
- **核心路线**：零额外权重、零额外 KV Cache、100% 数学无损的 **细粒度块跳过自投机解码（Granular Attn/MLP Block-Skip Self-Speculative Decoding）**。
- **四步拆解**：
  1. Step 1：真机物理可行性探针（`skip_spec.py` + `verifier.py` + 最小 `engine.py`，实测 M2 Max $\beta(K)$ / $c_{\text{draft}}$ / $\alpha$ Go/No-Go 门禁）
  2. Step 2：共享 `KVCache` 事务回滚引擎 + 置信度早停门控 + Greedy Bit-Identical & Sampling 拒绝采样无损保证
  3. Step 3：离线延迟画像与吞吐最大化坐标搜索校准器（`calibrator.py`）
  4. Step 4：5-trial ABBA 严格横向对照（原版 Q4 vs 自投机 vs 外部小草稿 `1.7B->8B` vs 二级火箭叠加）

## 验证结论（Milestone 2 正式收官，2026-12-24）

### 1. 质量与实证验证（Quality Verification）
- **单元测试与 Metal 真机回归**：`tests/test_self_spec_core.py`（`31/31` CPU 单测 `0.713s` 通过）+ `tests/test_self_spec_mlx.py`（`3/3` Metal 集成测试 `11.186s` 通过）。
- **子路线 A（免训练块跳过自投机）**：通过 Go/No-Go 探针完成数学证伪（接受率随跳块率断崖跌至 `0.12–0.56`，叠加 `beta(4) > 1.6×`），已记录至负向知识库 `kb/graveyard/training_free_block_skip_self_spec_nogo.md`（任务 `#012`）。
- **子路线 B（零开销 Suffix N-gram PLD + 规避 MLX `L=6` 悬崖 `L ≤ 5`）**：
  - 发现 MLX 4-bit `qmm` 在 `L=5 (54.8 ms) → L=6 (101.1 ms, +85%)` 存在 32-row Tile 切换悬崖；固化默认参数 `min_ngram=4, max_draft_tokens=4` 后，双模型 12/12 场景实现 **100% Bit-Exact（0 `BF16_TIE`, 0 `FAIL`）**；
  - 原版 `Qwen3-8B Q4`：`code_refactor` **`1.311×` (`70.49 tok/s`)**、`rag_icl_en` **`1.226×` (`66.83 tok/s`)**、`code_scratch` **`1.001×`**；
  - 二级火箭叠加（`6.83B FFN25% v2 + PLD`）：`rag_icl_en` **`83.01 tok/s` (`1.293×` / vs 原版 8B `~1.52×`)**、`code_refactor` **`77.94 tok/s` (`1.253×` / vs 原版 8B `~1.45×`)**、High-Reuse 均值 **`1.169×`**、Overall 中位 **`1.066×`**。

### 2. 交付追踪（Delivery Trace）
- **Git 提交与推送**：Commit **`f2a6846`**（`self_speculative/` + `tests/test_self_spec_*.py`，`9 files, +5269 lines`）已推送至 `origin/main`（`https://github.com/catclever/Illmined.git`）。
- **知识沉淀**：`kb/self_speculative_pld_apple_silicon_findings.md`、`kb/mlx_qmm_l6_cliff_and_pld_optimal_defaults.md`、`kb/graveyard/training_free_block_skip_self_spec_nogo.md`。
- **关联子任务**：`#012`（`completed`）、`#013`（`completed`）。
