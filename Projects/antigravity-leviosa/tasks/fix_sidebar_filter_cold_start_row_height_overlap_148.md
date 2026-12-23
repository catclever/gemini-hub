---
id: fix_sidebar_filter_cold_start_row_height_overlap_148
title: 修复侧边栏项目筛选冷启动行高测算锁死导致对话列表重叠 Bug
status: completed
completed_at: 2026-12-23 03:27:56.970000+00:00
priority: high
tags:
- bugfix
- sidebar
- leviosa
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 修复侧边栏项目筛选冷启动行高测算锁死导致对话列表重叠 Bug

## 任务目标与背景
修复 `web/sidebar_project_filter.js` 冷启动测高冻结与混高行重叠 Bug：`measureNativeLayoutMetrics()` 在页面重载初期若先测到无副标题行（`32.9px`）会将 `rowHeight` 永久锁定在 `32.9` 并按此步长计算 `style.translate`，导致 `48.9px` 对话行逐行上移 `-16px` 互相遮挡重叠。改为收集已挂载行实际高度 `rowHeightsById` 与 `domOrigYById`、优先使用 `>= 42px` 作为默认行高并避免在未水合态锁定 `cachedLayoutMetrics`，在 `computeEmbeddedReflowLayout()` 中按每行实际高度累加步长。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - `dev` 单测：`node --check web/sidebar_project_filter_task_148.js && node --test web/test_sidebar_project_filter_task_148.js` -> `7 passed, 0 failed, 0 skipped`。
   - 合并后静态校验：`node --check web/sidebar_project_filter.js` 退出码 `0`。
   - CDP 实机热重载校验：前 10 行对话（含混排的 `48px` 与无项目 `32px` 行）全部呈现 `gapToNext: 1`、`translate: ""`，彻底消除 `-15px` 行间重叠。
2. **交付与环境流向**：
   - 已合入 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/sidebar_project_filter.js`（备份 `web/sidebar_project_filter.bak.js`）。
