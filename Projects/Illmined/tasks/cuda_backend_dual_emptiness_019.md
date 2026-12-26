---
id: cuda_backend_dual_emptiness_019
title: Milestone 5：PyTorch + CUDA 双虚室轻量后端 (`cuda_backend/`) 本地实现与单测
status: completed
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

## 验证结论

### 1. 质量验证（单测 + 真实本地 BF16 权重端到端实测，0 Colab CU）
- **语法与懒加载隔离**：
  - `.venv/bin/python -m py_compile cuda_backend/*.py tests/test_cuda_backend.py` -> PASS
  - `import cuda_backend; assert 'torch' not in sys.modules` -> PASS（未污染 MLX 主线）
- **CPU 单元测试（直接复用 `dev` 沙盒实测结果，符合单测单次执行准则）**：
  - `.venv/bin/python -m unittest discover -s tests -p "test_cuda_backend.py" -v` -> **14/14 PASSED**（`0.437s`，1 skipped live test）
  - 既有核心回归：`test_kv_sparsity_core.py` **19/19 PASSED**（`0.131s`），`test_streaming_expert_core.py` **17/17 PASSED**（`0.121s`）
- **真实 HF Checkpoint 端到端冒烟（Apple Silicon MPS / `Qwen/Qwen3-1.7B` BF16，`HF_HUB_OFFLINE=1`）**：
  - `ILLMINED_TORCH_SMOKE_MODEL=Qwen/Qwen3-1.7B .venv/bin/python -m unittest tests/test_cuda_backend.py -k test_live_hf_checkpoint_smoke -v` -> **1/1 PASSED**（`7.540s`）
  - **5 套件实测（`disk_safetensors`, `weight_keep=0.60`, `kv_keep=0.25`, `protect=3+1`）**：
    - Memory/IO：Cold `1.517 GB` -> Resident `2.530 GB`，Host Store RAM **`0.000 GB`**（RSS `0.688 GB`），Disk Read `1728 MB (258.1 ms)` / H2D `240.5 ms`，Prefill `269.4 tok/s` / Decode `63.5 tok/s`，`mean alpha_l = 1.0049`
    - Fictional ICL Blind Test：`4/5 (80.0%)`，`0` loops
    - Fictional NIAH (`L=1024`)：**`2/2 (100.0%)`**，Exact **`100.0%`**，KV `112 MB -> 28 MB (-75%)`
    - Open-Gen（自动触发 `>=0.75` 护栏）：**`0/2` loops**，`Distinct-2 = 0.968 / Distinct-3 = 1.000`
    - Multi-Turn 5 轮压力（修正 `use_chunk_obs_for_kv=False` 与 MLX 对齐后）：**`4/5 (80.0%)`** 早轮事实召回（T4 短轮 `0 MB` 零传输，T5 `100% Exact`），逻辑 `764` tokens 压至 `512` 物理 KV（`84.0 MB`）
  - **`pinned_cpu` 实测（`--suite memory --fast`）**：
    - Cold `1.517 GB` -> Resident `2.530 GB`，Host Store RAM `1.688 GB`，Disk Read **`0.0 MB (0.0 ms)`**，Prefill **`424.6 tok/s`** / Decode **`71.1 tok/s`**，`mean alpha_l = 1.0049`

### 2. 交付留痕
- **新增代码**：`cuda_backend/__init__.py`、`cuda_backend/kv_cache.py`、`cuda_backend/streaming_mlp.py`、`cuda_backend/model.py`、`cuda_backend/benchmark_colab.py`、`tests/test_cuda_backend.py`
- **环境配置更新**：`pyproject.toml`（新增可选 `[cuda]` extra `torch>=2.5.0`）、`uv.lock`
- **知识库同步**：已写入 `kb/cuda_backend_dual_emptiness_notes.md` 并更新 `kb/playbook.md`
- **Git / Colab 状态**：变更保存在本地工作树待验收（尚未 `git commit`/`push`，亦未启动任何 Colab 实例，消耗 **0 CU**）

### 3. 真实 NVIDIA CUDA 验证（Colab T4 / `Qwen/Qwen3-1.7B`，**0.02 CU**）
- **环境**：`catclever` / `Tesla T4` (`15360 MiB`, CC 7.5) / `torch 2.14.1+cu130` / `transformers 5.24.1` / `safetensors 0.8.0`（零 `pip install`）
- **`enable_gqa=True` 数值对齐**：FP16 / BF16 / FP32 预填充及带 bool causal mask 缓存解码全部原生走通，`max_diff = 0.000000e+00`
- **单测**：`discover -s tests -p "test_cuda_backend.py" -v` **14/14 PASSED**（`3.705s`）+ live HF 冒烟 **1/1 PASSED**（`10.193s`）
- **端到端实测**：
  - `pinned_cpu` FP16（全 5 套件）：Peak VRAM `2.688 GB`，Host Store `1.688 GB`，`disk_read=0.0 MB`，`transfer_ms=4.22 ms`（双流异步 H2D），`prefill 331.6 tok/s` / `decode 22.7 tok/s`，ICL `4/5 (80%)`、`NIAH L=1024` **`2/2 (100% Exact)`**、Open-Gen `0/2` 循环 (`D2=0.984/D3=1.000`)、Multi-Turn **`4/5 (80%)`**（T5 `100% Exact`）
  - `disk_safetensors` FP16（`memory`）：Peak VRAM `2.688 GB`，Host Store **`0.000 GB`**（RSS `3.51 GB -> 1.91 GB`），`disk_read=28.8 ms` / `transfer_ms=1683.4 ms`（同步 pageable），`prefill 56.6 tok/s` / `decode 18.5 tok/s`
  - `pinned_cpu` BF16（`memory`）：`is_bf16_supported()=True`，正常运行（`prefill 263.2 tok/s` / `decode 19.3 tok/s`）
- **计费校验**：`Active assignments: 0`、`Usage rate: 0.00/hr`、`3325.30 -> 3325.28 CU`（**0.02 CU**）

- **最终归档**：已提交并推送至 `origin main`，Commit SHA: `137907db6771cf276d5eca52c04c8981eece53b8`（`1dda1bd..137907d`，8 files changed, 5617 insertions）。临时子代理（`dev` / `colab` / `ops`）已全部静默清理。
