---
id: conversation_collection_panel_and_pin_menu_integration_119
title: 实现独立对话收藏面板、Pin菜单收藏按钮与侧边栏隐藏联动
status: completed
priority: high
tags:
- frontend
- ui
- collections
session: conversation://0c71208d-30ee-42a4-a845-b12e787a22ed
---

# 实现独立对话收藏面板、Pin菜单收藏按钮与侧边栏隐藏联动

## 任务目标与背景
实现独立对话收藏面板、历史按钮右侧快捷图标、右键菜单 Collect 按钮（复用 Pin 与侧边栏隐藏联动）及自动/手动归档联动。

### 核心要求
1. **入口按钮与独立收集面板 (`web/collection_panel.js`, `web/history_view.js`, `web/main.js`)**：
   - 在 `web/history_view.js` 注入的 `#leviosa-history-button` 右侧放置一个小图标按钮（`#leviosa-collection-button`），点击直接打开/关闭独立的对话收藏面板（`#leviosa-collection-panel`）。
   - 面板单例挂载至 `document.body`（`position: fixed; z-index: 99997`，黑曜石高透毛玻璃样式，`-webkit-app-region: no-drag !important`），在 `web/main.js` 初始化。
   - 面板支持：搜索过滤、项目主题色圆点、显示当前收藏数、一键「+ 收藏当前会话」、一键「导入当前已 Pin 会话」、点击条目关闭面板并通过 4 级 SPA 路由（优先 `window.__TSR_ROUTER__.navigate`）跳转到对应会话、行内「移出收藏」按钮。
2. **复用 Pin 机制与上下文菜单注入**：
   - 在宿主菜单 `.agy-overlay[role="menu"]` 中紧邻 `[data-testid="conversation-pin-menu-item"]` 注入 `[data-testid="leviosa-conversation-collect-menu-item"]`（Collect / Uncollect）。
   - 通过 `aria-labelledby` 关联触发器与 `pointerdown`/`contextmenu` 捕获精准识别目标会话 UUID（严禁宽泛正则/选择器污染工具折叠框）。
   - 点击 Collect 时将 UUID 加入 `favorites`，若尚未 Pin（菜单项为 `Pin` 且行无 `data-pinned="true"`）则同步触发原生 `[data-testid="conversation-pin-menu-item"]` 点击将其收入 Pin（从常规列表移出）；若已 Pin 则仅加入收藏并关闭菜单。
3. **侧边栏隐藏与激活显隐联动**：
   - 注入精准 CSS：侧边栏行 `[data-testid="conversation-row-sidebar"][data-leviosa-collected="true"]` 默认隐藏（`display: none !important`），**除非**当前为选中/激活态（`[data-selected="true"]` 或从收藏面板激活当前打开的会话 `[data-leviosa-collection-active="true"]`），切换离开后自动恢复隐藏。
4. **手动归档自动移除收藏 & Pinned 快照同步 (`web/archive_hook.js`, `web/history_view.js`)**：
   - 保持手动归档原交互与弹窗逻辑不变；在 `web/archive_hook.js` 同时监听侧边栏归档按钮与上下文菜单 `[data-testid="conversation-archive-menu-item"]` / `[data-testid="conversation-delete-menu-item"]`，归档/删除时自动从收藏中移除对应 UUID（并让原生归档处理 Pin）。
   - 持续防抖同步 `[data-testid="conversation-row-sidebar"][data-pinned="true"]` 到 `conversation_collections_api` 的 `pinnedSnapshot`，并在自动/手动触发 `auto_lifecycle` 前强制同步一次。

### 知识库参考（可按需阅读）
- `~/.gemini/Projects/antigravity-leviosa/kb/dom-manipulation.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/settings-modal-viewport-slice.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/kb-trigger-silent-crash-and-clipping.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/dom_injection_loose_regex_and_scope_bleeding.md`

### 验收标准
- 前端模块无 Strict Mode 未声明变量错误，MutationObserver 持续监听不断开，Node/JSDOM 或浏览器纯逻辑单测通过；打包后通过 CDP 热重载/探针验证 DOM 与交互无异常。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：
  - 语法检查与隔离单测：`node --check` 全部通过，`node --test .../test_collection_panel_task_119.mjs` 5/5 通过；随后对 [collection_panel.js](file:///Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/collection_panel.js) 完成两轮交互与布局微调并均通过 `node --check`。
  - 实机 CDP 热重载与几何/点击稳定性验证（`debug_probe.js --reload` + `--eval`）：确认 `#leviosa-history-row`、`#leviosa-collection-button`、`#leviosa-collection-style` 注入成功；修复菜单 `innerHTML` 节点重绘吞点击问题后实测 `highlighted: true`、`afterHoverSpanSame: true`、`menuConnected: true`、`spanConnected: true`；收藏面板贴合左侧栏覆盖实测 `256 × 782 px`（`x=0, y=40`），用户已验收通过。
- **交付轨迹**：
  - 运行目录已合入 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/`（`web/collection_panel.js`、`web/history_view.js`、`web/archive_hook.js`、`web/main.js`）。
  - Git 仓库 `/Users/kael/Projects/antigravity-leviosa` 已同步提交（Commit `afaab9e` on `main`，本地待推送）。
