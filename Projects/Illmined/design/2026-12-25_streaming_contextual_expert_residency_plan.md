---
title: Milestone 4（方向 1）：权重空间动态虚室 — 流式满血读题与 64 对齐 4-bit 微专家按需驻留架构设计
date: '2026-12-25'
status: approved
task_id: streaming_contextual_expert_residency_018
target_models: Qwen/Qwen3-1.7B (smoke), Qwen/Qwen3-8B (primary Peak/Resident VRAM, ICL, Open-Gen, Multi-Turn Topic Drift, Dual-Emptiness Synergy with kv_sparsity + PLD)
---

# Milestone 4（方向 1）：权重空间动态虚室 (`streaming_expert/`) 架构设计

## 1. 背景与核心目标
- **痛点**：方向 2（`kv_sparsity/`）已解决长上下文动态 KV 显存（`32K` 直降 `3.59 GB / -80%`），但短上下文与超大模型（`70B–120B+`）的显存硬天花板在于**静态权重（其中 FFN 占 `66%–81%`）**。旧版 `contextual_sparsity/` 必须先加载 100% 全模型跑完 Prefill 才切片（Peak VRAM 节省 `0%` 且破坏原模型无法换话题）；静态剪枝（Milestone 1）则因对所有任务永久处死同一批通道，仅省 `16%` 显存就掉 `9.4 pp` HellaSwag。
- **《虚室生白》终极解法**：将 `contextual_sparsity/`（按当前上下文激活物理裁留）与 `clustered_moe/`（离线神经元均衡聚类微专家 + 质心路由）合体，并引入 **64 通道原生 4-bit 对齐磁盘微专家分片 + macOS `F_NOCACHE` 流式按层读题**：
  - **免训练（Training-Free）、零额外低比特量化凑数**；
  - **100% 满血 Dense Prefill**（严守墓地反模式 2，保住 Fictional ICL）；
  - **Peak VRAM 与 Resident VRAM 同步物理下降 `30%–38%`**（`Qwen3-8B Q4` 从 `4.29 GB` 压至 `~2.67–2.95 GB`，**冷启动至推理全程 Peak 永不触及全模型水位**，且严守墓地反模式 3：UMA 内存中绝不保留双份后备权重！）；
  - **多轮跨话题热唤醒**：同话题 `0` 磁盘 I/O 原生高速解码；跨话题漂移时仅由 `<10 MB` 质心路由器按字节偏移 `os.pread` 热补入新唤醒的微专家并驱逐最冷专家。

## 2. 模块设计与核心不变量 (`streaming_expert/`)

### 2.1 `streaming_expert/clustering.py` — 64 对齐微专家离线均衡聚类与层间留白曲线（纯 NumPy）
- **64 对齐铁律**：MLX `nn.QuantizedLinear(bits=4, group_size=64)` 对 `down_proj`（shape `[D, I]`）沿 `I` 维每 64 通道打包为 1 组 `(weight, scales, biases)`。所有微专家宽度 `expert_width = I // E` 必须满足 `expert_width % 64 == 0`（默认：`Qwen3-1.7B` `I=6144 -> E=48 × 128`；`Qwen3-8B` `I=12288 -> E=64 × 192` 或 `E=96 × 128`）。
- **数学等价通道置换**：对每层生成长度 `I` 的双射置换 `perm`，按同一 `perm` 重排 `gate_proj` 行、`up_proj` 行与 `down_proj` 列，**保证全量微专家组合与原版 FFN 在数值上 100% 等价**。
- **均衡聚类算法 (`cluster_ffn_neurons_np`)**：支持：
  - `"weight_cosine"`（默认，零校准耗时快）：对归一化 `gate_proj`（或 `[gate_norm, up_norm]` 拼接特征）执行球面 Balanced K-Means / 贪心容量均衡分配，把方向高度相似的神经元聚入同一微专家，同时计算每个微专家的 L2 归一化质心向量 `centroids[E, D]`（FP16 落盘用于运行期漂移检测）；
  - `"coactivation"`（可选）：基于少量校准激活矩阵执行共激活均衡聚类；
  - `"norm"`：按 L2 范数均衡分桶（兼容旧版 `clustered_moe` 对照）。
- **任务自适应逐层保留曲线 (`compute_layer_keep_counts_np`)**：
  - 保护前 `protect_first` 层（默认 `Qwen3-8B`: `4` 层 `L00–L03`，`Qwen3-1.7B`: `3` 层 `L00–L02`）与末 `protect_last` 层（默认 `1` 层 `L_{N-1}`）常驻 100% 满血 FFN；
  - 对中间可流式层支持 `"uniform"` 与 `"progressive"`（浅中层略宽、中深层更稀疏，贴合 Qwen3 实证敏感度曲线），精确控制总保留微专家数满足目标 `keep_ratio`。

### 2.2 `streaming_expert/store.py` — 原生 4-bit 紧凑二进制微专家分片存储 (`F_NOCACHE` + `os.pread`)
- **目录布局 (`<export_dir>/`)**：
  - `manifest.json`：记录 `base_model`、`num_layers`、`hidden_size`、`intermediate_size`、`bits=4`、`group_size=64`、`protected_layers`、`streaming_layers`、`num_experts`、`expert_width`、每层二进制文件路径与每个微专家的精确 `(byte_offset, byte_len)` 及 9 个张量的 `(dtype_tag, shape, rel_offset, nbytes)` 布局；
  - `base_resident.safetensors`：仅包含 `embed_tokens`、`lm_head`、`norm`、全层 `self_attn` + `layernorm`、受保护边界层的完整 Q4 MLP，以及所有流式层的轻量 FP16 路由元数据（`router_centroids [E, D]` 与预计算 `down_col_norm_sq [E, W_e]`，总计 `<10 MB`）；
  - `experts/layer_{idx:02d}.bin`：将该层所有 `E` 个已量化 4-bit 微专家顺序紧凑写入（`bfloat16` 张量按 `view(mx.uint16)` 零损读写，`uint32` 直接读写，零外部 `ml_dtypes` 依赖！）。
- **零页缓存污染读取 (`ExpertShardReader`)**：
  - 打开文件描述符时在 macOS 上设置 `fcntl.fcntl(fd, F_NOCACHE, 1)`（`F_NOCACHE = 48`），杜绝 macOS Unified Buffer Cache 在内存中暗中缓存数 GB 分片文件；
  - 提供 `read_full_layer(layer_idx)`（单次顺序 `os.pread` 读整层 `~80 MB`，用于流式满血 Prefill）与 `read_experts(layer_idx, expert_ids)`（按精确字节偏移 `os.pread` 仅读取指定冷专家 `~1.3–2.5 MB/个`，用于多轮跨话题热唤醒），并累计精确 I/O 字节数与毫秒耗时。

### 2.3 `streaming_expert/exporter.py` — 一键离线分片导出器
- CLI：`HF_HUB_OFFLINE=1 .venv/bin/python -m streaming_expert.exporter --model Qwen/Qwen3-8B --output streaming_expert/outputs/stores/qwen3_8b_e64_q4 ...`
- 逐层完成聚类置换、原生 MLX 4-bit g64 量化、计算质心与 `down_col_norm_sq`、落盘 `layer_{idx:02d}.bin` 并及时释放原层 BF16 权重，最后写出 `base_resident.safetensors`、`manifest.json` 并复制 `config.json` 与 tokenizer 文件，使导出目录完全自包含、可直接冷启动加载。

### 2.4 `streaming_expert/engine.py` — 流式满血读题 + 紧凑稠密解码 + 跨话题热唤醒引擎
- **`ResidentSparseMLP`（原生 4-bit 紧凑稠密子网）**：
  - 由当前驻留的 `K` 个微专家沿通道维原生拼接构成单个标准 `nn.QuantizedLinear(bits=4, group_size=64)` 三件套（`gate_proj`, `up_proj`, `down_proj`），Decode 阶段零额外路由/掩码开销，直接享受小矩阵稠密 GEMM 原生提速；
  - 记录 `resident_expert_ids: list[int]` 与每个驻留专家的 `resident_scores: np.ndarray`（用于多轮冷热驱逐）。
- **`StreamingExpertModel`（绝不一次性加载全模型！）**：
  - `load(export_dir)` 仅构建模型骨架 + 加载 `base_resident.safetensors`（`Qwen3-8B` 冷启动活跃显存仅 **`~1.77 GB`**！）。
  - **Phase 1 — 流式满血读题 (`streaming_prefill`)**：
    - 逐层执行：对流式层 `l`，单次 `os.pread` 读取该层全量 4-bit FFN 临时缓冲（`~80 MB`）→ 计算 **100% 满血 Dense Prefill** 隐状态 `h_l` 并写入标准 `KVCache`（或 `kv_sparsity.SparseKVCache`！）→ 在同一趟前向中计算每微专家精确输出贡献得分：
      $$\text{score}_e = \sum_{j \in e} \left(\frac{\sum_t w_t \cdot a_{t,j}^2}{\sum_t w_t}\right) \cdot \|W_{\text{down}}[:, j]\|_2^2$$
      其中 `w_t` 包含 **BOS pos-0 保护权重 (`bos_weight = 4.0`) + 正文 `1.0` + 末尾问题观察窗加权 (`tail_weight = 3.0`)** → 立即选出 Top-`K_l` 活跃微专家拼装为紧凑 `ResidentSparseMLP` 挂入该层 → **`del` 全层临时缓冲 + `mx.clear_cache()` 后再进入第 `l+1` 层！**
    - 严守墓地反模式 3（Prefill `logits` 陷阱）：末层仅保留 `mx.contiguous(logits[:, -1:, :])` 并立刻释放全序列 `logits`！
  - **Phase 2 — 紧凑稠密答题 (`generate`)**：
    - 直接在物理瘦身后的 `ResidentSparseMLP` 上执行常规自回归 Decode（兼容 `kv_sparsity/` 双虚室叠加与 `self_speculative/` PLD `L <= 5`！）。
  - **Phase 3 — 多轮跨话题热唤醒 (`update_turn_and_hot_swap`)**：
    - 新一轮输入 Prefill 时，逐层先用常驻 FP16 质心路由器计算全部 `E` 个微专家的新轮响应度（`router_scores = mean_t(relu(h_mid @ centroids^T))` 或 `max_t`）；
    - 若休眠微专家的新轮得分超过当前驻留最冷专家的 `(1 + drift_threshold)` 倍（最多每层替换 `max_swap_frac` 个专家），仅通过 `os.pread` 读取这几个冷专家的精确字节区间，与保留的热专家重新拼接为紧凑 `ResidentSparseMLP` 并 `mx.clear_cache()`；同话题下触发 `0` 次磁盘读取！

### 2.5 `streaming_expert/eval_streaming.py` — 严格五维 + 显存 + 多轮热唤醒评测套件
1. **冷启动显存与物理 RSS 实测**：精确对比全量 Q4 基线 vs 流式按需驻留（`keep_ratio = 0.50 / 0.40`）的冷启动、Prefill 峰值（Peak UMA & Peak RSS）与 Decode 常驻显存（Active UMA）。
2. **Fictional ICL 盲测门禁（3 Dev + 3 Holdout，44 个纯虚构事实）** + **6 题 Open-Gen 防复读检查（含 Q81–Q83 写作与 Q101–Q103 推理）**。
3. **多轮跨话题漂移热唤醒压测**：中文虚构科幻 → 英文虚构考古 → 代码/推理三连切话题，记录每轮热替换比例、SSD I/O 毫秒开销、显存封顶水位与事实召回。
4. **ABBA 配对 Decode 测速 + 流式 I/O 耗时拆解 + 与 `kv_sparsity` 双虚室联合验证**。

## 3. 分阶段实施与验收标准
1. **Phase 1（核心代码 + CPU 单测）**：实现 `streaming_expert/{__init__,clustering,store,exporter,engine,eval_streaming}.py` + `tests/test_streaming_expert_{core,mlx}.py`，CPU 单测 100% 通过。
2. **Phase 2（`Qwen3-1.7B` 冒烟验证）**：导出 `qwen3_1_7b_e48_q4` 分片库，真机验证冷启动 Peak/Resident UMA 实降、Dense Prefill 数值等价、Fictional ICL 与跨话题热唤醒。
3. **Phase 3（`Qwen3-8B` 主战场全套实测）**：导出 `qwen3_8b_e64_q4`，真机实测 `4.29 GB → ~2.7–3.0 GB` 真峰值与常驻显存压降、44 事实 Fictional ICL、6 题 Open-Gen、多轮跨话题热唤醒、ABBA Decode 速度与 `streaming_expert + kv_sparsity` 双虚室联动，沉淀 `kb/streaming_contextual_expert_residency_findings.md`。
