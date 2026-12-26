---
id: 单层_pinned_staging_优化_seed_oss_适配与_colab_g4_32b72b_bf16_实测_020
title: 单层 Pinned Staging 优化 + seed_oss 适配与 Colab G4 32B/72B BF16 实测
status: active
priority: medium
tags: []
session: conversation://1201f567-cf0d-4ef8-a256-e9904c9f1955
---

# 单层 Pinned Staging 优化 + seed_oss 适配与 Colab G4 32B/72B BF16 实测

## 任务目标与背景
为 `cuda_backend` 增加单层复用 pinned staging buffer（消除 `disk_safetensors` 同步 pageable H2D 瓶颈，T4 曾实测慢 5.9x）与 `seed_oss` 架构别名映射；推送后在 Colab G4 (RTX PRO 6000 Blackwell 96 GB) 上实测 `Qwen/Qwen3-32B` (`pinned_cpu`) 与 `Qwen/Qwen2.5-72B-Instruct` (`disk_safetensors` 免量化 145 GB BF16 硬塞单卡 96 GB)，验证双虚室显存/速度/recall 指标并沉淀知识库。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 阶段进度（2026-12-26）
- **本地代码已完成并推送 `origin main`**：Commit **`54890b8`**
  - `cuda_backend/streaming_mlp.py`：新增 `disk_safetensors` 单层复用 pinned staging buffer + `torch.cuda.Event` 同步保护，并透传 `pinned_staging_bytes` / `staging_copy_ms_total`。
  - `cuda_backend/model.py`：新增 `"seed_oss"` 架构别名映射（`attention_bias=True`, `attention_out_bias -> o_proj_bias`, `qk_norm=False`）。
  - `cuda_backend/benchmark_colab.py`：透传 `pinned_staging_gb` 与 `staging_copy_ms`。
  - `tests/test_cuda_backend.py`：**17/17**（16 passed, 1 skipped live，`0.622s`）。
- **Colab 高端卡轮询结果（`0.00 CU` 消耗）**：
  - `catclever`：`11:47:51Z -> 13:08:18Z` 共 10 轮（10× `G4` + 10× `A100`），**20/20 均为区域 `503 Service Unavailable`**（无 `403`/`429`，无残留实例，`2499.34 CU` 未动，`Active assignments: 0`）。
  - `kaelina`：此前探测 `G4` 亦为 `503 Service Unavailable`（`1021.42 CU` 未动，`Active assignments: 0`）。
- **待续**：等低峰窗口重跑 `G4` / `A100` / `H100`（或先用 `L4`/`T4` 验证单层 pinned staging buffer 的提速幅度），同时可零 CU 先行推进 `#021`（Gemma-4 31B & Qwen3.8-27B 适配）。
