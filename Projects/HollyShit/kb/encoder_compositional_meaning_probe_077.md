---
title: '#077 冻结 P1 编码器组合语义零训练诊断：h_tokens 只有字袋与表层语序，没有角色/否定组合'
description: '#077 zero-training probe on frozen P1 v2 step_16000 (992-D complement,
  full 1024-D, 32-D sub, layer-0 emb control) with hand-checked independent minimal-pair
  triples (T1a passive vs swap, T1b ba vs SVO, T2 double vs single negation, T3 paraphrase
  vs swap, T4 swap+reword) and 16 role-drift sets. Mean pool / BERTScore behave like
  char bag (0/13 T3, 0/14 T4); slope moment behaves like surface layout (13/13 T3
  but no-context emb0 slope does even better on T1a 14/14; fails T1b 4/13, T4 at chance).
  Double negation fails everywhere (0-2/14; perp/mean/ctr: 不是不喜欢 vs 喜欢 0.585 < 不喜欢
  0.639). Role drift: role effect +0.001 (ns); apparent wins explained by 把 vs 被 lexical
  identity (+0.005, 13/16). Conclusion: better pooling cannot recover meaning; P1
  encoder never learned composition because all sentence-level losses act on mean
  pool. A real sentence-level semantic training signal is required.'
date: '2026-11-22'
---

# #077 冻结 P1 编码器组合语义零训练诊断

> 脚本与报告：`brain/6e45ffe9-30c2-4d54-88b7-3eefd7da8f9a/scratch/compositional_probe_077/`（`probe_077.py` / `testset_077.json` / `report_077.md` / `report_077.json`）。CPU 13.7s，零训练、零余弦目标，只看相对排序。

## 设置
- 编码器：`charencoder_pt_v2_step_16000`，空间 `perp`(992-D 补空间，`||W h_perp||max=6.2e-6`) / `full` / `sub`(32-D) / `emb0`(第 0 层无上下文对照)。
- 人工核对三元组（不含 #076 枢纽动词）：T1a 被动 vs 互换(14)、T1b 把↔SVO vs 互换(13)、T2 双重 vs 单重否定(14)、T3 换词改写 vs 互换(13)、T4 互换+改写 vs 互换(14)；校准：无关话题 12、同话题异命题 12；角色漂移 16 组。
- 读出：平均 / 斜率矩 / [平均,斜率] / BERTScore 式逐字对齐，各含原始与语料中心化。

## 结果（perp 空间，wins/n）
| 读出 | T1a | T1b | T2 | T3 | T4 |
|---|---|---|---|---|---|
| 平均 | 1/14 | 4/13 | 1/14 | 0/13 | 0/14 |
| 斜率矩 | 11/14 | 4/13 | 1/14 | 13/13 | 7/14 |
| BERTScore | 4~5/14 | 2/13 | 1/14 | 0/13 | 0/14 |
| emb0 斜率(无上下文) | 14/14 | 5/13 | 2/14 | 13/13 | 8/14 |
| 字二元词袋 | 11/14 | 10/13 | 0/14 | 1/13 | 0/14 |

## 结论
1. 平均 / BERTScore = 字袋；斜率矩 = 表层字序布局（无上下文的 emb0 斜率反而更好，T1a 的“胜利”是镜像伪影：被动句与原句斜率余弦 -0.30，低于无关句 +0.06）。
2. 双重否定全面失败：`不是不喜欢` 与 `喜欢` 0.585，低于 `不喜欢` 0.639，甚至低于同话题校准 0.783。
3. 角色漂移：角色效应 +0.001（不显著），表面上的胜率由“把/被两个字本身”解释（+0.005，13/16）。32-D sub 的 C1=1.00 来自二字邻居监督（右邻同为动词）。
4. **根因**：P1 v2 所有句级损失只作用于算术平均 `s_pool`，编码器从未被要求组合角色/否定。**换池化方式救不回来**；必须引入不经过平均、且需要组合语义的句级训练信号（语序敏感教师 / 人工标注同义与推理数据 / 生成式目标）。
5. 修正 #076 保留结论的解读：“h_tokens 含语序”仍成立，但属于表层位置信息，不是语义角色。
