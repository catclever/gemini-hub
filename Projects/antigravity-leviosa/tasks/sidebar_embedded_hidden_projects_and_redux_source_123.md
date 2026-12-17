---
id: sidebar_embedded_hidden_projects_and_redux_source_123
title: 实现侧边栏隐藏项目原位折叠展开与 Redux 云端项目适配
status: completed
priority: high
tags:
- frontend
- sidebar
- collections
session: conversation://0c71208d-30ee-42a4-a845-b12e787a22ed
---

# 实现侧边栏隐藏项目原位折叠展开与 Redux 云端项目适配

## 任务目标与背景
升级 `web/sidebar_project_filter.js`：接入 Redux `trajectorySummaries` + `sidebarProjects` 数据源（完整覆盖 `catclever/LoopForge` 等云端/远端项目），在筛选框增加项目隐藏/取消隐藏开关，并在原生 `Conversations` 列表中嵌入隐藏项目的首位置折叠摘要行与原位展开交互。

### 核心要求
1. **Redux + 后端双源数据整合**：优先读取宿主 Redux `trajectorySummaries.indexes.sidebar` / `pinned` / `archived`、`summaries`、`externalSummaries` 及 `sidebarProjects.projects` 按 `lastModifiedTime DESC` 构建完整侧边栏时间线，本地 `conversation_history_api` 作为兜底与状态补充，完整识别云端项目。
2. **筛选下拉框隐藏开关**：每个项目行右侧增加眼睛开关按钮（`stopPropagation()` 避免误触发单项目筛选），已隐藏项目保留在下拉框中并标记状态，支持双向切换；状态实时同步到 `localStorage` 与 `conversation_collections_api`（`toggle_hidden_project`）。
3. **原生列表内嵌折叠与原位展开**：
   - 无隐藏项目且未单项目筛选时，100% 保持原生虚拟列表不动。
   - 存在隐藏项目（非单项目筛选态）时：保留 `Pinned` 与 `Conversations` 标题栏完全原生，隐藏虚拟行包装节点但不销毁 React DOM，在标题栏下方原位渲染 `#leviosa-sidebar-embedded-list`：
     - 非隐藏项目按原时间顺序正常展示（带项目色点、相对时间、运行态、高亮、点击 SPA 跳转、悬停收藏/归档按钮）；
     - 隐藏项目在其**第一条对话出现的位置**嵌入一条可折叠项目摘要行（色点、文件夹图标、项目名、活跃数、展开箭头及右侧「取消隐藏」按钮）；
     - 点击项目摘要行直接在原位展开该项目全部活跃对话（样式同筛选列表，不破坏周围其他项目列表），再点收起；点击「取消隐藏」立即恢复显示。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 同步交付轨迹
- 已合并运行验证并随 `#121`–`#125` 统一同步提交至 `antigravity-leviosa` `main`（Commit `1863e27`，已推送 `origin/main`：`731203d..1863e27`）。
