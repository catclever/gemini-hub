---
id: alchemy_v2_1_metadata_refresh_010
title: Alchemy v2.1 架构修订落盘（IRON_RULES / kb / docs / 任务卡全量刷新）
status: completed
priority: high
tags:
- docs
- architecture
- v2.1
session: f0cb5440-c89b-443e-a922-480d7509bf7f
---

# Alchemy v2.1 架构修订落盘（IRON_RULES / kb / docs / 任务卡全量刷新）

## 变更概述
按公主确认的终版方案（Tier-A/Tier-B 语料隔离 + rel_jepa SubspaceBank 2+ΔK+门控 + 移出关键路径）全量刷新项目元数据。

## 变更清单
- `IRON_RULES.md`：新增 Corpus Tier Rule、Soft Clamp Rule、rel_jepa SubspaceBank Rule、Activation Streaming Rule、Logic KL 提问例外、v2.1 路线图、裁判解耦、Ops gitignore 检查。
- `kb/alchemy_dual_track_architecture.md`：经 kb_record 升级为 v2.1；新增 graveyard `rejected_designs_v2_review.md`（三个否决反模式）。
- `docs/alchemy_v2_blueprint.md`：顶部 v2.1 修订框；`docs/cartridge_v2_optimization_spec.md` §1.3 钳制公式修订警告；`docs/alchemy_v2_design_review.md` 决策项标记已定。
- 任务：#003/#004/#005 正文替换为 v2.1 实施要点与验收清单；新建 #008 Step 0.5 预检、#009 Tier-A 语料管线。

## 验证结论
- 质量验证：`grep` 确认 IRON_RULES 第 11/18/26/27 行含新规则；kb 卡含 4 处 v2.1、蓝图含修订框；kb_record 与 update_task_content / create_task 均返回成功（#008、#009 已分配）。
- 交付追踪：仅元数据目录变更，未触及 magician 源码仓库；调研子代理已回收。

## 验证结论
- [x] 核心逻辑已实现并通过验证
