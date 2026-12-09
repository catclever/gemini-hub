---
title: 子句向量空间可预测性诊断 (#044)：HiPPO 字符槽空间中下一句条件均值≈全局均值
description: 'Diagnostic #044 on right_brain_stage1_step_14000 (v3): adjacent vs random
  clause whitened cos 0.046 vs 0.011 with no distance decay (d=1..8); constant z_mean
  gets physical cos(GT)=0.439; ridge/kNN barely beat train mean; right brain mu wht_cos
  0.128 vs mean 0.100. Conclusion: next-clause conditional mean in HiPPO char-slot
  space is close to the global mean, so regression/flow-to-mean produces char soup;
  plus a v3 load bug on non-persistent context_lookback.legendre_basis.'
date: '2026-11-08'
---

# 子句向量空间可预测性诊断 (#044)

> 数据：60k QA → #043 派生续写文档，抽 1500 篇（≥10 句，平均 14.9 句、13.5 字/句），按文档 80/20 划分；白化与槽位使用 `right_brain_stage1_step_14000` 的 `flow_matcher`。脚本：会话 scratch `diag_clause_predictability.py`。

## 1. 相邻句 vs 随机句（白化余弦 full / sem6 / slot-lex；文本字 Jaccard）
| 句对 | wht full | wht sem6 | slot-lex | 字 Jaccard | 二元组 Jaccard |
|---|---|---|---|---|---|
| 相邻 d=1 | 0.046 | 0.148 | 0.264 | 0.081 | 0.026 |
| 同文 d=8 | 0.047 | 0.139 | 0.261 | 0.083 | 0.038 |
| 跨文随机 | 0.011 | 0.043 | 0.189 | 0.019 | 0.001 |

- 同文档句子之间只共享**文档级词汇**，**不随距离衰减**：不存在“下一句特别像上一句”的局部连续性（文本层与向量层一致）。

## 2. 下一句预测（留出集，wht full / sem6 / 物理 cos）
| 预测器 | wht full | sem6 | phys cos |
|---|---|---|---|
| 常数 z_mean | 0 | 0 | **0.439** |
| 训练集白化均值 | 0.100 | 0.206 | 0.449 |
| 照抄上一句 | 0.045 | 0.147 | 0.231 |
| 岭回归 z_k (λ=1000) | 0.103 | 0.255 | 0.430 |
| kNN-10 后继均值 | 0.074 | 0.200 | 0.393 |
| **右脑 step14000 μ** | **0.128** | **0.295** | 0.437 |

- 评测日志中生成行的 `cos(GT)≈0.3–0.5` = 常数预测器水平，不代表学到内容；必须看白化 `wht_cos`。
- 右脑略优于线性/kNN（训练本身无 bug），但条件均值与全局均值几乎重合；上文长度 t=2→16 仅 0.111→0.155→0.110。

## 3. 结论（架构级）
- 在 HiPPO 逐位置字符编码空间中，**下一句的条件均值 ≈ 全局均值**。任何回归/流向均值的目标都会输出“高频字混合”，左脑解码为乱码（`它宜拥耐跌怎`）。
- 继续调 `ThoughtFlowMatcher` 的网络结构/损失权重无法解决开放续写；生成必须建模**多峰条件分布**（例如在语义规划层思考 + 字级自回归解码），或明确收缩到检索/拷贝定位。
- 注意事项：续写文档由 QA 材料派生（百科体，连贯性可能弱于叙事文本）；岭回归样本仅 16.7k 对、λ 取在网格上沿，线性上界证据偏弱，但与 224k 序列训练的右脑结论一致。

## 4. 附带发现的 v3 加载 Bug
- `MultiStreamRightBrain._upgrade_right_brain_state_dict` 遍历 `context_lookback.named_buffers()` 时包含 `persistent=False` 的 `legendre_basis`，而它不在任何 `state_dict` 中 → `KeyError: 'context_lookback.legendre_basis'`。
- 后果：`find_compatible_ckpt` 捕获异常后会把所有 v3 ckpt 判为不兼容并**静默从 step 0 重新开始**（`--continue` 失效）。修复：跳过 `context_lookback._non_persistent_buffers_set` 中的名字。
