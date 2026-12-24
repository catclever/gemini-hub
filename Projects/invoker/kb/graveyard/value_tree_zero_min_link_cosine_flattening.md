---
title: ValueTree 硬编码 min_link_cosine=0.0 强行拍平价值树 (#049)
description: value_tree.py 硬编码 min_link_cosine=0.0 剪断质心凝聚并将 143 条样本拍平为 29 碎片、强封兜底
  trunk_0；须按余弦断崖建林（ValueForest，#049）。
date: '2026-12-24'
---

## 试图解决什么问题
在 `Slot 3` 自组织价值树构建阶段，将大量原著分歧样本无监督凝聚为层次化态度节点。

## 失败的方案是什么
早期 `orrery/value_tree.py`（`#029/#047`）硬编码 `min_link_cosine=0.0` 剪断质心凝聚，并将 `merge_cosine=0.22` 一刀拍平。

## 为什么失败
`143` 条分歧样本（345 句《小王子》`L20`）被强制拍平为 `29` 个孤立碎片；因无人自然满足树干门槛，代码只能靠兜底分支 `if "trunk" not in node_kinds: node_kinds[0] = "trunk"` 强封一个仅有 `12` 条样本的 `trunk_0` 并套上 `trunk_gentle_cap=0.40` 自我削弱，同时失去祖先正交去冗余能力导致 `Solo rep4=0.0453`、`hard_sep s3=1.0 rep4=0.0734`。

## 绝对不要做什么
- 严禁在价值树凝聚算法中硬编码 `min_link_cosine=0.0` 人工剪枝或强封兜底 `trunk_0`；
- 应使用 `orrery/value_forest.py` 按质心合并轨迹余弦断崖切割，自然长出平衡独立根树（`4` 棵树 `53/47/22/21`、`16` 节点、`Depth 2`、`0` 未聚类孤儿）+ 祖先正交残差（`anc_cos <= 4e-9`，`Solo rep4=0.0184`、`Cohab s3=1.0 rep4=0.0146`）。

> 来源卡片：`slot3_multitree_deep_value_forest_findings.md`（`#049`）
