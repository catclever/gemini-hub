---
id: fix_permission_writein_input_lag_170
title: 修复权限卡输入框打字/撑高卡顿（移除冗余 :has([style*=]) 选择器与 selectionchange 风暴）
status: completed
priority: high
tags:
- performance
- css
- cdp
- permission-card
session: conversation://0b49f95b-aa69-49e7-a1ec-599682bd9a25
---

## 问题根因
通过本地 CDP（Port 9222）对 `ask-question-writein` 权限卡输入框做实机消融与基准测试，定位到两处核心性能瓶颈：
1. **头号根因（占 99%+ 耗时）**：`background.js`（`user-custom-theme-combined`）第 103 行包含冗余选择器 `#root div:has(> div[style*="container-type: size"] button[data-testid^="settings-nav-item-"])`。将无锚点的 `#root div:has(...)` 与内联属性子串 `[style*="container-type: size"]` 结合，导致任意元素修改 `style`（如 `textarea` 打字撑高 `style="height: ..."`）都会触发 Chromium 对 `#root` 全子树（~3,448 节点）执行 `:has()` 样式失效扫描与重算，单次 reflow 高达 **36–44.8 ms**（即使把规则体换成 `{ color: red; }` 依然 28.9 ms/次）。`syncSettingsBackground()` 本已直接给该容器添加 `.leviosa-settings-dialog-card`，该选择器完全冗余。
2. **次要根因**：`file_editor.js` 与 `kitty_companion.js` 同时监听全局 `selectionchange`，未过滤 `TEXTAREA`/`INPUT` 与折叠选区，每次按键/中文 IME 组合态更新各排队 3 个回调（`rAF` + `40ms` + `120ms`）。

## 修改文件
- `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/background.js` (L101-L106)
- `/Users/kael/Projects/antigravity-leviosa/web/background.js` (L101-L106)
- `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/file_editor.js` (L2424-L2446)
- `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/kitty_companion.js` (L730-L752)

## 验证结论
1. **质量验证**：
   - `node --check` 校验 4 个修改文件全部通过（exit 0）。
   - CDP 实机消融与 `Page.reload` 热重载后回归压测：
     - 修改前（3,448 节点）：`reflow30xMs = 1079 ms`（**36.0 ms/次**），消融单条选择器后 `5x` 从 `223.8 ms` 降至 `1.3 ms`；`selectionchange20xMs = 8.7 ms`（每次排队 6 个异步 DOM 查询）。
     - 修改并重载后（1,664 节点，`hasKillerSelector: false`）：稳态 `reflow30xMs = 6.4 ms`（**0.213 ms/次**，约 **169×** 提速）；聚焦 `ask-question-writein` 时 `selectionchange20xMs = 0.3 ms`（约 **29×** 提速且不再排队异步查询）。
2. **交付痕迹**：
   - TaiChi 在线目录已生效并完成 `Page.reload` 刷新；
   - `antigravity-leviosa` 仓库 `web/background.js` 已同步移除该冗余选择器（尚未 git commit/push，且仓库其余 7 个分叉文件未动）。

## 推送记录（补充）
- Commit SHA: `63cda0e` (`e15b3b6..63cda0e main -> main`, `origin`: `https://github.com/catclever/antigravity-leviosa.git`)
- 提交内容：6 个文件（`web/background.js`, `web/file_editor.js`, `web/project_opener.js`, `web/topbar_color.js`, `worker/antigravity_file_api.js`, `worker/antigravity_kitty_api.js`），`245 insertions(+), 93 deletions(-)`。
- 备注：TaiChi 在线版的 `selectionchange` 短路改动（`file_editor.js` / `kitty_companion.js`）未强行覆盖仓库版，待后续与在线版历史差异统一合并时一并入库。
