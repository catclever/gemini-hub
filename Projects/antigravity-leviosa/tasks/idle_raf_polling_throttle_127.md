---
id: idle_raf_polling_throttle_127
title: P0/P1 消除面板 rAF 空转与后台定时器失焦降频改造
status: completed
priority: high
tags:
- performance
- battery
- p0
- p1
- frontend
session: conversation://d4d8265a-22cb-43e5-b22a-f62d8a9b6cf3
---

## 背景与根因
除跨脚本 MutationObserver 永动机外，全库审计发现：
1. `panel_inject.js:586-590` 与 `history_view.js:664-668` 在面板开启期间无条件以 60–120 FPS 递归运行 `requestAnimationFrame(layoutLoop)`，每帧触发 `getBoundingClientRect()` 与内联样式重写。
2. Antigravity 原生禁用 `CalculateNativeWinOcclusion`，导致窗口被遮挡或失焦时 Chromium 不自动降频，而 `project_permissions.js`（600ms / 60s）、`topbar_color.js`（1500ms）、`project_opener.js`（1500ms）持续高频唤醒 CPU 与磁盘/RPC。
3. `background.js:702-731` 的同步 `MutationObserver` 未快速过滤非 Element 与自身 leviosa 节点。

## 改造范围（仅修改执行目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/`）
1. `web/panel_inject.js`：
   - 将打开面板时的无条件 60-120fps `requestAnimationFrame(layoutLoop)` 替换为事件驱动（`ResizeObserver` 监听侧栏/主容器/右侧栏 + `window.resize` + 面板关闭时 disconnect），且 `style.{top,left,width,height}` 仅在几何值实际变化时写入。
   - 保留 12 月 14 日新增的项目切换栏功能，不破坏任何既有交互与样式。
2. `web/history_view.js`：
   - 将打开视图时的无条件 60-120fps `requestAnimationFrame(layoutLoop)` 替换为 `ResizeObserver` + `window.resize` + 幂等样式写入，关闭视图时 disconnect。
3. `web/project_permissions.js`：
   - 保留 Redux `store.subscribe` 与持久 `MutationObserver` 以确保 Agent 运行时自动审批零延迟。
   - 600ms 兜底 `setInterval` 改为焦点/可见感知：聚焦时降频至 3000ms，失焦或 `document.hidden` 时暂停 UI 轮询（`focus`/`visibilitychange` 立刻同步一次）。
   - 60s 的 `loadAllProjectsFromWorker()` + `GetMcpServerStates` 轮询改为聚焦时 180s、失焦/`document.hidden` 时暂停，窗口重新聚焦（带 30s 节流）或打开权限弹窗时即时刷新。
   - `MutationObserver` 过滤纯文本与自身注入节点噪声。
4. `web/topbar_color.js` & `web/project_opener.js`：
   - 严格保留持久 `MutationObserver` 与 `isVarMissing` 校验（遵守 `kb/graveyard/spa-css-variables-loss.md`），补充 `popstate`/`focus`/`visibilitychange` 即时同步。
   - 过滤无关文本与自身注入节点变更。
   - 将 1500ms 兜底 `setInterval` 改为聚焦时 5000ms，失焦或 `document.hidden` 时暂停，切回聚焦立即同步。
5. `web/background.js`：
   - 绝不修改视觉毛玻璃 CSS 与 `split_pane_transition_fixed_bg_clipping.md` / `settings-modal-viewport-slice.md` 逻辑；仅优化 `:702-731` 的两个 `MutationObserver`，快速跳过非 Element 节点和自身 `#leviosa-*` 节点。

## 约束与知识库指引
- 严格遵守 `IRON_RULES.md`（仅在 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity` 编写草稿并验证，严禁触碰 `antigravity-leviosa`）。
- 参考 `~/.gemini/Projects/antigravity-leviosa/kb/dom-manipulation.md`、`kb/graveyard/spa-css-variables-loss.md`、`kb/split_pane_transition_fixed_bg_clipping.md`、`kb/settings-modal-viewport-slice.md`。

## 验收标准
- PM 面板与历史视图打开静置时零持续 `rAF` 空转；窗口失焦/后台时无高频 `setInterval` 唤醒；SPA 路由切换顶栏主题色与设置弹窗切片行为零回退。
- 编写并执行 Node 单元测试验证上述 6 个模块的语法、ResizeObserver 替换、失焦降频与幂等保护，全部通过。

## 验证结论
### 1. 质量验证（单测 + 线上 CDP 实测）
- **语法与单元测试（复用 Dev 沙箱证据）**：
  - `node --check` 全部 6 个模块（`panel_inject`, `history_view`, `project_permissions`, `topbar_color`, `project_opener`, `background`）6/6 通过。
  - `node /Users/kael/.gemini/antigravity/brain/69dd6dea-688b-4346-b7a1-190cca4e38a4/scratch/test_task_127.mjs`：**9 passed, 0 failed**（覆盖 `panel_inject` / `history_view` 移除无限 `layoutLoop` 改用 `ResizeObserver` + 幂等样式、`project_permissions` / `topbar_color` / `project_opener` 失焦与隐藏时 0 轮询定时器 + 聚焦/路由切回立即同步 + Redux 后台自动审批保留、`background.js` 1–692 行毛玻璃与分栏规则字节级保留 + Observer 噪声跳过）。
- **热重载后线上 CDP 实测（与 #126 联合生效，4 秒采样）**：
  - `Uncaught exceptions`：**0**。
  - `TaskDuration`：`4,749.3 ms` → **`199.7 ms`**（-95.8%）；`ScriptDuration`：`312.0 ms` → **`13.2 ms`**（其中全部注入脚本合计 **`0.1 ms`**）。
  - `LayoutCount`：`101` → **`4`**（-96.0%）；主线程 `(idle)`：`0.2%` → **`95.6%`**。

### 2. 交付追踪
- 已由 `merger` 备份（`*.bak.js`）并合并至执行目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/`（6 个文件），已热重载生效。
- 待用户手动验收后，再统一与 12 月 14 日既有差异一并同步回 Git 仓库 `/Users/kael/Projects/antigravity-leviosa` 并闭环。

### 3. 最终交付与推送记录
- **用户验收**：已确认通过。
- **Git 同步与推送**：已将 11 个干净源文件同步至 `/Users/kael/Projects/antigravity-leviosa`，提交 `f34de24`（`perf: eliminate idle MutationObserver loop, rAF thrashing, and unfocused polling drain`）并推送至 `origin/main`（`1863e27..f34de24`）。
- **知识库沉淀**：已记录至 `kb/graveyard/mutation_observer_perpetual_loop_and_style_thrashing.md`。
