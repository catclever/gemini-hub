---
title: 稀疏推理三大死胡同：Delta 误差爆炸、Prefill 失忆与 UMA 伪换入
description: 严禁在 Decode 使用时序差分稀疏（滚雪球乱码）、严禁在 Prefill 高比例裁剪 MLP（上下文失忆）、严禁在 UMA 内存内做伪显存换入换出。
date: '2026-11-11'
---

## 反模式 1：Decode 阶段采用时序残差稀疏 (Temporal Delta Sparsity)

1. **试图解决什么问题**：利用相邻生成步特征相似性，仅计算激活差值 $\Delta X = X_t - X_{t-1}$ 唤醒变化显著的神经元以节省算力。
2. **失败的方案是什么**：维护 `X-Cache` 并在自回归 Decode ($L=1$) 阶段执行 $Z_t = Z_{t-1} + \Delta Z$ 稀疏近似累加。
3. **为什么失败**：自回归生成是严格闭环系统，单步截断引入的微小数值误差会在 $Z_t = Z_{t-1} + \Delta Z$ 迭代中呈滚雪球式指数级放大，数步之内即导致输出彻底崩坏为乱码（如 `ir minimalispisco...`）。
4. **绝对不要做什么**：**严禁在自回归 Decode 阶段使用跨时间步累积残差（Delta Sparsity）近似 MLP 输出**；必须基于当前步绝对激活状态 $X_t$ 独立评估与计算。

---

## 反模式 2：Prefill 阶段执行高比例 MLP 稀疏

1. **试图解决什么问题**：在长 Prompt 阅读（Prefill）阶段同步裁剪 70% MLP 计算以加速首字延迟（TTFT）。
2. **失败的方案是什么**：对 Prefill 输入序列开启与 Decode 相同的 70% MLP 神经元丢弃。
3. **为什么失败**：高比例裁剪 MLP 会彻底破坏模型的 In-Context Learning（上下文新知识编码）能力，新概念无法写入 KV Cache，导致“重度失忆症”（模型仅凭预训练先验胡编乱造，遇到虚构科幻文本立即露馅）。
4. **绝对不要做什么**：**严禁在 Prefill 阶段对 MLP 施加高比例稀疏裁剪**；Prefill 必须保持 100% Dense 计算。

---

## 反模式 3：在 Apple Silicon UMA 架构上做主存/显存动态换入换出或可逆低比特双份驻留

1. **试图解决什么问题**：模仿独立显卡架构将全量 FP16 权重驻留 RAM，仅将活跃的 40% 神经元换入 VRAM（或保留 INT2 + 原版 FP16 在内存中动态反量化恢复）。
2. **失败的方案是什么**：在 Apple Silicon (M1–M4) MLX 环境下设计 RAM↔VRAM 动态权重 Swapping 池。
3. **为什么失败**：Apple Silicon 为统一物理内存架构（UMA），CPU RAM 与 GPU VRAM 共享同一物理内存池。在内存中额外驻留后备全量权重不仅无法腾出任何物理内存给 KV Cache，反而白白增加内存拷贝与调度开销。
4. **绝对不要做什么**：**严禁在 Apple Silicon UMA 内存池内设计“RAM 驻留 + VRAM 换入”的双份内存结构**（除非配合物理切片直接释放未激活权重，或在独立 PCIe GPU / NVMe 直读架构上实施）。
