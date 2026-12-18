---
id: idle_observer_loop_fix_126
title: P0 斩断跨脚本 MutationObserver 永动机与全文档样式重写风暴
status: completed
priority: high
tags:
- performance
- battery
- p0
- frontend
session: conversation://d4d8265a-22cb-43e5-b22a-f62d8a9b6cf3
---

## 背景与根因
CDP V8 Profiler & MutationObserver 实测发现 Antigravity 空载时 Renderer 占用 104.8% CPU（累计 268m）与 GPU 13.3% CPU（累计 34m48s），根因是 `collection_panel.js:389` 无条件赋值 `badge.textContent` 触发每帧 `childList` 变更，形成跨脚本 MutationObserver 永动机死循环，并连带触发 `sidebar_project_filter.js:1244` 每帧重写 `<style>.textContent` + `getBoundingClientRect()` 强制全文档 RecalcStyle/Layout、`project_dots.js` 每帧写 6 次 `data-ag-dot-loading`、`kitty_companion.js` 穿透扫描 `<pre>`。

## 改造范围（仅修改执行目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/`）
1. `web/collection_panel.js`：
   - `updateCollectionButtonBadge()` 及 `renderPanelHeaderActions()` 内所有 `textContent` / `style.display` / `setAttribute` / `classList` 写入增加严格幂等判断（值不变则绝不写入）。
   - 保持 `MutationObserver` 持久化（绝不 `disconnect()`），但过滤仅来自自身注入节点（`#leviosa-collection-badge`、`#leviosa-collection-button`、`#leviosa-collection-panel`）的变更。
2. `web/sidebar_project_filter.js`：
   - `ensureStyles(doc)` 严格幂等（仅在样式表新建或内容变化时写入 `styleEl.textContent`，绝不每次 `syncAll()` 重写）。
   - `listContainer.style.setProperty(CSS_VAR_REFLOW_HEIGHT, ...)` 及 `listEl.style.*` 增加值比对保护。
   - `MutationObserver` 保持持久化但过滤无关 leviosa 注入节点/自身渲染节点的噪声，避免无实质侧栏变化时高频触发 `measureNativeLayoutMetrics()`（`getBoundingClientRect()`）。
3. `web/project_dots.js`：
   - `data-ag-dot-loading`、`style`、`textContent` 写入增加严格幂等保护（值未变则不调用 `setAttribute`/`removeAttribute`）。
   - `MutationObserver` 过滤自身注入圆点及无关纯文本节点（`#leviosa-collection-badge` 等）变更。
4. `web/kitty_companion.js`：
   - 修复 `isOwnInjectedNode(n)` 对 `Text` 节点（`nodeType === 3`）返回 `false` 的漏洞，基于 `parentElement` 判断或忽略非 Element 文本噪声，杜绝每帧误触发 `scanAndInjectCodeblockButtons()`。

## 约束与知识库指引
- 严格遵守 `IRON_RULES.md`（仅在 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity` 编写草稿并验证，严禁触碰 `antigravity-leviosa`）。
- 遵守 `~/.gemini/Projects/antigravity-leviosa/kb/dom-manipulation.md`（绝不断开持久 MutationObserver，ES Module strict mode 所有变量必须显式声明）。

## 验收标准
- 空载状态下 `collection_panel` / `sidebar_project_filter` / `project_dots` / `kitty_companion` 零自激 DOM 变更、零 `<style>` 重复重写。
- 编写并执行 Node 单元测试覆盖 4 个模块的幂等写入与自过滤逻辑，全部通过。

## 验证结论
### 1. 质量验证（单测 + 线上 CDP 实测）
- **语法与单元测试（复用 Dev 沙箱证据）**：
  - `node --check` 全部 4 个模块（`collection_panel`, `sidebar_project_filter`, `project_dots`, `kitty_companion`）4/4 通过。
  - `node /Users/kael/.gemini/antigravity/brain/9242e786-e376-4cc8-a0bc-6eafffa21bc0/scratch/test_task_126.mjs`：**8 passed, 0 failed**（覆盖 `updateCollectionButtonBadge` 幂等、`ensureStyles` 零重复重写、layout metrics 缓存、`WeakMap` 替代 `data-ag-dot-loading` DOM 抖动、`kitty_companion` `Text` 节点过滤）。
- **热重载后线上 CDP 实测（4 秒采样对比，Agent 运行中）**：
  - `Uncaught exceptions`：**0**；注入标志 `taichiInjected: true`, `mainInit: true`。
  - `document.body` DOM 变更：`1,094` → `4`（均为原生计时器跳动，注入脚本自身变更降为 **0**）。
  - `document.head` `<style>` 重写：`60` → **0**（-100%）。
  - `RecalcStyleDuration`：`3,605.7 ms` → **`9.4 ms`**（**-99.74%，降低 384 倍**）。
  - 注入脚本总 CPU 占比：`44.6%+` → **`0.0% (0.1 ms)`**；主线程 `(idle)`：`0.2%` → **`95.6%`**。
  - Renderer 进程 (`PID 45944`) CPU：`104.8%` → **`5.2%`**（含当前对话流式 UI；纯空载更低）。

### 2. 交付追踪
- 已由 `merger` 备份（`*.bak.js`）并合并至执行目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/`（4 个文件），已热重载生效。
- 待用户手动验收后，再同步回 Git 仓库 `/Users/kael/Projects/antigravity-leviosa` 并闭环。

### 3. 最终交付与推送记录
- **用户验收**：已确认通过。
- **Git 同步与推送**：已将 11 个干净源文件同步至 `/Users/kael/Projects/antigravity-leviosa`，提交 `f34de24`（`perf: eliminate idle MutationObserver loop, rAF thrashing, and unfocused polling drain`）并推送至 `origin/main`（`1863e27..f34de24`）。
- **知识库沉淀**：已记录至 `kb/graveyard/mutation_observer_perpetual_loop_and_style_thrashing.md`。
