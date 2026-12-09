---
id: diary_revert_to_calm_two_end_curl_preview_198
title: 回退羊皮卷样式至素雅两端向中心回卷预览版（#196）
status: completed
priority: low
tags:
- diary
- ui
- parchment
session: c1672485-6e37-4151-b40f-453866902a63
---

# 回退羊皮卷样式至素雅两端向中心回卷预览版（#196）

## 变更概述
将 DiaryCardBody.svelte 中第 197 号任务的四角深色包浆与单调渐变回退至第 196 号「素雅淡象牙白 + 两端向中心回卷」版本，方便用户重启服务后先预览该版本效果。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证**：`cd frontend && npm run check` 对 [DiaryCardBody.svelte](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/DiaryCardBody.svelte) 输出 `ZERO diagnostics`（0 错误、0 警告）。
- **交付状态**：[DiaryCardBody.svelte](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/DiaryCardBody.svelte#L376-L464) 已准确还原至 `#196`（`diary_calm_vellum_and_two_end_inward_curl`）版本的 `.scroll-sheet::after` 与 `.curl-lip` 样式（未本地执行 `wails build` / 未推送远端）。
