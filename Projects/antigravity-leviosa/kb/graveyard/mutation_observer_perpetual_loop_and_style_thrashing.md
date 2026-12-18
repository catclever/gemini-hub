---
title: 跨脚本 MutationObserver 永动机死循环与全文档样式重写风暴
description: 注入脚本无条件写 textContent 与 <style>.textContent 引发跨脚本 MutationObserver 永动机死循环及同步回流风暴，导致空载
  Renderer 105% CPU 与严重掉电的排查复盘与防坑铁律。
date: '2026-12-18'
---

# 防坑复盘：跨脚本 MutationObserver 永动机死循环与全文档 `<style>` 重写风暴

## 故障现象
Antigravity 空载（无任何 Agent 运行，仅开启窗口）时笔记本严重掉电：
- `Antigravity Helper (Renderer)` 长期占满单核 **104.8% CPU**（单次会话累计消耗 268 分钟），主线程空闲率仅 **0.2%**；
- `Antigravity Helper (gpu-process)` 持续占用 **13.3% CPU**（累计 34 分 48 秒），而后端 `language_server` 与 `NetworkService` 几乎完全休眠。

## 根因链路（CDP V8 Profiler + DOM Mutation 实锤）
1. **点火源（DOM `textContent` 同值赋值的隐蔽陷阱）**：
   - `web/collection_panel.js` 的 `updateCollectionButtonBadge()` 在持久 `MutationObserver({ childList: true, subtree: true })` -> `rAF` 回调中无条件执行 `badge.textContent = String(count)`。
   - **WHATWG DOM 规范陷阱**：即便旧值与新值完全相同（例如 `"6"` -> `"6"`），对 `textContent` 重新赋值在 Chromium 中依然会**删除旧 `Text` 节点并插入新 `Text` 节点**，每帧稳定发射一条 `childList` `MutationRecord`，立刻重新唤醒自己以及 `document.body` 上全部 14 个注入脚本的 `MutationObserver`，形成永久自激的 60–120 FPS 死循环。
2. **核弹放大器（`<style>.textContent` 重写 + 同步 `getBoundingClientRect`）**：
   - `web/sidebar_project_filter.js` 的 `syncAll()` 每次执行都调用 `ensureStyles(doc)` 无条件覆盖 `styleEl.textContent = ...`，导致 Chromium 将整页 3,000+ DOM 节点的样式缓存全部标脏（连带触发 `background.js` 大量 `:has(...)` 选择器重匹配）；
   - 紧接着 `measureNativeLayoutMetrics()` 调用 `child.getBoundingClientRect()`，迫使浏览器在主线程同步执行全文档 `RecalcStyle + Layout`（4 秒内 `RecalcStyleDuration` 高达 **3.61 秒**，占满单核 90%），并拖累全屏 `backdrop-filter: blur(12px)` 与 `background-attachment: fixed` 高频重合成导致 GPU 持续烧电。
3. **次生放大器**：
   - `web/project_dots.js` 用 DOM `dataset.agDotLoading` 记录加载态导致每帧 6 次属性变更；
   - `web/kitty_companion.js` 的 `isOwnInjectedNode(n)` 未处理 `nodeType === 3` 文本节点导致每帧穿透扫描全对话 `<pre>`；
   - `web/panel_inject.js` 与 `web/history_view.js` 打开面板时使用无条件递归 `requestAnimationFrame(layoutLoop)`；
   - Antigravity 原生启动带 `--disable-features=CalculateNativeWinOcclusion`，导致窗口被遮挡时 Chromium 不会自动挂起定时器，而多个脚本的高频 `setInterval`（600ms/1500ms）缺少失焦/隐藏暂停机制。

## 铁律规范（严禁重犯）
1. **所有由 `MutationObserver` / `rAF` 驱动的 DOM 与样式写入必须严格幂等**：写入 `textContent`、`setAttribute`、`removeAttribute`、`style.*`、`style.setProperty`、`classList` 前**必须先做值相等性比对**，未变绝不写入。
2. **`<style>` 标签内容禁止重复覆盖**：样式表仅在首次创建或内容指纹变化时写入一次 `styleEl.textContent`（配合 `dataset.leviosaCssApplied` 标记）。
3. **加载态/瞬态状态严禁写回 DOM 属性**：使用内存 `WeakMap` 维护元素级状态，避免触发属性/子树观察器震荡。
4. **保持持久 `MutationObserver` 但必须做噪声过滤**：绝不 `disconnect()`（防止 SPA 切页失效），但在回调入口过滤掉纯 `Text` 节点（`nodeType !== 1`）以及来自自身 `#leviosa-*` / `.ag-*` 注入节点的变更。
5. **禁止用无条件递归 `requestAnimationFrame` 轮询布局**：改用 `ResizeObserver` + `window.resize` + 单次合并 `rAF`，面板关闭即 `disconnect()`。
6. **兜底 `setInterval` 必须具备焦点/可见感知**：结合 `!document.hidden && document.hasFocus()` 与 `focus`/`blur`/`visibilitychange` 事件，失焦/后台暂停兜底轮询，重新聚焦时立即补偿同步；需要后台响应的能力（如自动审批）走 Redux `store.subscribe` 事件驱动。
