---
id: tabula_amber_splendor_rules_core_032
title: 实现 Amber 桌游核与《璀璨宝石 Splendor》完整规则集
status: completed
priority: high
tags:
- tabula_amber
- amber
- splendor
- boardgame
session: conversation://d3fda150-e949-408b-82c9-fda29bb7e70a
---

# 实现 Amber 桌游核与《璀璨宝石 Splendor》完整规则集

## 任务目标与背景
在 `ruby_lab/tabula_amber` 中基于 Amber 1.0 反向链规则引擎（含 `Amber::Rules.clear!`、条件门控惰性依赖、`priority:` 分层短路与 `strict: true` 异常审计）实现通用桌游核及先导游戏《璀璨宝石 Splendor》(BGG ID `148228`) 完整规则集：
- 收录官方标准 Splendor 90 张发展卡（Level 1: 40 张, Level 2: 30 张, Level 3: 20 张）与 10 张贵族卡完整数据 (`data/games/148228/components.json`)。
- 不可变 `GameState`（支持 2-4 人开局配比：宝石 4/5/7、黄金 5、贵族 人数+1）与纯函数 `StateReducer`。
- 用 `Amber::Rules.register` 声明式实现 `:legal_actions`（拿 3 异色、银行>=4 拿 2 同色、买桌面/预留卡含宝石折扣与黄金百搭、预留卡含<3上限与给黄金、超 10 筹码归还）、`:action_validation`（非法动作返回 `Amber::Failure`）、`:eligible_nobles`、`:end_game_triggered`（>=15 声望触发终轮）、`:winner`（同分比已购发展卡数最少）。
- 验收：`Amber.check!` 零循环依赖；随机合法策略连续跑通 50 局完整 2-4 人 Splendor 对局，无死锁、无非法状态、算分 100% 合规。
- 依赖前置任务：`tabula_amber_scaffold_and_bgg_harvester`。参考知识库：`kb/amber_framework.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**（复用 PVE 远程 `dev` 代理实测结果）：
  - `cd /root/Projects/ruby_lab/tabula_amber && mise exec -- bundle exec ruby -Itest -Ilib test/splendor_rules_test.rb && mise exec -- bundle exec ruby -Itest -Ilib test/splendor_simulation_test.rb` → 全部通过，**0 failures, 0 errors, 0 skips**（含 50/50 局 2p/3p/4p 完整随机合法对局仿真：20x 2p + 15x 3p + 15x 4p，**187,695 assertions**，每回合校验筹码守恒、无负值、合法胜利条件与 `Amber.check!` 零循环依赖）。
  - 完整收录官方 Splendor 90 张发展卡（40/30/20）+ 10 张贵族卡 (`data/games/148228/components.json`)，实现不可变 `Core::GameState`、`Core::Action`、Amber 1.0 规则图谱（含非法动作 `Amber::Failure` 拒绝与 `audit_log`）及纯函数 `StateReducer` + Undo 快照。
- **交付与同步**：Mutagen (`ruby-lab`) 已双向同步至 Mac 本地 `/Users/kael/workbench/ruby_lab/tabula_amber`，主入口 `lib/tabula_amber.rb` 已挂载 `splendor` 与 `compiler` 模块。
