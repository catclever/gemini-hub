---
title: 下一句可预测性：S vs G(≈z_god) vs Z_clause (#056)
description: '#056 next-clause predictability (5000 chat_instruct docs, doc-level
  split, train-only whitening): S (masked mean-pool) vs G (head ≈ z_god) vs Z (Z_clause)
  vs Su (unmasked pool). Adjacent-vs-random AUC S 0.843 / G 0.797 / Z 0.586 / Su 0.789.
  Ridge (prev 4 concat) R2 over mean S +0.126 / G +0.142 / Z +0.010. 64-way cross-doc
  retrieval (InfoNCE k4cat) S 65.9% / G 59.2% / Z 20.7% / Su 61.6% (old right-brain
  h in Z: 33.7%). Self-retrieval under 1-char deletion: S/G 100%, Z 81%. Same-doc
  retrieval ~chance for all (confounded: context clauses in candidate set), AUC(d1
  vs same-doc d>=6) 0.55 -> S/G capture topic continuity, not discourse progression.
  Verdict: plan in S (better retrieval/AUC/effective dim than G, no out_proj needed);
  masking matters; R2 only 0.13 so right brain still needs generative sampling in
  S; ordering must come from Mamba state + s->Z_clause decoder.'
date: '2026-11-10'
---

# 下一句可预测性：S vs G(≈z_god) vs Z_clause (#056)

> 只分析未改代码。脚本：`brain/6ddb960a-.../scratch/`（build_docs / encode / analyze）。数据：语料前 11,633 行切出 5000 篇文档、51,556 个子句，**全部是 chat_instruct 单一领域**；按文档划分 3600/400/1000；白化只用训练集统计。
> 空间：S = 带掩码平均池化；G = 投影头输出（≈z_god）；Z = 当前 Z_clause 管线；Su = 不带掩码池化。

## 1. 相邻句 vs 随机句（白化余弦，留出集）
| 空间 | 随机 | d=1 | d=8 | AUC(d1 vs 随机) | AUC(d1 vs 同文 d≥6) |
|---|---|---|---|---|---|
| S | -0.001 | 0.191 | 0.159 | **0.843** | 0.551 |
| G | -0.001 | 0.210 | 0.176 | 0.797 | 0.544 |
| Z | 0.001 | 0.027 | 0.028 | 0.586 | 0.508 |
| Su | 0.000 | 0.170 | 0.145 | 0.789 | 0.538 |

## 2. 用上文预测下一句（白化 cos，括号内为相对训练均值的 R²）
| 空间 | 均值 | 复制上一句 | 岭回归（前 4 句拼接） | kNN-10 |
|---|---|---|---|---|
| S | 0.037 | 0.188 | 0.351 (+0.126) | 0.271 |
| G | 0.037 | 0.204 | **0.362 (+0.142)** | 0.283 |
| Z | 0.016 | 0.027 | 0.095 (+0.010) | 0.041 |
| Su | 0.034 | 0.166 | 0.329 (+0.113) | 0.243 |

## 3. 64 选 1 检索（6314 个留出查询，随机水平 1.6%）
| 空间 | InfoNCE 前 4 句 跨文档 top1 | 岭回归预测直接检索 | 自检索上限（删 1 字扰动） |
|---|---|---|---|
| S | **65.9%** | 50.9% | 100% |
| G | 59.2% | 40.7% | 100% |
| Z | 20.7% | 14.7% | **81.4%** |
| Su | 61.6% | 45.2% | 100% |
对照：#046 中旧右脑 Mamba 状态在 Z 空间是 33.7%。

- **同一文档内的候选**：所有空间都在随机水平附近或以下（S 约 4~6%，随机 9.2%）。但该指标受干扰：候选集包含了上文句本身（「复制上一句」得 0%，说明总是选中上一句），而预测值偏向上文，所以会低于随机。结论仍成立：**S/G 抓住的是话题，分不清同一话题内「下一步说什么」**。AUC(d1 vs 同文 d≥6) 只有 0.55 也印证了这一点。
- **有效维度**（白化参与比）：S 95.6、G 46.7、Z 295、Su 67。G 更集中、更低秩。

## 4. 定性
岭回归预测在训练集里的最近邻：S/G 都落在正确话题上（电影评分、Python 对比、食物浪费），但具体内容不对；Z 落在无关的数字列表、`print(...)` 等字形相似的句子上。

## 5. 结论
1. **下一句在 S/G 里明显比在 Z 里好预测**：R² 约 13 倍（0.126 vs 0.010），跨文档检索约 3 倍（65.9% vs 20.7%）。规划空间应从 Z_clause 换到 S。
2. **S 优于 G**：G 的回归 R² 略高（0.142 vs 0.126），但 S 的检索（65.9 vs 59.2）、相邻 AUC（0.843 vs 0.797）和有效维度都更好，且不需要 out_proj。推荐 S。
3. **掩码有实质影响**：S vs Su 检索 65.9 vs 61.6，AUC 0.843 vs 0.789。
4. **Z 对微小改动很脆弱**：删一个字自检索就从 100% 掉到 81%，而 S/G 仍是 100%。
5. **局限**：S 的可预测性主要来自话题连续，不是叙述推进；R² 只有 0.13，大部分下一句信息仍然无法用点估计预测，右脑仍需在 S 空间里做生成式采样；推进/顺序信息需要由 Mamba 的序列状态和 s→Z_clause 解码器（结合上下文）承担。数据只有 chat_instruct 一个领域。
