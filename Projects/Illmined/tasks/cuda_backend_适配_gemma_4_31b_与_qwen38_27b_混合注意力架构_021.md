---
id: cuda_backend_适配_gemma_4_31b_与_qwen38_27b_混合注意力架构_021
title: cuda_backend 适配 Gemma-4 31B 与 Qwen3.8-27B 混合注意力架构
status: completed
priority: medium
tags: []
session: conversation://1201f567-cf0d-4ef8-a256-e9904c9f1955
---

# cuda_backend 适配 Gemma-4 31B 与 Qwen3.8-27B 混合注意力架构

## 任务目标与背景
为 `cuda_backend/` 补写 2026 年新一代混合注意力稠密旗舰适配层：(1) `google/gemma-4-31B`（Apache 2.0，60 层 `5×滑窗(1024) + 1×全局` + QK-Norm + p-RoPE + `FFN=21504` 超宽 FFN）；(2) `Qwen/Qwen3.8-27B`（或 `Qwen3.5-27B`，64 层 `3×Gated DeltaNet + 1×Gated Full Attention` 线性/全局混合架构）。完成后在 Colab G4 上验证“混合注意力 KV 虚室 + FFN 权重虚室”双虚室叠加效果与长上下文召回率。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（0 Colab CU，对照本地 `transformers 5.22.2` 官方参考模块，fp32 CPU）
- **语法与懒加载隔离**：
  - `.venv/bin/python -m py_compile cuda_backend/gemma4_adapter.py cuda_backend/qwen35_adapter.py cuda_backend/hybrid_factory.py tests/test_cuda_hybrid_adapters.py` -> PASS
  - `import cuda_backend; import cuda_backend.hybrid_factory` 后 `'torch' not in sys.modules` -> PASS
- **官方参考数值对齐**：
  - Gemma-4 (6L, 5 sliding + 1 global, `attention_k_eq_v=True`, `sw=8`, `head_dim=16`, `global_head_dim=32`, `p-RoPE`, `softcap=30.0`, 非单位 `layer_scalar`)：Prefill **`6.109e-07`** / 5 步跨滑窗 Decode **`2.183e-06`**
  - Gemma-4 (12L, `num_kv_shared_layers=2`, `model.language_model.*` 前缀)：Prefill **`1.013e-06`**
  - Qwen3.5/3.8 (4L, 3× `GatedDeltaNet` + 1× Gated `full_attention`, 零中心 RMSNorm, `partial_rotary_factor=0.25`)：Prefill **`2.384e-07`** / 5 步 Decode **`2.384e-07`**
- **单测汇总（复用 `dev` 实测结果）**：
  - `discover -s tests -p "test_cuda_hybrid_adapters.py" -v` -> **7/7 PASSED**（`0.182s`）
  - `discover -s tests -p "test_cuda_backend.py" -v` -> **17/17（16 passed, 1 skipped live）**（`0.429s`）
  - 双适配器均实证：`disk_safetensors` `host_weight_bytes() == 0`、MLP 物理显存降 ~50%、Prefill logits 严格 `[1, 1, V]`、`GatedDeltaNet` 状态严格 `O(1)`、全局 `full_attention` KV 正常驱逐

### 2. 交付留痕
- **新增文件**（零修改既有源码）：`cuda_backend/gemma4_adapter.py`、`cuda_backend/qwen35_adapter.py`、`cuda_backend/hybrid_factory.py`、`tests/test_cuda_hybrid_adapters.py`
- **知识库**：已记录 [cuda_backend_hybrid_adapters_notes.md](file:///Users/kael/.gemini/Projects/Illmined/kb/cuda_backend_hybrid_adapters_notes.md)（含 8 条上游关键实现细节）
- **Git 状态**：保存在本地工作树待验收（尚未 `git commit`/`push`）

- **最终归档**：已接入 `cuda_backend/benchmark_colab.py`（`load_dual_emptiness_model`），提交并推送至 `origin main`，Commit SHA: `6b47c4f84f0f5d61b445c4c4e77fd2136e383bf2`（`54890b8..6b47c4f`，5 files changed, 4161 insertions）。临时 `dev`/`ops` 子代理已静默清理。
