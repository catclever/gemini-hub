---
id: fix_bugu_search_repulsion_and_keyword_sync_237
title: 修复触发 bugu 时搜索排斥挤走新卡及关键词同步断链导致候选列表不可见
status: active
priority: high
tags:
- bugfix
- omnibar
- bugu
- search
- keywords
session: conversation://236a5cd6-53dc-4ca7-922f-db50aa9ca654
---

# 修复触发 bugu 时搜索排斥挤走新卡及关键词同步断链导致候选列表不可见

## 任务目标与背景
修复新写卡片后触发 /bugu 时的两个联动交互 Bug：
1. 搜索排斥与命令态互斥：
   - 进入命令选择态 (`/`)、进入命令参数态 (`selectCommand`，含裸词 `bugu` + Space)、以及 `Cmd+Enter` 提交新卡时，无条件清除挂起的 `searchDebounceTimer` 并回滚未固化的 `searchSession`（将舞台无缝还原到 `stashedCards`，新卡回到前景）。
   - 输入精确裸命令触发词（如 `bugu`、`bsky`、`agora`）时抑制自由搜索触发（避免尚未按空格前舞台被排斥闪屏），同时保留未触发命令前的临时自由搜索预览（不固化）。
   - 修复 `stageDecay.ts` 中 `ensureCardStagedInViewport` Case 1 未检查 `isFadingOut` / 深景 `z` 的缺陷，确保选中卡片必拉回前景。
2. 新卡关键词异步同步断链与候选列表“提词中…”提示：
   - 保持 `RequireKeywords: true` 严格门禁（无关键词前不可选中触发 `/bugu`）。
   - 全链路修复关键词实时同步：前端监听后端 `keywords:extracted` 事件并同步合并至 `cards`、`memoryPool`、`localVaultPool` 及 `searchSession.stashedCards`；同步修复 `applyCardUpdate` 漏更 `stashedCards`；消除 watcher `EventFileCreated` vs `EventFileModified` 竞态导致漏发 `card:updated` 的死锁；`commandParamMode` 打开期间随 `cards`/`localVaultPool` 变化自动重新分区刷新候选列表。
   - 在 `CardCandidateDropdown`（及 `paramCandidateEngine`）中，对满足类型条件但尚无关键词的新卡（如刚创建正在异步提词的 thought/chat_log/book 卡）以置灰不可选态展示并附带“提词中…”提示徽标，提词完成后实时点亮可选。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
