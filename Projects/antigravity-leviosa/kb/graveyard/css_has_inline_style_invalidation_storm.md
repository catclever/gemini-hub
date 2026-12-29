---
title: 宽泛 :has() 嵌套 [style*=] 子串选择器引发全文档 CSS 失效扫描风暴
description: 'background.js 中冗余选择器 #root div:has(> div[style*="container-type: size"]
  ...) 导致任意 textarea style.height 变动触发全文档失效扫描（单次 reflow 36-45ms），移除后提速约 169 倍。'
date: '2026-12-29'
domain: css-performance
---

# 防坑复盘：`#root div:has(> ... [style*="..."])` 引发全文档 CSS 失效扫描（单次 reflow 45ms）

## 故障现象
在权限确认卡片的 `<textarea data-testid="ask-question-writein">` 中打字（尤其是中文 IME 输入与自动撑高 `style="height: 20px;"`）时明显卡顿。

## CDP 实机消融根因（Port 9222）
起初怀疑是嵌套 `backdrop-filter: blur(8px/16px)` 或 `background-attachment: fixed` 导致 GPU 重绘瓶颈，但实机规则消融给出了反直觉的铁证：
- 全量 `user-custom-theme-combined`（38 条规则）：`5× style.height` reflow = **174.4 ms**（34.9 ms/次；同页另一轮 223.8 ms / 44.8 ms/次）
- 仅保留全部 17 条 `backdrop-filter` 规则：`5× reflow` = **1.1 ms**（0.22 ms/次）
- 仅保留单条选择器 `#root div:has(> div[style*="container-type: size"] button[data-testid^="settings-nav-item-"])`（哪怕规则体改成 `{ color: red; }`）：`5× reflow` = **144.5 ms**（28.9 ms/次）
- 仅保留其余 3 条设置弹窗选择器（`.leviosa-settings-dialog-card`、`#root [role="dialog"]:has(...)`、`#root div[style*="container-type: size"]:has(...)`）：`5× reflow` = **1.1–1.2 ms**

**底层机理**：当宽泛祖先选择器 `#root div:has(...)` 的关系参数内部包含 `[style*="..."]` 属性子串匹配时，页面内**任意**元素修改内联 `style`（如 `textarea` 撑高、滚动条、动画、光标）都会让 Chromium 无法静态排除匹配可能，被迫对 `#root` 下全部节点（~3,448 个）执行 `:has()` 失效扫描与全树 `RecalcStyle`。

## 修复方案
1. 从 `background.js`（TaiChi 在线版及 `antigravity-leviosa` 仓库版）中移除该冗余选择器——因为 `syncSettingsBackground()` 已直接给目标外层容器添加 `.leviosa-settings-dialog-card`。
2. 顺带在 `file_editor.js` 与 `kitty_companion.js` 的全局 `selectionchange` 监听入口增加 `TEXTAREA`/`INPUT` 与折叠选区短路，并合并取消重复排队的 `rAF`/`setTimeout`。
3. 回归验证：热重载后稳态 `reflow30xMs` 由 **1079 ms** 降至 **6.4 ms**（`0.213 ms/次`，约 **169×** 提速），聚焦 `ask-question-writein` 时 `selectionchange20xMs` 由 **8.7 ms** 降至 **0.3 ms**。

## 铁律规范
1. **严禁在宽泛 `:has(...)`（如 `#root div:has(...)`、`div:has(...)`）内部嵌套 `[style*="..."]` 子串选择器**：只要目标元素生命周期可被 JS 捕获，必须改为挂载语义 class（如 `.leviosa-settings-dialog-card`）直接匹配，避免全站每次 `style` 变更付出 30–45ms/次的失效代价。
2. **性能排查先做 CDP 规则消融再动视觉样式**：不要凭直觉先砍 `backdrop-filter` 或 `background-attachment: fixed`（且后者受 `split_pane_transition_fixed_bg_clipping.md` 约束），用 `sheet.disabled` + 子集克隆二分法可在 1 分钟内实锤真凶。
