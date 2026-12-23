---
id: gemini_share_note_distill_frontend_236
title: 实现 OmniBar :note 双路径录入与 NoteCardBody 源链接回跳
status: completed
priority: high
tags:
- frontend
- webcapture
- note
session: conversation://e6fbcc67-6293-413a-b45b-48412749ee26
---

## 需求目标
完成前端 OmniBar `:note <URL>` 双路径交互（保留单一 `🌐 解析` 展开微调 + 单链接 `⌘+↵` 一键直存）及 Note 卡片聚焦态顶部 `source_url` 原对话回跳入口。

## 依赖前置
- 依赖后端任务 `gemini_share_note_distill_backend` 提供的 `ParseURLAsNote`、`CaptureURLAsNote` 绑定及 `URLParseResult.tags` 字段。

## 技术方案与落点
1. **`frontend/src/lib/webcapture.ts` (+ `webcapture.test.ts`)**:
   - 扩展 `ParsedURLPayload`（增加 `tags?: string[]`、`synthesized?: boolean`）；
   - 更新 `applyParsedURLToInput`：在 `:note ` 模式下（或 `parsed.type === 'note'`）保留 `# <Title>` + 提炼正文，并合理附带 `#tag`（以便提交 `CaptureNoteWithSource` 或直接预览 tags）；
   - 新增纯函数 `extractSingleNoteURL(noteContent: string): string | null`，当 `:note ` 后的内容仅包含单个 HTTP/HTTPS URL 时返回该 URL（用于 `⌘+↵` 一键直存），否则返回 `null`。
2. **`frontend/src/components/OmniBar.svelte` & `frontend/src/App.svelte`**:
   - **悬停气泡保持克制**：仅保留单一 `🌐 解析` 按钮，**不新增**次级 `📝 存为笔记` 按钮；
   - **路径 A（`:note ` + 点击 `🌐 解析`）**：当 `isNoteFormat` 为 true 时，`triggerParseURL` 调用 `ParseURLAsNote(span.url, true)`（通过 `onParseURLAsNote` prop 或 Wails 绑定），将提炼后的结构化笔记展开进信笺纸（`WritingPaper`）并记录 `parsedSourceURL`，用户可微调后按 `⌘+↵` 保存；
   - **路径 B（`:note <单URL>` + 直接 `⌘+↵`）**：当 `isNoteFormat` 为 true 且 `extractSingleNoteURL(noteContent)` 命中单链接（且尚未展开）时，调用 `onCaptureNoteURL(url)` -> `CaptureURLAsNote(url, true)`，立即将返回的 Note 卡片通过 `stageCandidate` 挂载到当前舞台（保持 Note 规则：即时上台，冷启动/重载不二次展示），并提示“已提炼并保存笔记”。
3. **`frontend/src/components/cards/NoteCardBody.svelte`**:
   - 在 Focused Mode (`420x420`) 的 `.note-header-top` 中，当 `card.sourceUrl` 存在时渲染一个克制的来源域名胶囊（如 `🔗 share.gemini.google`），点击调用 Wails `BrowserOpenURL(card.sourceUrl)` 在默认浏览器打开原对话（参照 `BabelCardBody.svelte` 模式）；
   - Scattering Mode (`200x190`) 保持现有极简外观，不增加噪点。

## 相关知识文档
- `~/.gemini/Projects/Finnegan/kb/frontend_architecture_and_extensions.md`（四层单向流与依赖规范）
- `~/.gemini/Projects/Finnegan/kb/knowledge.md`（第 13 节 Note Cards 架构、第 15 节 WritingPaper）

## 验收标准
- `node --test frontend/src/lib/webcapture.test.ts` 与前端构建 `npm run build` 在 PVE 上全部通过。

## 验证结论
1. **质量验证（PVE 实测）**：
   - `cd /root/Projects/Finnegan/frontend && node --test src/lib/webcapture.test.ts`：26 passed, 0 failed（8 suites, `143.16ms`），覆盖 `extractSingleNoteURL`、`:note ` 展开与 `#tags` 追加以及 `cardCapture` 幂等性。
   - `npm run build`（`vite build`）：退出码 0，136 modules 转换与 Svelte DOM 编译通过，产出 `dist/assets/index.b632ddc9.js`。
2. **交付追踪**：
   - 6 份前端文件（`webcapture.ts`、`webcapture.test.ts`、`cardCapture.ts`、`OmniBar.svelte`、`NoteCardBody.svelte`、`App.svelte`）已合并至主工作区并同步 PVE，待用户在 macOS 客户端实测验收后标记 `completed`。

- **用户端到端验收**：2026-12-23 在 `/Applications/Finnegan.app` 上实测确认通过。
