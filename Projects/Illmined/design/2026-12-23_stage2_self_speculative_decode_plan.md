---
title: Milestone 2 架构设计：Apple Silicon 4-bit 无损自投机解码（Self-Speculative Block-Skip Decoding）
date: '2026-12-23'
status: proposed
parent_task: stage2_4bit_dynamic_decode_009
target_hardware: Apple M2 Max (64 GB UMA, MLX >= 0.31.2)
target_models:
  - Qwen/Qwen3-8B (4-bit g64, 4.29 GB)
  - structural_pruning/outputs/pruned/qwen3_8b_ffn25_sens_v2_q4 (6.83B, 3.58 GB)
---

# Milestone 2 架构设计：Apple Silicon 4-bit 无损自投机解码

## 1. 背景与核心目标

Milestone 1 的 `Qwen3-8B` 严格实证确立了两条硬约束：
1. 纯 3-bit 量化（`Q3 g32/g64`）在 M2 Max 上因解包开销反而**慢于 Q4**（Decode `-5.7%` ~ `-0.6%`）；
2. 无恢复训练的离线物理剪枝（`FFN 25% sens v2`）虽可实现真实 ABBA Decode `+12.4%` / Prefill `+18.5%` 加速，但会损失约 `-9.4 pp` HellaSwag 与 `+8.5` PPL；激进 3D 联合剪枝会直接崩坏。

因此 Milestone 2 的核心定位是：**零精度损失（数学严格无损）、零额外模型权重、零额外 KV Cache 内存**的在线 Decode 加速引擎——基于 **细粒度块跳过自投机解码（Granular Attn/MLP Block-Skip Self-Speculative Decoding）**，优先攻克原版 `Qwen3-8B Q4 g64`，并天然兼容 Milestone 1 导出的异构瘦身 4-bit Checkpoint（实现“二级火箭叠加”）。

## 2. 墓地反模式规避（`kb_audit` 已通过）

| 历史反模式 / 禁区 | Milestone 2 规避设计 |
|---|---|
| 反模式 1：Decode 时序差分稀疏（Delta Sparsity 滚雪球乱码） | 严禁使用 $X_t - X_{t-1}$ 近似；Draft 每步基于绝对状态 $X_t$ 计算，且 Verify 阶段全层精确复核 |
| 反模式 2：Prefill 阶段裁剪导致 ICL 失忆 | Prefill（$L > 1$）100% 走原版完整 36 层前向，Prompt KV Cache 绝对精确 |
| 反模式 3：UMA 双份权重伪换入 | 原地复用同一份 4-bit 权重与同一份 `KVCache`（零 `draft_cache` 副本、零二次 Prefill） |
| 禁区 4：Training-Free 激进剪枝掉智商/复读 | 投机验证保证 Greedy 下与原版模型 **100% Bit-Identical**，Sampling 下严格服从目标分布（`0%` PPL / HellaSwag / ICL 损失） |

## 3. 核心机制与 Apple Silicon 物理分析

### 3.1 吞吐加速方程
设单步全层 Decode 耗时为 $T_1$，并行验证 $K+1$ 个 token 的相对耗时为 $\beta(K) = T_{\text{verify}}(K+1) / T_1$，单步草稿相对耗时为 $c_{\text{draft}} = T_{\text{draft}}(1) / T_1$，每轮平均产出有效 token 数为 $E[\text{tok}]$（$= E[\text{accepted}] + 1$）：
$$S = \frac{E[\text{tok}]}{K \cdot c_{\text{draft}} + \beta(K)}$$

在 M2 Max 上，$L=1$ 解码受限于 400 GB/s 显存带宽，而 $L \le 6 \sim 8$ 的并行验证处于带宽平台期（$\beta(K) \approx 1.05 \sim 1.20$）。要让 $S$ 显著大于 $1.0$，关键是**把 $c_{\text{draft}}$ 压到足够低的同时保住高接受率 $\alpha$**。

### 3.2 细粒度独立块跳过（MLP-First + Attn-Aware Skip Mask）
- 在 `Qwen3-8B` 单层中，**MLP（`gate/up/down`）占 78.3% 权重带宽（151M 参数）**，而 **Attention（`q/k/v/o`）仅占 21.7%（42M 参数）** 且承载长程上下文检索与位置路由。
- 因此不局限于“整层跳过”，而是支持逐层独立二进制掩码 `SkipSpec(skip_attn: list[bool], skip_mlp: list[bool])`：
  - 重点跳过中深层冗余 MLP（快速压低 $c_{\text{draft}}$ 至 `~0.35–0.45`），同时保留更多关键 Attention 块与浅/末层（保护 ICL/代码/推理的草稿接受率 $\alpha$）。

### 3.3 零额外内存的共享 KV Cache 事务回滚协议
每轮自投机循环仅操作唯一的 `target_cache`（36 层 `mlx_lm.models.cache.KVCache`）：
1. **事务起点**：`target_cache` 所有 36 层长度均为精确已确认前缀长度 $t$。
2. **Draft 阶段（$K$ 步，$L=1$）**：
   - 执行非跳过层；被跳过的 Attention 层不读写其 `KVCache`，活跃层直接 attend 到精确目标前缀 $0 \dots t-1$ 并追加临时草稿 KV；
   - **置信度早停门控（Confidence Gate）**：当某步草稿最高概率 $p_{\max} < \tau$ 时立即提前结束草稿（避免低置信度空转，直接把已产出的 $k < K$ 个草稿送入验证）。
3. **O(1) 临时回滚**：仅对本次草稿阶段执行了 Attention 的活跃层调用 `c.trim(k_actual)`（MLX 内仅修改整数 `offset`，零内存拷贝），使全部 36 层精确复位回长度 $t$。
4. **并行精确验证（1 步，$L = k_{\text{actual}} + 1$）**：
   - 全 36 层并行前向 `[y_t, d_1, ..., d_k]`，一次性写入全部 36 层的精确目标 KV 并获得精确 logits；
   - **Greedy (`temp=0`)**：逐位精确比对 `argmax(target_logits[i]) == d_{i+1}`；
   - **Sampling (`temp>0`)**：标准 Leviathan et al. 拒绝采样 $\min(1, p(x)/q(x))$ + 残差分布重采样 $\text{norm}(\max(0, p - q))$；
   - 接受 $a \in [0, k_{\text{actual}}]$ 个草稿 token + 第 $a+1$ 个目标修正/奖励 token（保证每轮严格推进 $\ge 1$ 个无损 token）。
5. **精确截断**：全部 36 层统一调用 `c.trim(k_actual - a)`，进入下一轮。

### 3.4 离线吞吐导向掩码优化器（SWIFT / 坐标贪心搜索）
- 不拍脑袋手填跳层配置：先在真机 Metal 上实测每层跳过 Attn / MLP 的边际耗时表与 $\beta(K)$ 曲线；
- 在混合校准集（代码 + 写作 + 推理 + 虚构 ICL）上使用**贪心敏感度初始化 + 坐标/演化搜索**，直接最大化真实端到端目标函数 $\hat{S} = E[\text{tok}] / (\bar{k} \cdot c_{\text{draft}} + \beta(\bar{k}))$，自动导出 `skip_mask.json`。

## 4. 模块布局（`self_speculative/`）

```text
self_speculative/
├── __init__.py
├── skip_spec.py          # 纯 Python：SkipSpec 配置、校验、JSON 序列化与吞吐公式（零 MLX 顶层依赖）
├── verifier.py           # 纯数学无损验证逻辑：Greedy 精确匹配 + Stochastic 拒绝采样 + KV 回滚计算
├── engine.py             # MLX 运行时引擎：Qwen3 细粒度块跳过前向、共享 KVCache 事务回滚、置信度早停
├── calibrator.py         # 离线硬件延迟画像 β(K)/c_draft + 吞吐最大化 SkipMask 坐标搜索
├── benchmark.py          # Bit-exact 正确性门禁 + 5-trial ABBA 配对测速 + 外部小草稿/二级火箭对照
└── cli.py                # 统一入口：probe / calibrate / benchmark / generate
tests/
├── test_self_spec_core.py        # 纯 CPU 单测：SkipSpec、无损验证器、拒绝采样分布统计检验、KV offset 事务
└── test_self_spec_mlx.py         # 真机 Metal 集成测试：Qwen3-1.7B 100% Bit-Identical 与 KVCache 零泄漏验证
```

## 5. 分步执行与 Go/No-Go 门禁计划

1. **Step 1 — 真机物理可行性探针（Physics Probe & Core Verifier）**：
   - 先落地纯数学核心（`skip_spec.py`、`verifier.py`）与最小 `engine.py`，在 `Qwen3-8B Q4` 真机实测：
     - 验证延迟曲线 $\beta(K)$（$K = 1, 2, 3, 4, 5, 6, 8$）；
     - MLP-only vs Full-Layer 跳过率（30%/40%/50%/60%）下的实测 $c_{\text{draft}}$ 与真实接受率 $\alpha$；
     - **Go/No-Go 门禁**：当场算出 M2 Max 上训练免费块跳过的真实理论与实测加速上限；若某子路径受限于接受率，立即结合实测数据决策是否引入 Prompt-Lookup N-gram 混合草稿或轻量外部小草稿对照。
2. **Step 2 — 共享 KV 事务引擎与置信度早停（`engine.py`）**：
   - 完成 `Qwen3` 完整无损自投机生成循环（同时支持原版 `Qwen3-8B Q4` 与 Milestone 1 异构瘦身 Checkpoint）、`Greedy Bit-Identical` 强制断言与 `Sampling` 无损拒绝采样。
3. **Step 3 — 离线延迟画像与掩码优化器（`calibrator.py`）**：
   - 实现跨任务（代码 / 写作 / 推理 / ICL）吞吐最大化坐标搜索，自动产出 `Qwen3-8B` 最优 `SkipSpec` 与最优置信度门限 $\tau$。
4. **Step 4 — 严格 ABBA 评测与四路横向对照（`benchmark.py`）**：
   - 统一 5-trial ABBA 协议同屏对比 4 组配置：
     1. Baseline：`Qwen3-8B Q4 g64`（`4.29 GB`，`1.00x`，无损）
     2. **Illmined Self-Speculative**：`Qwen3-8B Q4 + Block-Skip`（`4.29 GB / +0 GB`，100% 无损）
     3. Reference Ceiling：标准外部草稿 `Qwen3-1.7B Q4 → Qwen3-8B Q4`（`+0.9 GB`，100% 无损）
     4. Rocket 1+2 叠加：`Qwen3-8B FFN25% v2 (6.83B) + Block-Skip`（`3.58 GB`）
   - 分任务报告（Code / Writing / Reasoning / Fictional ICL）的真实 `tok/s`、平均接受长度 $\bar{a}$ 与 `100% Bit-Exact` 校验结果。
