---
id: sidebar_project_filter_dropdown_and_list_121
title: 在侧边栏 Conversations 栏右侧增加按项目筛选下拉与原位列表
status: completed
priority: medium
tags:
- frontend
- sidebar
- filter
session: conversation://0c71208d-30ee-42a4-a845-b12e787a22ed
---

# 在侧边栏 Conversations 栏右侧增加按项目筛选下拉与原位列表

## 任务目标与背景
在左侧边栏 `Conversations` 标题栏右侧（`[data-testid="sidebar-add-project-button"]` 左侧）增加按项目筛选图标按钮、项目选择下拉浮层及无断层原位筛选列表（保持 `Pinned` 区不受筛选影响）。

### 核心要求
1. **入口与下拉菜单 (`web/sidebar_project_filter.js`, `web/main.js`)**：
   - 在 `[data-testid="sidebar-add-project-button"]` 所在的 `[data-testid="section-hover-reveal"]` 左侧（`.flex.items-center.justify-end` / `.flex.items-center.gap-1` 内）注入 `#leviosa-sidebar-project-filter-btn`。
   - 未筛选时保持轻量图标；选中项目后显示带项目主题色圆点的激活态胶囊 + 一键清除 `✕` 按钮。
   - 点击按钮在 `document.body` 上以 `position: fixed; z-index: 99999` 弹出黑曜石毛玻璃项目下拉浮层，列出「全部项目」「当前工作区项目」及各活跃项目（带 `fetchThemeColor` 真实主题色圆点与活跃会话计数），支持 `Esc` / 点击外部关闭。
2. **适配虚拟滚动的无断层原位列表**：
   - `Conversations` 下方原生列表为虚拟滚动容器（`div.w-full.relative` 内绝对定位行）。
   - 当选中具体项目时：通过 `conversation_history_api?action=list&filter=active&groupBy=project&nocache=1` 获取该项目全部活跃会话（过滤掉 `window.leviosaCollectionPanelApi?.getCollectedIdsSet?.()` 已收藏会话与当前侧边栏 `data-pinned="true"` 置顶会话）。
   - 给 `div.w-full.relative` 标记 `data-leviosa-project-filter-active="true"`（CSS 覆盖 `height: auto !important; min-height: 100% !important;` 消除 11515px 幽灵滚动条），仅隐藏非置顶的原生虚拟行包装节点（保持 `Pinned` 标题与置顶行完全不动），并在 `Conversations` 标题栏正下方计算精确 `padding-top` 原位渲染 `#leviosa-sidebar-filtered-list`。
   - 筛选列表每行展示项目色点、标题、运行中状态/相对时间、当前选中高亮，点击触发 4 级 SPA 路由跳转；悬停提供快捷收藏按钮（联动 `window.leviosaCollectionPanelApi?.collectConversation`）；监听 `leviosa:collection-changed` 自动刷新。
   - 切换回「全部项目」或点击 `✕` 时立即移除标记与筛选容器，0ms 恢复原生虚拟列表。

### 知识库参考（可按需阅读）
- `~/.gemini/Projects/antigravity-leviosa/kb/dom-manipulation.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/kb-trigger-silent-crash-and-clipping.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/dom_injection_loose_regex_and_scope_bleeding.md`

### 验收标准
- `node --check` 与隔离单测通过（覆盖按钮插入位置、项目过滤逻辑、排除已收藏与置顶会话、虚拟滚动容器标记/清理状态切换）；合入后通过 CDP 热重载验证实机 DOM 注入、下拉弹出与列表渲染无异常。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 同步交付轨迹
- 已合并运行验证并随 `#121`–`#125` 统一同步提交至 `antigravity-leviosa` `main`（Commit `1863e27`，已推送 `origin/main`：`731203d..1863e27`）。
