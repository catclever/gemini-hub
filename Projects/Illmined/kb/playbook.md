---
title: Illmined 运维与实验执行手册 (Playbook)
description: Illmined 项目 uv 环境管理、离线聚类校准、四条稀疏推理支线运行、评测基准与 Git 同步标准操作手册。
date: '2026-11-11'
---

## 1. 环境与依赖管理

- **硬件与系统约束**：仅支持 Apple Silicon (M1/M2/M3/M4) macOS，强依赖 `mlx` 与 `mlx-metal` 统一内存架构（UMA）。
- **Python 与包管理**：Python `3.12`（由 `uv` 管理，配置见 `pyproject.toml` 与 `uv.lock`，虚拟环境位于 `.venv/`）。
- **同步与校验环境**：
  ```bash
  uv sync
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

## 3. 四条稀疏推理路线验证命令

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
