---
title: Milestone 4（方向 2）：记忆空间动态虚室 — Apple Silicon MLX 动态 KV Cache 稀疏驱逐架构设计
date: '2026-12-25'
status: approved
task_id: dynamic_kv_cache_sparsity
target_models: Qwen/Qwen3-1.7B (smoke), Qwen/Qwen3-8B (primary 8K/16K/32K), google/gemma-4-E4B-it (RotatingKVCache fix + 4 global layers)
---

# Milestone 4（方向 2）：记忆空间动态虚室 (`kv_sparsity/`) 架构设计

## 1. 背景与核心目标
- **痛点**：在 8K–32K+ 长上下文场景（多轮长对话、长文档问答、代码库理解、Agent 工具循环）下，`Qwen3-8B`（36 层全 GQA，8 KV heads，`head_dim=128`，BF16）每 Token 消耗 `144 KB` KV Cache——`16K` 达 `2.25 GB`，`32K` 达 `4.50 GB`（已反超整个 4-bit Q4 模型权重 `4.29 GB`）。
- **《虚室生白》设计原则**：**零低比特 KV 量化凑数、100% 免训练（Training-Free）、100% 满血 Dense Prefill（严守墓地反模式 2）**，完全依靠注意力矩阵天然的幂律稀疏性，动态物理驱逐 `70%–85%` 零贡献历史 Token 的 KV 状态并真实释放 Apple Silicon UMA 统一内存（`mx.clear_cache()`）。
- **已通过 `kb_audit` 核查**：零违反 Delta Sparsity、Prefill 高比例剪枝、UMA 双份内存伪换入等所有墓地反模式；严格遵守 BOS 位置 0 注意力汇保护与 MLX `L ≤ 5` PLD 甜区约束。

## 2. 模块设计与核心不变量 (`kv_sparsity/`)

### 2.1 `kv_sparsity/cache.py` — `SparseKVCache` 与 `SafeRotatingKVCache`
1. **`SparseKVCache`（逻辑 RoPE 位置与物理存储长度严格解耦）**：
   - `self.rope_offset`（对外暴露为 `@property def offset(self) -> int`）：记录逻辑上已见过的总 Token 数，保证 `self.rope(queries/keys, offset=cache.offset)` 永远获得精确的绝对旋转位置编码。
   - `self._physical_len`：记录物理压缩后实际保存在 `keys/values` 中的 Token 数（`<= budget`）。
   - `update_and_fetch(keys, values)`：按 `step=256` 动态扩展物理槽位，将新到的 `N` 个 Token 写入 `[_physical_len : _physical_len + N]`，同步推进 `self.rope_offset += N` 与 `self._physical_len += N`，返回 `keys[..., :_physical_len, :], values[..., :_physical_len, :]`。
   - `make_mask(N, return_array=False, window_size=None)`：
     - `N == 1` 返回 `None`；
     - `N > 1` 且 `window_size is None` 且 `not return_array` 返回 `"causal"`（`mx.fast.scaled_dot_product_attention` 自动将 `N` 个 Query 对齐至 `keys` 末尾 `N` 位，天然支持**逐层异构物理长度 PyramidKV** 以及 **PLD 并行验证 `L=2..5`**！）；
     - 若需显式布尔掩码（`return_array=True` 或 `window_size is not None`），基于 `self._physical_len`（而非 `rope_offset`）构造因果掩码。
   - `evict(keep_indices)`：
     - `keep_indices` 形状为 `[B, H_kv, K_keep]`（支持 **Per-KV-Head 独立挑选**，且每个头内严格按升序时间顺序排列！）或 `[K_keep]`；
     - 使用 `mx.take_along_axis` 提取保留的 `keys` 和 `values`，强制 `mx.contiguous`（或 `+ 0`）分配独立紧凑新张量以彻底切断对原大缓冲区的引用，更新 `self._physical_len = K_keep`（**绝不修改 `self.rope_offset`!**）。
   - `trim(n)`（支持 PLD 投机回滚）：仅允许回滚最近追加的未驱逐尾部 `n` 个 token（`rope_offset -= n`, `_physical_len -= n`），与 `self_speculative/engine.py` 无缝对接。
   - `nbytes`：精确返回当前 `keys.nbytes + values.nbytes`。

2. **`SafeRotatingKVCache`（根治 Gemma-4 投机解码长文本泄漏）**：
   - 继承/替代 `mlx_lm.models.cache.RotatingKVCache`，为投机解码提供事务快照/安全回滚（`trim(n)` 时不仅回退 `_idx` 与 `offset`，还精确恢复被覆盖的环形槽位或保证未越界截断，避免在 `self_speculative/engine.py` 中退化为无限增长的普通 `KVCache`）。

### 2.2 `kv_sparsity/scoring.py` — 观察窗 GQA 逐头打分与金字塔预算分配（纯 NumPy + MLX 懒导入）
- **零 $O(L^2)$ 显存打分算法（SnapKV + PyramidKV + GQA Per-KV-Head）**：
  - 给定末尾观察窗 `Q_obs`（shape `[B, H_q, W_obs, D]`，如 `W_obs = 32` 或 `64`）与前缀键 `K_prefix`（shape `[B, H_kv, L_prefix, D]`，其中 `L_prefix = L_total - W_recent`）：
  - 若 `L_total <= budget_l`，直接跳过驱逐（`0` 开销）；
  - 将 `Q_obs` 按 GQA 分组 reshape 为 `[B, H_kv, n_rep, W_obs, D]`，逐组/分块计算 `scores = softmax(Q_obs @ K_prefix^T * scale, axis=-1)`（精确 `float32` 规约），在 `n_rep` 与 `W_obs` 维上聚合（mean/max）得到每 KV 头的 token 重要度 `[B, H_kv, L_prefix]`；
  - 对中间区段 `[sink_size : L_prefix]` 施加 **1D Avg/Max Pooling (`kernel_size = 5`, stride=1, same padding)**，防止多词专有名词（如 `"磷硫玻璃态电解质"`、`"光流盾"`）被切成孤立碎片；
  - **严格硬约束**：
    1. 永久钉死 **`[0 : sink_size]`（默认 `sink_size = 4`，保护 BOS 位置 0 注意力汇）**；
    2. 永久钉死 **`[L_total - recent_size : L_total]`（默认 `recent_size = 64..128`）**；
    3. 从 `[sink_size : L_total - recent_size]` 中为每个 KV 头独立选取 Top-`K_heavy`（`K_heavy = budget_l - sink_size - recent_size`）个位置，并**严格按原始升序重排**保证因果序与相对位置单调。
- **金字塔层间预算曲线（`compute_layer_budgets_np`）**：
  - 支持 `uniform`（均分基准）与 `pyramid`（浅层宽、深层窄，例如 `beta` 线性梯形分布：`L0` 保留 `~1.4×` 均值预算，深层逐步收窄至 `~0.6×` 均值预算，同时保证总 KV 显存预算严格等于 `num_layers * mean_budget` 且每层 `>= sink_size + recent_size + min_heavy`）。

### 2.3 `kv_sparsity/engine.py` — 非侵入式稀疏推理引擎（双运行模式）
- **非侵入封装 `SparseAttnWrapper`**：临时包装 Qwen3（及 Gemma-4 全局层）的 `self_attn`，在 `prefill / chunk / turn` 期间无侵入截获 `queries` 的末尾 `W_obs` 切片，完整执行原版 `mx.fast.scaled_dot_product_attention`（100% 满血 Dense），随后立即触发 `cache.evict(...)` 并释放旧缓冲；单 token Decode 阶段零额外打分开销。
- **Mode 1（`post_prefill` + 多轮每轮整理 `turn_evict`）**：
  - 单轮长文：整篇（或分块）满血 Prefill 后，基于问题所在的末尾 `W_obs` 精准留白并 `mx.clear_cache()`；
  - 多轮长对话：每轮新用户输入 Prefill 结束后（若物理长度超 `budget_l`），结合当前轮 `W_obs`（可选叠加历史 EMA 重要度防止早期轮次事实被冲淡）执行动态整理，确保 20–30 轮长对话 KV 显存恒定封顶。
- **Mode 2（`chunked_streaming` 分块流式读题边读边留白）**：
  - 将 `16K–32K` 超长输入按 `chunk_size`（如 `2048`）分块喂入，每块结束后若超过 `budget_l` 立即使用块尾 `W_obs` + 历史 EMA 累积重要度执行驱逐并 `mx.clear_cache()`，将 **Prefill 峰值 KV 显存（Peak KV VRAM）** 也同步压降 `75%–80%`。
- **与 `self_speculative` (PLD) 兼容性**：
  - `SparseKVCache` 完整实现 `offset` / `trim(n)` / `is_trimmable()` / `make_mask()` 接口，允许在 KV 压缩后的长上下文中继续叠加 `min_ngram=4, max_draft_tokens=4` 无损 PLD 加速。

### 2.4 `kv_sparsity/eval_long_context.py` — 严格长上下文评测套件
1. **Fictional Needle-in-a-Haystack (`8K / 16K / 32K`)**：复用 `structural_pruning/eval/fictional_icl.py` 的纯虚构多事实案例（中英双语，严防预训练先验作弊），将虚构报道埋入长文本干草堆（来自本地 `wikitext_test.txt` / 百科语料拼接）的 **`10% / 30% / 50% / 70% / 90%`** 五个深度，末尾提问，对比 Full KV vs Uniform Sparse KV vs PyramidKV（Mode 1 & Mode 2）在 `20% / 25%` 预算下的事实召回率、Exact Pass、KV MB、Peak/Active VRAM 与 Decode `tok/s`。
2. **多轮长对话压测（Multi-Turn Long Conversation, 16–24 轮）**：在前几轮植入虚构核心设定/多组事实，中间插入十余轮长文本干扰与问答使累计上下文冲至 `12K–24K` token，最后多轮追问早期虚构事实，逐轮记录 `Active VRAM / Peak VRAM / KV MB / Decode tok/s / Recall`。
3. **长上下文语言建模（Long-Context PPL）与 ABBA 配对内存/速度实测**：同进程 ABBA 消除 macOS GPU 热降频干扰，精确量化 `16K` / `32K` 下的真实显存回落（`mx.get_active_memory()`, `mx.get_peak_memory()`, `sum(c.nbytes)`）与 Decode 端到端加速比。

## 3. 分阶段实施与验收标准
1. **Phase 1（核心引擎 + 单测）**：实现 `kv_sparsity/{__init__,cache,scoring,engine,eval_long_context}.py` + `tests/test_kv_sparsity_core.py`（纯 CPU 数学与 RoPE/mask/evict/pyramid/SafeRotatingKVCache 边界单测）+ `tests/test_kv_sparsity_mlx.py`（Metal 真机集成测试，验证 `mx.get_active_memory()` 真实下降与数值正确性）。
2. **Phase 2（`Qwen3-1.7B` 冒烟 + Gemma-4 `RotatingKVCache` 泄漏修复）**：修复 `self_speculative/engine.py` `_make_speculative_cache`，在 `Gemma-4-E4B-it` 验证 32K 级长上下文不再泄漏且 PLD 仍 `0 FAIL`；在 `Qwen3-1.7B` 跑通 `8K/16K` 虚构大海捞针与多轮对话。
3. **Phase 3（`Qwen3-8B` 主战场 `8K / 16K / 32K` 完整实测报告）**：对比 Full KV vs PyramidKV（`20%` / `25%` 预算，Mode 1 vs Mode 2）在显存（KV MB & UMA Active/Peak GB）、虚构大海捞针召回、多轮长对话召回及 ABBA Decode 提速上的硬核实证，沉淀 `kb/dynamic_kv_cache_sparsity_findings.md`。
