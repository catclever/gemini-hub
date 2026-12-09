---
title: '#078 原生 LLM 与检索教师组合语义诊断：角色无人通过；双重否定老师会、P1 学生丢了'
description: '#078 zero-training probe with #077 test set on retrieval teachers (bge-large-zh-v1.5,
  gte-large-zh) and native causal LLM PromptEOL hidden states (Qwen2.5-0.5B, Qwen2.5-7B-Instruct,
  Qwen3-8B; Qwen2.5-7B base weights not cached). Roles: no model passes passive-equivalence
  (T1a best 6/14) or swap+reword (T4 best 8/14 ~ chance), so zero-shot PromptEOL LLM
  is NOT a usable role teacher. Double negation: retrieval teachers pass (bge 14/14,
  gte 13/14; unigram bag 0/14) while P1 v2 student fails (1/14) -> student lost a
  teacher capability (distillation gap via mean pooling / rare data), to be rechecked
  on actual z_god teachers (bge-m3, gte-Qwen2, xiaobu, youtu, conan). PromptEOL is
  unstable across templates/layers.'
date: '2026-11-22'
---

# #078 原生因果 LLM 老师组合语义诊断（PromptEOL vs 检索教师 vs P1 学生）

> 脚本/报告：`brain/6e45ffe9-30c2-4d54-88b7-3eefd7da8f9a/scratch/llm_teacher_probe_078/`（`probe_078.py`、`report_078.md/json`）。测试集同 #077，零训练，Mac MPS bf16，全程 438s。Qwen2.5-7B base 本机缓存只有 tokenizer/config 无权重，未测。

## 各模型最佳配置（同一小测试集上挑最优，偏乐观）
| 模型 | 配置 | T1a 被动 | T1b 把字 | T2 双重否定 | T3 改写 | T4 互换+改写 |
|---|---|---|---|---|---|---|
| 字二元词袋 | - | 11/14 | 10/13 | 0/14 | 1/13 | 0/14 |
| P1 v2 学生（#077 perp/mean） | - | 1/14 | 4/13 | 1/14 | 0/13 | 0/14 |
| bge-large-zh-v1.5 | cls | 0/14 | 3/13 | **14/14** | 0/13 | 0/14 |
| gte-large-zh | mean | 1/14 | 3/13 | **13/14** | 0/13 | 1/14 |
| Qwen2.5-0.5B | prompteol_zh L24 | 0/14 | 7/13 | 13/14 | 3/13 | 1/14 |
| Qwen2.5-7B-Instruct | prompteol_zh L28 ctr | 5/14 | 10/13 | 12/14 | 7/13 | 8/14 |
| Qwen3-8B | prompteol_meaning L27 | 6/14 | 11/13 | 4/14 | 8/13 | 8/14 |

## 结论
1. **角色（T1a 被动等价 / T4 互换+改写）没有任何模型通过**，包括 7-8B 原生 LLM 的提示隐状态（T1a 最高 6/14，T4 最高 8/14 ≈ 招硬币）。冻结隐状态的余弦几何主要反映字面/话题，模型“懂”角色不等于向量里可用余弦读出。→ “拿原生 LLM 当角色老师”这条路在零训练 PromptEOL 形式下不成立。
2. **双重否定：检索教师反而通过**（bge 14/14、gte 13/14，字袋基线 0/14，说明不是字面巧合）；但 **P1 学生 1/14**。即学生在否定组合上没有继承到老师已有的能力——这是蒸馏损失，不是老师缺陷。推测原因：学生句向量=算术平均，平均无法表达“不…不”抵消；且训练语料中双重否定句稀少，对蒸馏损失贡献极小。（注意：P1 的老师是 bge-m3/gte-Qwen2/xiaobu/youtu/conan，不是本次的 bge-large-zh/gte-large-zh，需在真实 z_god 上复核。）
3. PromptEOL 结果对提示模板与层极不稳定（Qwen3-8B：prompteol_zh L36 T2 12/14，prompteol_meaning L27 T2 4/14），不适合作稳定蒸馏目标。
