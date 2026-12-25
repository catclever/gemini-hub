---
title: Milestone 5：PyTorch + CUDA 双虚室轻量后端 (`cuda_backend/`) 架构设计
date: '2026-12-25'
status: approved
task_id: cuda_backend_dual_emptiness
target_hardware: Local Mac (CPU / MPS unit tests & Qwen3-1.7B smoke, 0 CU) -> Future Colab G4 (96 GB RTX PRO 6000 Blackwell, Qwen3-32B & Qwen2.5-72B BF16)
---

# Milestone 5：PyTorch + CUDA 双虚室轻量后端 (`cuda_backend/`) 架构设计

## 1. 背景与设计目标
- **目标**：在不花任何 Colab Compute Units（`0 CU`）的前提下，在本地完成面向 NVIDIA CUDA（特别是 Colab G4 `96 GB` Blackwell）的轻量 PyTorch 双虚室后端，支持直接加载标准 HuggingFace `safetensors` 权重（`Qwen3`、`Qwen2.5`、`Llama-3` 家族），无需离线转换 4-bit 分片即可原生在 BF16/FP16 下执行「权重流式按需驻留 + 动态 KV 稀疏留白」，并在本地完成完整单元测试与 `Qwen3-1.7B` 真实权重 PyTorch 冒烟验证。
- **单一事实源原则**：所有调度、打分、融合与门禁数学（`compute_layer_budgets_np`、`compute_token_weights_np`、`compute_output_scale_alpha_np`、`blend_prompt_and_prior_scores_np`、`blend_multiturn_expert_scores_np`、`should_use_dense_turn_prefill`）直接复用 `kv_sparsity.scoring` 与 `streaming_expert.clustering`，零重复实现。
- **零 `transformers` 模型类版本漂移**：仅使用稳定的 `config.json`、`safetensors.safe_open` 与 `AutoTokenizer`，不猴子补丁易变的 `transformers.models.*.modeling_*` 内部类，确保在本地 `transformers 5.8` 与 Colab `4.x/5.x` 间 100% 兼容。

## 2. 墓地反模式铁律对齐（已过 `kb_audit`）
1. **Prefill 100% 满血 Dense**（反模式 2）：单轮冷读题与多轮 `len(new_tokens) >= 64` 新段落必须执行 100% 满血 Dense FFN Prefill 与 Dense Flash/SDPA Attention。
2. **绝不滞留全序列 `[B, L, V]` Prefill `logits`**（KV 墓地反模式 3）：仅对末位隐状态 `h[:, -1:, :]` 投影 `lm_head`。
3. **单轮盲捞针禁用无问题先验的 `chunked_streaming` KV 驱逐**（KV 墓地反模式 1）：默认 `kv_mode="post_prefill"`；多轮对话始终执行 Always-Score + 去 BOS `active_mean` + `max_decay=0.90`（KV 墓地反模式 2）。
4. **独立 PCIe GPU 合法分级存储**（反模式 3 独立 GPU 例外）：
   - `offload_mode="pinned_cpu"`：将流式层全量 FFN 常驻 Pinned Host CPU RAM，通过独立 `torch.cuda.Stream` 异步 PCIe 预取（`32B BF16` 在高内存 G4 上零磁盘 I/O）；
   - `offload_mode="disk_safetensors"`：流式层全量 FFN 留在本地 NVMe `model-*.safetensors` 中按层惰性 `safe_open` 直读，用完即释（防止 `72B BF16` `140 GB` 撑爆 Host CPU RAM，且无需额外翻倍磁盘空间！）。
5. **任务自适应权重留白护栏**（权重墓地反模式 2）：零上下文写代码/严密推理/开放写作强制 `keep >= 0.75`，上下文密集型问答/RAG 默认 `keep = 0.55`。

## 3. 模块结构 (`cuda_backend/`)

1. **`cuda_backend/__init__.py`**：纯懒导入公开接口（不强制顶层导入 `torch`，允许在纯 MLX 环境安全探测）。
2. **`cuda_backend/kv_cache.py`**：
   - `TorchSparseKVCache`：解耦 `rope_offset`（对外暴露 `offset`）与 `_physical_len`（`size()`），`update_and_fetch(k, v)` 动态扩容，`evict(keep_indices, kept_scores)` 通过 `torch.gather` 分配独立紧凑张量并释放旧缓冲，支持 `trim(n)` 回滚与精确 `nbytes` / `peak_nbytes` 统计。
   - `compute_gqa_obs_scores_torch` & `compute_gqa_causal_chunk_scores_torch` & `select_keep_indices_torch`：PyTorch 原生张量实现（零 $O(L^2)$ 全矩阵，按 KV 头分块计算 float32 softmax + `F.avg_pool1d` 实体保护 + BOS `pos 0..3` 钉死 + `active_mean` + `max_decay=0.90`），在单测中与 `kv_sparsity.scoring` NumPy 参考逐元素对齐（`<1e-5`）！
3. **`cuda_backend/streaming_mlp.py`**：
   - `HostExpertStore`：统一抽象两种冷权重源：
     - `"pinned_cpu"`：持有各流式层 `(gate_w, up_w, down_w)` 的 CPU Pinned Tensor 与预计算 `down_col_norm_sq`，支持 `prefetch_layer_async(layer_idx, device, stream)` 异步 `non_blocking=True` 拷贝至 GPU；
     - `"disk_safetensors"`：仅持有 `model.safetensors.index.json` 映射与每层 `down_col_norm_sq`（按需缓存），按层 `safe_open(..., framework="pt", device="cpu")` 惰性读取并立即释放 CPU 临时缓冲。
   - `ResidentSparseMLPTorch(nn.Module)`：在 GPU/目标设备上仅保存物理切片后的紧凑 `(gate_w [K, D], up_w [K, D], down_w [D, K])` + 标量 `output_scale (alpha_l)` + `kept_indices` + `resident_scores`，原生执行 `F.linear(F.silu(F.linear(x, gate_w)) * F.linear(x, up_w), down_w) * output_scale`。
   - **BF16 逐神经元精确留白 (`granularity=1`) & 可选 64 通道分组 (`granularity=64`)**：无需 4-bit 分组限制，BF16 原生支持精确到单个神经元的 Top-K `torch.index_select` 切片与在线最小二乘 `alpha_l` 补偿！
4. **`cuda_backend/model.py`**：
   - `ModelConfig`：从标准 HF `config.json` 解析 `qwen3` / `qwen2` / `llama`（自动识别 `q_norm`/`k_norm`、`attention_bias`、`tie_word_embeddings`、`head_dim`、`rope_theta`、`rope_scaling`）。
   - `DualEmptinessTorchModel`：
     - `from_pretrained(model_path, device="auto", dtype=torch.bfloat16, offload_mode="pinned_cpu", protect_first=4, protect_last=1)`：直接从 HF 本地目录/缓存的 `*.safetensors` 分片加载，**冷启动绝不把全量流式 FFN 放上 GPU**！
     - `prefill(prompt_ids, cache=None, *, weight_cfg=None, kv_cfg=None)`：逐层推进（可选 `torch.cuda.Stream` 双缓冲预取下一层 FFN）→ 100% Dense Attention + 可选 `TorchSparseKVCache` 当层留白 → 100% Dense SwiGLU + 逐神经元 Top-K 切片 + 在线 `alpha_l` 缩放 + 立即释放全层 GPU 临时缓冲 → 仅投影 `h[:, -1:, :]` 得 `last_logits`；返回完整显存与延迟遥测（CUDA `max_memory_allocated` / `memory_allocated`、Host RSS、H2D/Disk I/O ms）。
     - `generate(prompt_ids, max_tokens=128, ...)` & `MultiTurnDualSession`：支持单轮长文与多轮长对话（遵循 `>=64` token 满血流式 Prefill + `max(new_norm, 0.75 * prev_norm)` 融合铁律）。
5. **`cuda_backend/benchmark_colab.py`**：
   - 一键式评测 CLI（本地 CPU/MPS 冒烟 + 未来 Colab G4 `32B`/`72B` 直接复用！）：支持 `--model`、`--device {auto,cuda,mps,cpu}`、`--offload-mode {pinned_cpu,disk_safetensors}`、`--weight-keep`、`--kv-keep`、`--suite {memory,icl,niah,opengen,multiturn,all}`，复用 `structural_pruning.eval.fictional_icl` 与 `kv_sparsity.eval_long_context` 虚构防作弊语料，输出 JSON + Markdown 报告至 `cuda_backend/outputs/`。
6. **`tests/test_cuda_backend.py`**：
   - 全覆盖 PyTorch 单元测试：
     - `TorchSparseKVCache` 与 `kv_sparsity.scoring` NumPy 参考数值等价（`<1e-5`）、RoPE 逻辑位置解耦、PyramidKV 异构长度、Multi-Turn Always-Score 防遗忘；
     - `HostExpertStore`（`pinned_cpu` 与 `disk_safetensors` 双模式）无损加载与释放；
     - `DualEmptinessTorchModel` 在合成 tiny Qwen3/Qwen2 模型上：**`keep=1.0` 与全量稠密前向 `max_abs_diff < 1e-5` 严格数学等价**、`keep=0.5` 物理权重字节严格下降、`alpha_l` 补偿验证、多轮 `>=64` token 满血流式 Prefill + KV 留白端到端闭环；
     - 本地 `Qwen/Qwen3-1.7B` 真实 HF `safetensors` 权重加载冒烟（验证冷启动加载、Dense Prefill、双虚室留白生成中文/英文正常且无报错）。
