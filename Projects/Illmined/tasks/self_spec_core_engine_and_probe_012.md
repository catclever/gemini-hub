---
id: self_spec_core_engine_and_probe_012
title: Milestone 2 Step 1-2：无损自投机核心、共享 KV 引擎与 M2 Max 物理探针
status: completed
priority: high
tags:
- milestone-2
- self-speculative
- mlx
- lossless
session: conversation://6626c5dd-3e30-49a7-82f7-b805bbd3de9d
---

# Milestone 2 Step 1-2：无损自投机核心、共享 KV 引擎与 M2 Max 物理探针

## 任务目标与背景
实现 Milestone 2 Step 1 & Step 2：
1. 纯数学无损自投机核心模块：`self_speculative/skip_spec.py`（SkipSpec 逐层 Attn/MLP 独立掩码、校验、JSON 序列化、理论吞吐公式）与 `self_speculative/verifier.py`（Greedy 精确匹配、Leviathan 拒绝采样 + 残差重采样、KV 事务回滚计算，零 MLX 顶层依赖）。
2. 零额外内存共享 KVCache 事务引擎：`self_speculative/engine.py`（Qwen3 细粒度 Attn/MLP 块跳过前向、共享 KVCache O(1) 事务回滚、置信度早停门控、兼容原版 Qwen3 与 Milestone 1 异构瘦身 4-bit 模型）。
3. M2 Max 真机物理可行性探针：`self_speculative/probe.py`（实测并行验证延迟曲线 β(K)、MLP-only vs Full-Layer 跳过率下的 c_draft 与真实接受率 α、输出 Go/No-Go 物理报告）。
4. 完备测试：`tests/test_self_spec_core.py`（纯 CPU 单测，含拒绝采样统计分布检验与 KV offset 事务）+ `tests/test_self_spec_mlx.py`（真机 Metal Qwen3-1.7B 100% Bit-Identical 与 KVCache 零泄漏测试）。

设计文档：/Users/kael/.gemini/Projects/Illmined/design/2026-12-23_stage2_self_speculative_decode_plan.md
参考知识库：kb/qwen3_structural_pruning_laws.md、kb/qwen3_8b_pruning_empirical_verdict.md、kb/graveyard/prefill_pruning_and_delta_sparsity.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与无损正确性验证（PASS）
- **纯 CPU 单测（复用 `dev` 沙盒验收证据）**：
  - `.venv/bin/python -m unittest discover -s tests -p "test_self_spec_*.py" -v`：**`20 passed, 2 skipped, 0 failed` in `0.921s`**（含 30,000 次蒙特卡洛拒绝采样无损分布等价性检验、12 轮共享 `KVCache` offset 事务完整性校验）。
- **真机 Metal GPU 集成测试（`Qwen/Qwen3-1.7B` 4-bit g64）**：
  - `.venv/bin/python -m unittest tests/test_self_spec_mlx.py -v`：**`Ran 2 tests in 20.664s — OK`**（`mlp_skip 50%`、`layer_skip 40% + tau=0.6` 与标准 Greedy **100% Bit-Identical**，共享 `KVCache` 零泄漏）。
- **`Qwen/Qwen3-8B` (4-bit g64) 物理探针（9 组跳过策略 × 4 领域 Prompt）**：
  - 全部 9 组策略与标准 Greedy 输出 **100% Bit-Identical (`PASS`)**，报告落盘：[probe_qwen_qwen3-8b_q4_k4.md](file:///Users/kael/workbench/Illmined/self_speculative/outputs/probe/probe_qwen_qwen3-8b_q4_k4.md)。

### 2. Go/No-Go 物理实测结论（**NO-GO for Training-Free Block-Skip**）
- **原生 `mlx_lm` 对照排除代码开销**：原生 `mlx_lm.generate_step` 当前负载下为 `12.12–14.22 tok/s`，自研 `generate_standard_greedy` 为 `15.81 tok/s`（零引擎开销）；原生 `model(L) + argmax` 并行验证曲线为 `L=1: 1.00x, L=2: 1.31x, L=4: 1.49x, L=5: 1.62x, L=8: 2.69x`；即便原生外部小草稿 `Qwen3-1.7B → 8B`（Python code `draft_share=70.5%`）也仅 `0.93x`（`K=2`）/ `0.76x`（`K=4`）。
- **硬件无关的接受率塌缩证伪 Training-Free 块跳过**：
  - `mlp_skip_30`（仅省 24% 权重，$c_{\text{draft}} \ge 0.76$）：总接受率 $\alpha = 0.559$（`mean_acc=2.19/4`；Code `0.76`, ICL `0.93`, Writing `0.35`, Reasoning `0.55`），即便在理想化 $\beta(4)=1.05$ 下理论上限仅 `0.78x`；
  - `mlp_skip_45`：$\alpha = 0.374$；`mlp_skip_60`：$\alpha = 0.136$；`layer_skip_50`：$\alpha = 0.119$（`mean_acc=0.46/4`）。
- **门禁决策**：暂停盲目开发 Step 3 块跳过坐标校准器，向用户汇报 Go/No-Go 实证并决策转向零草稿开销路线（Prompt-Lookup / Suffix N-gram 无损自投机、`Qwen3-0.6B` 超小草稿或训练轻量 EAGLE/Draft 头）。
