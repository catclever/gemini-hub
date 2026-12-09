---
title: 端侧非对称动态稀疏架构与任务自适应规律
description: 端侧非对称动态稀疏核心架构、四条实验支线、任务自适应稀疏曲线规律与虚构文本评测规范。
date: '2026-11-11'
---

## 1. 读写分离非对称稀疏架构 (Asymmetric Prefill-Decode)

针对 Apple Silicon 统一内存架构（UMA）端侧推理，模型内部存在显著的“认知分工”规律：

- **Prefill 阶段（读题）必须保持 100% Dense**：保证上下文新概念、长程逻辑无损编码至 KV Cache。
- **Decode 阶段（答题）启用免训练动态稀疏 / 剪枝**：每步 $L=1$ 自回归生成时按需跳过 60%–70% 低贡献连接，大幅降低 UMA 内存读取带宽与发热。

## 2. 四条已实现的稀疏与加速路线

1. **2D 分块动态绝对稀疏 + Metal 内核 (`dynamic_sparsity/`)**：
   - 基于离线激活协方差重排权重列（`weight_clustering/`），按 `64x64` 分块计算免训练门控热力图 `Impact = W_norm * X_norm`。
   - Decode ($L=1$) 阶段通过自定义融合 Metal 内核（含线程组 64 元素并行 Bitonic Sort）直接在寄存器级跳过休眠块。
2. **1D 结构化行列聚类稀疏 (`dynamic_sparsity_1d/`)**：
   - 使用 `Balanced KMeans`（`cluster_size=64`）对加权激活 `X * W_col_norm` 离线聚类重排。
   - 实测 1D 列稀疏（`DynamicColumnSparseLinear`）在 HellaSwag 上准确率（45%）优于 2D 分块（42%）与 1D 行稀疏（36%）。
3. **上下文感知物理切片剪枝 (`contextual_sparsity/`)**：
   - 在 Dense Prefill 期间由 `ProfileMLPWrapper` 统计当前 Prompt 的神经元激活均值 `|silu(gate) * up|`。
   - 进入 Decode 前通过 `prune_mlp_layer` 对第 10–25 层 `gate/up/down_proj` 执行物理张量切片并调用 `mx.clear_cache()` 释放统一内存，直接复用原生 Dense GEMM 获得加速。
4. **粗粒度专家聚类路由 MacMoE (`clustered_moe/`)**：
   - 将第 10–25 层稠密 MLP 按 `gate_proj` L2 范数离线切分为 8 个均衡专家，提取专家质心免训练构造序列级 Top-K 路由器（`MacMoE`），规避逐 Token 掩码开销。

## 3. 任务自适应稀疏曲线规律 (Task-Dependent Sparsity Curves)

不存在全局单一最优的层间稀疏率曲线，稀疏分配策略高度依赖下游任务形态：

- **判别与常识分类任务（如 HellaSwag）-> 倒 U 型曲线（Inverted U-Shape）**：
  - 保护底层特征提取与顶层词表投影（10% 稀疏率），重度压缩中间层（最高 70% 稀疏率）。HellaSwag 实测准确率达 47%（线性递增曲线仅 34%）。
- **长文自回归生成任务（如 MT-Bench Writing）-> 线性递增或正 U 型曲线**：
  - 必须重点保护底层与**中间层（Middle Layers）**的语义规划能力，仅对高层渐进施加稀疏。若重度裁剪中层会导致自回归累积误差崩溃，退化为复读机循环。

## 4. In-Context Learning 评测铁律

验证稀疏模型的阅读理解或上下文编码能力时，**严禁使用现实通用百科知识**（模型会利用预训练先验参数“作弊”掩盖 KV Cache 编码受损），**必须采用纯虚构文本（如虚构科幻设定/虚构专有名词报道）**进行盲测。
