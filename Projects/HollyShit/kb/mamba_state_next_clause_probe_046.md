---
title: Mamba 状态 h_t 下一句对比探针 (#046)：规划层有效，瓶颈在落字
description: 'Probe #046: linear InfoNCE probe on frozen step14000 Mamba state h retrieves
  the true next clause among 64 at 33.7% cross-doc / 11.2% same-doc (chance 1.6%),
  vs 17.0% / 4.5% for a random-init right brain and 15.6% / 5.9% for previous-clause-only;
  mu carries nearly the same info (32.8%). Conclusion: planning layer learned real
  next-clause information; bottleneck is decoding h_t into characters, not planning.'
date: '2026-11-08'
---

# Mamba 状态 h_t 下一句对比探针 (#046)

> 冻结 `right_brain_stage1_step_14000`，只训练线性 InfoNCE 探针（W_q: d→256, W_c: 1024→256），在 64 个候选中识别真实下一句。数据：6000 篇 #043 派生续写文档，按文档 80/20；留出 15,339 对；QA 迁移组 3000 条。脚本：会话 scratch `probe_mamba_next_clause.py`。

| 查询特征 | 跨文档 top1 | 同文档 top1 | QA top1 |
|---|---|---|---|
| 随机 | 1.6% | 1.6% | 1.6% |
| **h (step14000)** | **33.7%** | **11.2%** | 17.4% |
| mu (先验, 白化) | 32.8% | 10.5% | 20.1% |
| 仅上一句 z_k | 15.6% | 5.9% | 6.8% |
| 上文均值 bag | 20.5% | 3.8% | 17.6% |
| 随机初始化右脑 h | 17.0% | 4.5% | 8.1% |

- 单流无 aux 时 h ≡ h0。
- h 的跨文档 top1 随上文长度：t=1–3 27.6% → t=4–7 35.0% → 之后持平（36%）。

## 结论
1. **规划层确实学到了东西**：训练后的 h 是随机初始化的 2 倍，同文档难题上是随机的 7 倍，并全面超过“上一句”与“上文均值”对照。尽管训练目标是回归字符坐标，Mamba 仍学到了超越话题的下一句信息。
2. **信息在 mu 里基本没丢**（探针 32.8% vs h 33.7%），但 mu 在字符槽空间里接近全局均值（#044）。信息只能被“排序”读出，无法被“重建”出来 → **瓶颈在落字（h_t → 具体字符），不在规划**。
3. 绝对水平仍偏弱：同文档 11.2%，大部分跨文档信号来自话题；上文收益在 ~5 句后饱和。更换为对比式训练目标可能进一步提升，尚未验证。
4. 对方向的含义：B（子句向量作规划 + 句内逐字生成）是必要项；给 Mamba 换对比目标是增强项而非前提。
