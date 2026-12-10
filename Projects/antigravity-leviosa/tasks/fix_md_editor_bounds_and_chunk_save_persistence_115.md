---
id: fix_md_editor_bounds_and_chunk_save_persistence_115
title: 修复 Markdown 编辑器打开尺寸异常与分块保存未落盘的 Bug
status: completed
priority: high
tags:
- bugfix
- file_editor
- markdown
- worker
session: conversation://661bb096-4060-4e62-91f9-f1c576521907
---

## 根因定位
1. **Markdown 打开编辑器大小不正确**（`web/file_editor.js`）：
   - `detectPanelAndFilePath` 在探测右侧预览面板时调用 `extractPathFromElementOrChildren(headerCandidate)`，而该函数会直接读取全局 `window.location.search`（`?tab=artifact__file://...`）与向上穿透 React Fiber，导致任意内层 Markdown 区块（如段落/滚动内容层）被误判为 `panel`，其 `firstElementChild` 被误判为 `header`。
   - `syncBounds()` 在 `width >= 560` 时未对 `top`/`height` 做视口裁切，遇到超高滚动容器或矮小内层块会出现顶部/底部越界或高度异常；`findWorkspaceRootContainer` 命中标准容器类名时也漏掉了 `rect.left >= 200` 守卫。
2. **保存前端生效但磁盘未落盘**（`worker/antigravity_file_api.js` + `web/file_editor.js`）：
   - 大于约 2.25KB（`b64.length >= 3000`，常见 `.md` 文件）走 `write_chunk` 分块上传，且前端每块都带 `&nocache=1`。
   - TaiChi 收到 `nocache=1` 会清空 `require.cache` 重载模块，而 `CHUNK_SESSIONS` 定义为模块局部变量（非 `globalThis`），导致每块收到时 `session.received` 永远是 `1 < total`，`writeFileAtomically` 永远不会触发，接口返回 `{ success: true, done: false }`。
   - 前端 `writeFileToBackend` 未校验 `finalRes.done === true`，直接把 `done: false` 当作保存成功并更新了 DOM，造成“前端生效、磁盘未变、重开还原”的假象；此外后端未拒绝相对路径写入，存在误写进 TaiChi `process.cwd()` 的风险。

## 修复内容
1. `worker/antigravity_file_api.js` & `worker/antigravity_kitty_api.js`：将 `CHUNK_SESSIONS` 及清理定时器守卫挂载至 `globalThis`（`__leviosaFileChunkSessions` / `__leviosaKittyChunkSessions`），免疫 `nocache=1` 重载丢状态；在 `antigravity_file_api.js` 的 `write`/`write_chunk` 中强制校验输入路径为绝对路径。
2. `web/file_editor.js`：
   - `writeFileToBackend` 仅首块带 `nocache=1`，并严格校验 `finalRes.done === true` 才视为落盘成功。
   - `extractPathFromElementOrChildren` 支持 `{ allowGlobalUrl, allowFiberAncestor }` 开关；`detectPanelAndFilePath` 探测 header 时关闭全局/祖先穿透并校验 header 合理高度（`<= 96px`），无 DOM 路径时通过 Branch 4 将 URL/Fiber 路径绑定到最外层贴合视口的右侧面板容器。
   - `syncBounds()` 增加 `top`/`left`/`width`/`height` 视口边界裁切与过矮高度自动撑满保护；`findWorkspaceRootContainer` 补充 `rect.left >= 200 && rect.height >= 200` 守卫。
3. 同步三份文件至 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/`。

## 验证结论
- 质量验证：Node 回归测试通过（`ALL CHUNK RELOAD & RELATIVE PATH GUARD TESTS PASSED (chunks=4)`），模拟每块 `write_chunk` 均清空 `require.cache` 重载模块，4 块 `.md` 内容完整落盘且 `done === true`，相对路径写盘被明确拒绝；三份文件语法检查通过。
- 交付状态：已完成 `/Users/kael/Projects/antigravity-leviosa` 与 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity` 双端同步（`diff -q` 零差异），尚未 commit/push 至远端仓库。
