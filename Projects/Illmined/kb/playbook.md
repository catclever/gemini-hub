---
title: Illmined 运维与实验执行手册 (Playbook)
description: 修正 Playbook 中 test_live_hf_checkpoint_smoke 的 unittest discover 调用方式（tests/
  无 __init__.py）。
date: '2026-12-26'
---

## 1. 环境与依赖管理

- **硬件与系统约束**：
  - Apple Silicon MLX 主线：`kv_sparsity/`、`streaming_expert/` 依赖 `mlx` 与 `mlx-metal` 统一内存架构（UMA）。
  - PyTorch + CUDA / MPS 跨平台双虚室支线：`cuda_backend/` 为纯 PyTorch + `safetensors` 实现，通过可选依赖组 `[cuda]` 安装，不污染 MLX 主环境。
- **Python 与包管理**：Python `3.12`（由 `uv` 管理，配置见 `pyproject.toml` 与 `uv.lock`，虚拟环境位于 `.venv/`）。
- **同步与校验环境**：
  ```bash
  uv sync
  # 安装可选 PyTorch 依赖以运行 cuda_backend/
  uv sync --extra cuda
  uv run --no-sync python -c "import mlx.core as mx, mlx_lm; print(mx.__version__, mx.default_device())"
  ```

## 2. 离线校准与聚类脚本

- **构建校准语料（需确保本地 `data` 软链接指向训练 parquet 目录）**：
  ```bash
  uv run python weight_clustering/build_calibration_dataset.py
  ```
- **生成 1D 列稀疏 Balanced KMeans 置换索引**：
  ```bash
  uv run python dynamic_sparsity_1d/build_1d_cluster_permutation.py
  ```
- **生成 Clustered MoE 神经元聚类专家映射**：
  ```bash
  uv run python clustered_moe/neuron_clustering.py
  ```

## 3. 稀疏推理、自投机与双虚室核心命令

- **2D 分块动态绝对稀疏（含融合 Metal Bitonic-Sort 内核）**：
  ```bash
  uv run python dynamic_sparsity/dynamic_sparse_inference.py
  ```
- **1D 结构化列/行动态稀疏**：
  ```bash
  uv run python dynamic_sparsity_1d/dynamic_1d_sparse_inference.py
  ```
- **Prefill 画像引导的上下文物理切片剪枝**：
  ```bash
  uv run python contextual_sparsity/contextual_sparse_inference.py
  ```
- **MacMoE 粗粒度聚类专家路由基准**：
  ```bash
  uv run python clustered_moe/moe_inference.py
  ```
- **记忆空间动态虚室 (`kv_sparsity/` — 零量化免训练动态 KV Cache 稀疏驱逐)**：
  ```bash
  # CPU 核心单测（沙盒内可跑，含 RoPE 解耦、PyramidKV、SafeRotatingKVCache）
  .venv/bin/python -m unittest discover -s tests -p "test_kv_sparsity_core.py" -v

  # Apple Silicon Metal 集成测试（校验真实 UMA Active Memory 回落）
  HF_HUB_OFFLINE=1 .venv/bin/python -m unittest discover -s tests -p "test_kv_sparsity_mlx.py" -v

  # 长上下文评测（支持 --suite {niah,multiturn,abba,all} 与 --enable-pld）
  HF_HUB_OFFLINE=1 .venv/bin/python -m kv_sparsity.eval_long_context \
    --model Qwen/Qwen3-8B --suite multiturn --turns 20 --multiturn-budget 2048
  HF_HUB_OFFLINE=1 .venv/bin/python -m kv_sparsity.eval_long_context \
    --model Qwen/Qwen3-8B --suite abba --lengths 8192,16384,32768 --keep-ratios 0.20 --trials 2 --enable-pld
  HF_HUB_OFFLINE=1 .venv/bin/python -m kv_sparsity.eval_long_context \
    --model Qwen/Qwen3-8B --suite niah --fast --lengths 8192 --keep-ratios 0.20
  ```
- **权重空间动态虚室 (`streaming_expert/` — 64 对齐 4-bit 共激活分片 + 流式满血读题 + 双虚室联动)**：
  ```bash
  # CPU 核心单测（沙盒内可跑，含 64 对齐共激活聚类、alpha_l、base_prior、F_NOCACHE os.pread）
  .venv/bin/python -m unittest discover -s tests -p "test_streaming_expert_core.py" -v

  # 离线导出 64 通道共激活 4-bit 微专家分片库（含 32 样本 ChatML 通用先验）
  HF_HUB_OFFLINE=1 .venv/bin/python -m streaming_expert.exporter \
    --model Qwen/Qwen3-8B --output streaming_expert/outputs/stores/qwen3_8b_e192_coact_q4 \
    --expert-width 64 --protect-first 4 --protect-last 1 --calib-samples 32

  # Apple Silicon Metal 集成测试
  HF_HUB_OFFLINE=1 STREAMING_EXPERT_TEST_STORE=streaming_expert/outputs/stores/qwen3_1_7b_e96_coact_q4 \
    .venv/bin/python -m unittest discover -s tests -p "test_streaming_expert_mlx.py" -v

  # 全套 5 维 + 8K 双虚室联动评测（--suite {memory,icl,opengen,drift,dual,all}）
  HF_HUB_OFFLINE=1 .venv/bin/python -m streaming_expert.eval_streaming \
    --store streaming_expert/outputs/stores/qwen3_8b_e192_coact_q4 --base-model Qwen/Qwen3-8B \
    --suite all --keep-ratios 0.55,0.45 --dual-context-len 8192 --kv-keep-ratio 0.20 --enable-pld
  ```
- **PyTorch + CUDA / MPS 跨平台双虚室后端 (`cuda_backend/` — 面向 Colab G4 32B/72B BF16)**：
  ```bash
  # 沙盒 CPU 单测（合成模型 + 数学对齐 + pinned_cpu / disk_safetensors + 懒加载隔离）
  .venv/bin/python -m unittest discover -s tests -p "test_cuda_backend.py" -v

  # 真实本地 / Colab HF 权重端到端单元测试（Qwen3-1.7B；tests/ 无 __init__.py 必须用 discover）
  HF_HUB_OFFLINE=1 ILLMINED_TORCH_SMOKE_MODEL=Qwen/Qwen3-1.7B \
    .venv/bin/python -m unittest discover -s tests -p "test_cuda_backend.py" -k test_live_hf_checkpoint_smoke -v

  # 本地 Mac MPS 全 5 套件快速冒烟（0 Colab CU）
  HF_HUB_OFFLINE=1 .venv/bin/python -m cuda_backend.benchmark_colab \
    --model Qwen/Qwen3-1.7B --device auto --dtype bf16 --offload-mode disk_safetensors \
    --weight-keep 0.60 --kv-keep 0.25 --protect-first 3 --protect-last 1 \
    --suite all --niah-length 2048 --fast --local-files-only

  # Colab G4 (RTX PRO 6000 Blackwell 96 GB) 32B / 72B 启动处方
  python -m cuda_backend.benchmark_colab \
    --model Qwen/Qwen3-32B --device cuda --dtype bf16 --offload-mode pinned_cpu \
    --weight-keep 0.55 --kv-keep 0.20 --protect-first 4 --protect-last 1 --suite all --niah-length 16384
  python -m cuda_backend.benchmark_colab \
    --model Qwen/Qwen2.5-72B-Instruct --device cuda --dtype bf16 --offload-mode disk_safetensors \
    --weight-keep 0.55 --kv-keep 0.20 --protect-first 4 --protect-last 1 --suite all --niah-length 16384
  ```

## 4. 评测基准套件 (Benchmarks)

- **下载评测数据集（MT-Bench / WikiText-2 / HellaSwag）**：
  ```bash
  uv run python dynamic_sparsity/benchmark/download_datasets.py
  ```
- **HellaSwag 常识推理准确率评测**：
  ```bash
  uv run python dynamic_sparsity/benchmark/run_hellaswag.py
  uv run python dynamic_sparsity_1d/benchmark/run_hellaswag.py
  ```
- **WikiText-2 困惑度 (PPL) 评测**：
  ```bash
  uv run python dynamic_sparsity/benchmark/run_ppl.py
  ```
- **MT-Bench 开放生成评测（需本地 `http://localhost:4567/evaluate` LLM Judge 服务在线）**：
  ```bash
  uv run python dynamic_sparsity/benchmark/run_benchmark.py
  uv run python dynamic_sparsity_1d/benchmark/run_benchmark.py
  ```

## 5. Git 归档与远端同步流程

1. 检查工作树状态，确认忽略项（`.venv/`、`.agent/`、`dev_test/`、`data/`、`**/outputs/`、`*.pkl`、`*.safetensors`）未被暂存：
   ```bash
   git status -u
   ```
2. 按逻辑单元暂存、提交并推送到 `origin main`（`https://github.com/catclever/Illmined.git`）：
   ```bash
   git add <paths>
   git commit -m "<type>: <concise summary>"
   git push origin main
   ```
