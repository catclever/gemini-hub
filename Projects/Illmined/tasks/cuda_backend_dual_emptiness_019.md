---
id: cuda_backend_dual_emptiness_019
title: Milestone 5：PyTorch + CUDA 双虚室轻量后端 (`cuda_backend/`) 本地实现与单测
status: active
priority: high
tags:
- milestone-5
- cuda-backend
- pytorch
- dual-emptiness
- colab-ready
session: conversation://1201f567-cf0d-4ef8-a256-e9904c9f1955
---

# Milestone 5：PyTorch + CUDA 双虚室轻量后端 (`cuda_backend/`) 本地实现与单测

## 任务目标与背景
为后续 Colab G4（96 GB RTX PRO 6000 Blackwell）跑 32B / 72B BF16 超大模型做零 CU 本地准备：实现轻量原生 PyTorch + CUDA 双虚室推理后端（`cuda_backend/`），统一承载记忆空间动态虚室（PyTorch `SparseKVCache`：RoPE/物理长度解耦、GQA 逐头留白、PyramidKV、Always-Score + `max_decay`）与权重空间动态虚室（Pinned Host CPU RAM / Direct `safetensors` 流式满血读题、CUDA 异步预取、逐神经元精确 Top-K 切片、在线 `alpha_l` 残差缩放、多轮满血流式 Prefill），并在本地完成全套单元测试与 `Qwen3-1.7B` 真实权重 PyTorch 冒烟验证（全程 0 Colab CU 消耗）。

设计文档：/Users/kael/.gemini/Projects/Illmined/design/2026-12-25_cuda_backend_dual_emptiness_plan.md
参考知识库：kb/dynamic_kv_cache_sparsity_findings.md、kb/streaming_contextual_expert_residency_findings.md、kb/graveyard/blind_streaming_kv_eviction_and_prefill_logits_trap.md、kb/graveyard/streaming_expert_multiturn_prefill_and_code_floor.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
