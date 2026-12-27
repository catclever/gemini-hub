---
title: PyTorch + CUDA 混合注意力适配层（Gemma-4 31B 与 Qwen3.5/3.8-27B）
description: cuda_backend Gemma-4 31B 与 Qwen3.5/3.8-27B 混合注意力适配层架构、transformers 5.22.2
  fp32 机器精度对齐（2.38e-7 至 2.18e-6）及 8 条上游关键实现细节。
date: '2026-12-27'
---

## 1. 新增模块（零破坏既有 `qwen3`/`qwen2`/`llama`/`seed_oss` 路径）

- **`cuda_backend/gemma4_adapter.py` (`DualEmptinessGemma4Model`)**：
  - 面向 `google/gemma-4-31B`（非 PLE、非 MoE Dense；遇到 `hidden_size_per_layer_input > 0` 或 `enable_moe_block=True` 会显式抛出 `NotImplementedError`）。
  - 5:1 局部滑窗（`sliding_window=1024`）+ 全局全注意力，支持异构 `head_dim` / `global_head_dim`、`num_global_key_value_heads`、`attention_k_eq_v`、`num_kv_shared_layers`、sandwich RMSNorm、`layer_scalar`、`final_logit_softcapping`、GeGLU（`gelu_tanh`）与 proportional RoPE。
  - **双虚室策略**：仅全局 `full_attention` 层使用 `TorchSparseKVCache` 做动态显著性驱逐；局部 `sliding_attention` 层使用严格有界的 `SlidingWindowKVCache`（物理长度 `<= sliding_window`，逻辑 RoPE `offset` 独立递增）；中段全层 GeGLU FFN 经 `HostExpertStore` 流式加载并做 `alpha_l` 缩放。
- **`cuda_backend/qwen35_adapter.py` (`DualEmptinessQwen35Model`)**：
  - 面向 `Qwen/Qwen3.5-27B` / `Qwen/Qwen3.8-27B`（`model_type` 支持 `qwen3_5`、`qwen3_5_text`、`qwen3_8`、`qwen3_8_text`）。
  - 3:1 `GatedDeltaNet` 线性注意力 + Gated `full_attention` 混合栈。
  - **双虚室策略**：3/4 的线性层保持严格 `O(1)` 常数级递归状态 + 因果 `conv1d` 滚动缓存；仅 1/4 的全局 `full_attention` 层做 `TorchSparseKVCache` 动态稀疏驱逐；全层中段 SwiGLU FFN 均经 `HostExpertStore` 流式驻留。
- **`cuda_backend/hybrid_factory.py`**：
  - 提供 `detect_model_family` 与 `load_dual_emptiness_model`（严格懒加载，不污染 `import cuda_backend`），便于 `benchmark_colab.py` 一行接入。

## 2. 零 CU 官方参考对齐实测（对比 `transformers 5.22.2`，CPU fp32）

| 适配模型 / 测试场景 | Prefill max diff | Decode (5 步) max diff | 关键验证点 |
|---|---:|---:|---|
| Gemma-4 (6L, 5 sliding + 1 global, `k_eq_v`, `sw=8`, `p-RoPE`, `softcap=30`) | **`6.109e-07`** | **`2.183e-06`** | 跨过 `sliding_window` 后 RoPE 严格连续 |
| Gemma-4 (12L, `num_kv_shared_layers=2`, `model.language_model.*`) | **`1.013e-06`** | — | 多模态权重前缀 + KV 共享全长捕获 |
| Qwen3.5/3.8 (4L, 3× `GatedDeltaNet` + 1× Gated `full_attention`) | **`2.384e-07`** | **`2.384e-07`** | 线性状态 `O(1)` 恒定 + 全局 KV 驱逐 |

- **单测汇总**：
  - `tests/test_cuda_hybrid_adapters.py`：**7/7 PASSED**（`0.182s`）
  - `tests/test_cuda_backend.py`：**17/17（16 passed, 1 skipped live）**（`0.429s`）
  - `disk_safetensors` 模式下双适配器均验证 `host_weight_bytes() == 0`、MLP 物理显存降 ~50%、Prefill logits 严格 `[1, 1, V]`。

## 3. 上游 `transformers 5.22.2` 实证坑点备忘

1. **Gemma-4 注意力 `scaling = 1.0`**（非 `head_dim ** -0.5`）：因 `q_norm`（带 scale）、`k_norm`（带 scale）与 `v_norm`（无 scale）已在内部完成归一化。
2. **Gemma-4 `attention_k_eq_v=True`**：全局层无 `v_proj`，`v` 直接复用 `k_proj` 经过 `k_norm`/RoPE **之前**的原始输出，再过 `v_norm`。
3. **Gemma-4 proportional RoPE vs Qwen3.5/3.8 partial RoPE**：前者分母为完整 `head_dim` 并对尾部 `inv_freq` 补零（`cos=1, sin=0`）；后者分母为 `rot_dim = int(head_dim * partial_rotary_factor)`。
4. **Gemma-4 `per_layer_config` 键名补零**：`to_dict()` 会将数字层号序列化为 `'05'`、`'11'`，解析时必须用 `int(k)` 归一化。
5. **Gemma-4 `layer_scalar`**：层出口乘以 `self.layer_scalar` buffer（缺省 `1.0`）。
6. **Gemma-4 `num_kv_shared_layers`**：尾部共享层省略 `k_proj`/`v_proj`/`k_norm`/`v_norm`，在滑动窗口压缩前捕获最后一个同类型非共享层的全长 `(k, v)`。
7. **Qwen3.5/3.8 双 Norm 陷阱**：`Qwen3_5RMSNorm` 使用 **`(1.0 + weight.float())`** 零中心缩放，而 `GatedDeltaNet` 内的 `Qwen3_5RMSNormGated` 使用标准 `weight`（不加 1）再乘 `F.silu(gate.float())`。
8. **Qwen3.5/3.8 `GatedDeltaNet` 真实张量名**：`in_proj_qkv`、`in_proj_z`、`in_proj_b`、`in_proj_a`、`conv1d.weight`、`dt_bias`、`A_log`、`norm.weight`、`out_proj`。
