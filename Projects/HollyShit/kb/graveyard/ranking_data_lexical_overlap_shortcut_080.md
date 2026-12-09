---
title: 排序训练数据字面重叠偏差：正例比负例更像原句，等于在教字袋捷径 (#080 复盘补充)
description: 'Graveyard #080 supplement: the role-pooler training triples taught a
  bag-of-chars shortcut because positives overlapped the anchor MORE than negatives
  (human LCQMC/BQ/AFQMC: unigram cos pos 0.664 vs neg 0.556, neg>pos only 28.6%; LLM
  verified quads: 0.701 vs 0.666, 40.2%), while the #077 test set is the reverse (swaps
  share the full char bag; passive/double-negation/paraphrase differ in surface).
  Training rank loss hit 0.001-0.005 yet all arms failed #077 (T1a<=2/14, T2<=4/14,
  T3<=1/13, T4<=1/14). Rule: audit lexical overlap before using ranking data for compositional
  semantics; negatives must overlap at least as much as positives (PAWS-style), and
  check a zero-parameter char-bag baseline on the training data first.'
date: '2026-11-22'
---

# 排序训练数据的字面重叠偏差：正例比负例更像原句，等于在教字袋捷径 (#080 复盘补充)

## 背景
#080（`brain/c4922229-.../scratch/struct_pooler_verify_079/`）用 LCQMC/BQ/AFQMC 共锚点三元组（4800）+ Qwen2.5-7B 改写 / Gemma-3-4B 盲审三元组（564，来自 188 个锚句）训练角色池化器与放开 P1 顶 2 层。训练排序损失降到 0.001–0.005，但 #077 独立测试集全线失败（T1a ≤ 2/14、T2 ≤ 4/14、T3 ≤ 1/13、T4 ≤ 1/14），甚至差于零参数斜率矩。

## 根因（主代理事后量化）
按字 unigram 余弦量锚句与正/负例的字面重叠：
| 数据 | 锚~正例 | 锚~负例 | 负例重叠 > 正例的比例 |
|---|---|---|---|
| 真人三元组（4800） | 0.664 | 0.556 | 28.6% |
| LLM 盲审三元组（564） | 0.701 | 0.666 | 40.2% |

- 负例系统性地比正例更不像原句，所以“字越像越同义”这条字袋规则就能解掉大部分排序损失。
- #077 测试集恰好反过来：应分开的互换句与原句字袋完全相同，应贴近的被动/双重否定/改写句反而字面更远。模型学到的捷径与测试要求方向相反，故 T3 边际全部为负。
- 叠加：LCQMC/BQ/AFQMC 是问句复述数据，负例是“另一个问题”而非角色/极性反转；LLM 三元组仅 188 个锚句、语料种子多为单主体，负例以否定插入为主、双人物主宾互换稀少，双重否定正例仅约 20 条。

## 规则
1. 用于教组合语义的排序/对比数据，必须先做字面重叠审计：负例与锚句的字面重叠应 **不低于** 正例（理想为负例重叠更高，即 PAWS 式对抗设计），否则损失会被字袋捷径解掉。
2. 训练前用字 unigram/bigram 余弦作“零参数基线”在训练数据上算排序准确率；若基线已很高，该数据不能用来教角色/否定。
3. 训练损失快速归零而独立测试不动，先查数据捷径，再查架构。
