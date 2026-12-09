---
title: 反模式：纯 Teacher-Forced 因果 32-D AR-Flow 引发 z_god 后验坍缩与单字脱轨 (#092)
description: 'Pure teacher-forced Causal 32-D AR-Flow suffers z_god posterior collapse
  (train ce=0.0110, RT z_god drops 0.811->0.581) and single-char exposure-bias derailment
  (Train[:200] rollout 28.6%), losing to #091 bidirectional Flow by -14.4 pp BigramF1.
  Pair C+ dual-track micro-chunks with bidirectional 32-D Flow instead.'
date: '2026-12-07'
---

# 反模式：在 32-D 连续声带左脑中使用纯 Teacher-Forced 因果 AR-Flow 引发 `z_god` 后验坍缩与曝光偏差脱轨 (#092)

- **来源实验**: `#092` Phase 4 v3 C+ 50k 对照（`CausalBrocaFlowLeftBrainV3`，L4，`steps=10000`）。
- **实证故障**:
  - 教师强制训练 `loss_trans_ce` 降至 **`0.0110`**（>99.5% 拟合），但自由滚动评测在**训练集自身 `Train[:200]`** 上都暴跌至 `28.6%–29.5% CharAcc`，在 1,000 Unseen Val 上仅得 `22.9%–25.3% CharAcc / 0.257–0.296 BigramF1 / 0.581–0.619 RT z_god`，显著落后于 `#091` 双向并行 Flow `flat_zgod`（`32.3% CharAcc / 0.401 BigramF1 / 0.811 RT z_god`）。
- **物理根因**:
  1. **后验坍缩（Posterior Collapse）**：因果自回归模型只要靠前面 2–3 个真实前缀字就能把 50k 语料的逐字 `ce` 压到 `0.01`，模型因此大幅削弱对 `z_god` Cross-Attention 的依赖（`RT z_god` 从 `0.811` 跌到 `0.581`）。
  2. **曝光偏差级联脱轨（Exposure Bias）**：推理时只要第 0 字或任意一拍开头滑错 1 个字（如 `光步：` 代替 `答案：`），错误字符与错误 32-D 坐标回灌进因果自注意力，整句瞬间脱轨成无关幻觉。
- **红线禁令**:
  - **禁止**在 Left Brain 中使用纯 Teacher-Forced 逐字因果自回归替代双向并行 32-D Flow；
  - 正确路线是将 **C+ 双轨短意群（`<=20–24` 字每拍 + `z_god_macro`）** 嫁接到 **双向并行 32-D Flow（`#091` `parallel_1shot / wave_2plus1` 骨架）** 上，保持每个槽位直读 `z_god_chunk`、天然免疫单字脱轨。
