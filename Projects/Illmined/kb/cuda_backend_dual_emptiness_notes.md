---
title: PyTorch + CUDA 双虚室后端 (cuda_backend/) 架构与实测记录
description: PyTorch + CUDA 双虚室后端 cuda_backend/ 架构、本地 MPS 与真实 Colab T4 CUDA 验证结果（0.02
  CU，全套 RC=0，pinned_cpu Prefill 较 disk_safetensors 快 5.9x）及 G4 启动处方。
date: '2026-12-26'
---

## 1. 核心架构与零依赖漂移设计

为消除 Colab 环境中 `transformers 4.x / 5.x` 内部模型类 API 漂移风险，同时彻底规避 MLX/Apple Silicon 专属依赖对 `cuda_backend/` 的污染，后端采用**纯原生 PyTorch + `safetensors` 直读**设计：

- **强隔离懒加载 (`cuda_backend/__init__.py`)**：`import cuda_backend` 绝不触发 `import torch` 或 `import mlx`，仅暴露 `is_torch_available()` 与 `__getattr__` 懒加载入口；`pyproject.toml` 将 `torch>=2.5.0` 置于可选 `[project.optional-dependencies] cuda` 组。
- **零重写复用纯 NumPy 数学内核**：
  - 记忆空间复用 `kv_sparsity.scoring`（`compute_layer_budgets_np`、`sample_chunk_obs_indices_np`）。
  - 权重空间复用 `streaming_expert.clustering`（`compute_token_weights_np`、`compute_layer_keep_counts_np`、`blend_prompt_and_prior_scores_np`、`blend_multiturn_expert_scores_np`、`compute_output_scale_alpha_np`、`should_use_dense_turn_prefill`）。
- **支持架构 (`TransformerArchConfig`)**：原生解析 `config.json` 与 `model-*.safetensors`，支持 `qwen3`（含 `q_norm`/`k_norm`）、`qwen2`（含 QKV bias）、`llama`（标准 GQA + RoPE + SwiGLU）。

## 2. 双虚室 CUDA/PyTorch 关键机制

### 2.1 记忆空间：`TorchSparseKVCache` (`cuda_backend/kv_cache.py`)
- **逻辑/物理严格解耦**：`offset` 追踪逻辑 RoPE 位置且 `evict()` 绝不修改；`evict()` 将保留槽位重整为紧凑新张量并释放旧 buffer，供 PyTorch/CUDA 分配器实时回收。
- **墓地铁律内建**：
  - Always-Score-Before-Budget：未超预算前即写入归一化因果显著性锚点，防止早轮事实被晚轮干扰清洗。
  - BOS 排除 `active_mean` + `max_decay=0.90` + `F.avg_pool1d` 局部短语平滑。
  - Prefill 永不物化 `[1, L, V]` 全序列 logits（仅计算 `lm_head(norm(h[:, -1:, :]))`）。
- **多轮 `post_prefill` 评分纪律**：多轮对话（`MultiTurnTorchSession`）在 `post_prefill` 模式下应保持 `use_chunk_obs_for_kv=False`（与 MLX `MultiTurnSparseSession` 对齐）。若在干扰轮误开 `use_chunk_obs=True`，干扰轮尾部自注意尖峰会拉高 `active_mean` 分母并压碎历史前缀事实分，导致早轮召回骤降（1.7B 实测从 `0/5` 恢复至 `4/5`）。`use_chunk_obs=True` 仅用于 `chunked_streaming` 模式的长 Prefill 中间块。

### 2.2 权重空间：原生 BF16 神经元级流式微专家 (`cuda_backend/streaming_mlp.py`)
- **粒度优势 (`granularity=1`)**：BF16 权重无需像 MLX 4-bit 那样按 64 通道分组离线重排，可直接按 `torch.index_select` 做神经元级精确切片，**无需额外生成离线副本磁盘占用**。
- **双分级冷存储 (`HostExpertStore`)**：
  - `pinned_cpu`：流式层 FFN 常驻锁页主机内存（CUDA 启用 `pin_memory()` + 独立 `torch.cuda.Stream` 与 `non_blocking=True` 双流异步预取重叠 PCIe H2D 与前层计算），Prefill 零磁盘 I/O；适合 **Qwen3-32B BF16（~65 GB）** 等主机 RAM 充裕场景。
  - `disk_safetensors`：主机内存驻留 **0.000 GB** 完整 FFN，逐层通过 `SafetensorsShardIndex` 批量打开对应分片、加载到 GPU 计算后立即释放 CPU 副本；适合 **Qwen2.5-72B BF16（~140 GB）** 突破 Colab 主机 RAM 上限。
- **工程护栏**：
  - `recommended_keep_ratio()` 强制 `coding` / `open_gen` 任务 `keep_ratio >= 0.75`。
  - 多轮 `turn_prefill` 强制 `len(new_token_ids) >= 64` 走 100% 满血 Dense 流式重读并按 `max(new_norm, 0.75 * prev_norm)` 融合神经元分；短轮 `< 64` 直接在常驻稀疏 MLP 上零传输执行。
  - 在线最小二乘输出缩放 `alpha_l`（`[0.85, 1.35]`），默认仅采样 `<= 32` 个位置以极低开销补偿截断幅度漂移。

## 3. 实测结果

### 3.1 本地零 CU 单元测试（沙盒 CPU）
- `tests/test_cuda_backend.py`：**14/14 PASSED**（`0.437s`）。
- 既有 CPU 回归：`test_kv_sparsity_core.py` **19/19**、`test_streaming_expert_core.py` **17/17**。
- 真实 HF 权重冒烟（`ILLMINED_TORCH_SMOKE_MODEL=Qwen/Qwen3-1.7B`）：**1/1 PASSED**（`7.540s`）。

### 3.2 本地 Apple Silicon MPS（`Qwen/Qwen3-1.7B`, `torch.bfloat16`, `weight_keep=0.60`, `kv_keep=0.25`, `protect=3+1`）

| 指标 / 套件 | `disk_safetensors` 模式 | `pinned_cpu` 模式 |
|---|---:|---:|
| Cold Weight / Resident Weight | `1.517 GB` → `2.530 GB` | `1.517 GB` → `2.530 GB` |
| Host Store RAM / Process RSS | **`0.000 GB`** / `0.688 GB` | `1.688 GB` / `1.212 GB` |
| Disk Read / H2D Transfer | `1728 MB (258 ms)` / `1728 MB (241 ms)` | **`0.0 MB (0 ms)`** / `1728 MB (275 ms)` |
| Prefill / Decode Speed | `269.4 tok/s` / `63.5 tok/s` | **`424.6 tok/s`** / **`71.1 tok/s`** |
| Mean `alpha_l` | `1.0049` | `1.0049` |
| Suite 2: Fictional ICL | `4/5 (80.0%)`, `0` loops | — |
| Suite 3: Fictional NIAH (`L=1024`) | **`2/2 (100.0%)`**, Exact **`100.0%`**, KV `112→28 MB (-75%)` | — |
| Suite 4: Open-Gen (`auto >=0.75`) | **`0/2` loops**, `D2=0.968 / D3=1.000` | — |
| Suite 5: Multi-Turn (5 Turns) | **`4/5 (80.0%)`**, T4 `0 MB` 零传输, T5 **`100% Exact`**, `764→512` KV | — |

### 3.3 真实 NVIDIA CUDA 验证 — Colab T4（`Tesla T4`, 15.3 GB VRAM, CC 7.5, `torch 2.14.1+cu130`, `transformers 5.24.1`, **0.02 CU**）
- **环境与兼容性**：Colab 默认环境零 `pip install`；`F.scaled_dot_product_attention(..., enable_gqa=True)` 在 FP16 / BF16 / FP32 预填充与带 bool causal mask 缓存解码下全部原生走通，相对 `repeat_interleave` 误差 **`0.000000e+00`**。
- **单测**：`discover -s tests -p "test_cuda_backend.py" -v` **14/14**（`3.705s`）+ live HF 冒烟 **1/1**（`10.193s`）。（注：`tests/` 无 `__init__.py`，请使用 `discover` 形式而非 `tests/test_cuda_backend.py` 模块路径。）

| 指标 / 套件（T4, `Qwen3-1.7B`） | `pinned_cpu` (`fp16`) | `disk_safetensors` (`fp16`) | `pinned_cpu` (`bf16`) |
|---|---:|---:|---:|
| Cold → Resident / Peak VRAM | `1.518 → 2.530 / 2.688 GB` | `1.518 → 2.530 / 2.688 GB` | `1.518 → 2.530 / 2.688 GB` |
| Host Store RAM / Process RSS | `1.688 GB` / `3.513 GB` | **`0.000 GB`** / **`1.906 GB`** | `1.688 GB` / `3.401 GB` |
| Disk Read / H2D `transfer_ms` | **`0.0 MB`** / **`4.22 ms`** (异步入队) | `1728 MB (28.8 ms)` / `1683.4 ms` (同步 pageable) | `0.0 MB` / `4.45 ms` |
| Prefill / Decode Speed | **`331.6 tok/s`** / **`22.7 tok/s`** | `56.6 tok/s` / `18.5 tok/s` | `263.2 tok/s` / `19.3 tok/s` |
| Suite 2: Fictional ICL | `4/5 (80.0%)`, `0` loops | — | — |
| Suite 3: Fictional NIAH (`L=1024`) | **`2/2 (100.0%)`**, Exact **`100.0%`**, KV `112→28 MB (-75%)` | — | — |
| Suite 4: Open-Gen (`auto >=0.75`) | **`0/2` loops**, `D2=0.984 / D3=1.000` | — | — |
| Suite 5: Multi-Turn (5 Turns) | **`4/5 (80.0%)`**, T5 **`100% Exact`**, `793→512` KV | — | — |

- **重要 CUDA 实测发现**：
  - `pinned_cpu` 的 `pin_memory()` + 双 `torch.cuda.Stream` 异步预取相比 `disk_safetensors` 同步 pageable H2D，**Prefill 快 ~5.9x**（`0.77s` vs `4.53s`）；后续若要在 G4 跑 `72B disk_safetensors`，可进一步增加单层复用 pinned staging buffer 优化 H2D。
  - 精简打包时需注意 `kv_sparsity/__init__.py` 会引入 `self_speculative/`，`structural_pruning/eval/__init__.py` 会引入 `benchmarks.py`/`runner.py`；在 G4 上直接 `git clone` 完整仓库即可规避缺文件问题。
  - 计费校验：关机后 `Active assignments: 0`、`Usage rate: 0.00/hr`，全程仅消耗 **`0.02 CU`**。

## 4. Colab G4 (RTX PRO 6000 Blackwell 96 GB) 启动处方

1. **Qwen3-32B BF16（~65 GB，推荐 `pinned_cpu` 异步 PCIe 预取）**：
   ```bash
   python -m cuda_backend.benchmark_colab \
     --model Qwen/Qwen3-32B --device cuda --dtype bf16 \
     --offload-mode pinned_cpu --weight-keep 0.55 --kv-keep 0.20 \
     --protect-first 4 --protect-last 1 --suite all --niah-length 16384
   ```
2. **Qwen2.5-72B-Instruct BF16（~140 GB，推荐 `disk_safetensors` 零主机 RAM 爆仓风险）**：
   ```bash
   python -m cuda_backend.benchmark_colab \
     --model Qwen/Qwen2.5-72B-Instruct --device cuda --dtype bf16 \
     --offload-mode disk_safetensors --weight-keep 0.55 --kv-keep 0.20 \
     --protect-first 4 --protect-last 1 --suite all --niah-length 16384
   ```
