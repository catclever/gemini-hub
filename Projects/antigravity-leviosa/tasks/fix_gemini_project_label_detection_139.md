---
id: fix_gemini_project_label_detection_139
title: 修复 classifyProjectLabel 将显式 gemini 项目名误判为模型名导致看板失灵
status: completed
priority: high
tags:
- bugfix
- project-opener
- kanban
- gemini
session: conversation://77e8fb31-d9c8-4116-994a-e00b5108117f
---

### 根因
`web/project_opener.js` 中的 `classifyProjectLabel(rawLabel)` 硬编码了 `lower === 'gemini'` 作为模型名称黑名单，导致打开 **`gemini`** 项目本身时，哪怕来自显式 `breadcrumb-segment[aria-label^="Project:"]` / `project-selector-trigger` 的项目名也会被误判为 `{ status: 'none', project: null }`，看板显示“未检测到当前选中的项目上下文”，顶栏着色也受同一判断影响。

### 修复
- `web/project_opener.js`（双端同步 TaiChi `com.google.antigravity` 与 `antigravity-leviosa`）：
  - `classifyProjectLabel(rawLabel, { isExplicitProjectSource = false })`：仅在非显式来源的兜底路径过滤裸 `'gemini'`，保留对 `gemini X.Y` / `pro (` / `flash (` / `gemini advanced` 的过滤。
  - 在显式 `Project:` 面包屑、非 Conversation 面包屑、`project-selector-trigger` 及 `/` 前缀多目录标签处传入 `{ isExplicitProjectSource: true }`。
- `web/topbar_color.js`（双端同步）：两处 `project-selector-trigger` 调用同步传入 `{ isExplicitProjectSource: true }`。

### 验证结论
- **Track 1（质量验证）**：Node ESM 断言全通过（裸 `'gemini'` 仍拒；显式来源 `'gemini'` 返回 `{ status: 'project', project: 'gemini' }`；`'Gemini 2.5 Pro'` 与 `'outside-of-project'` 仍拒；模拟 `Project: gemini` 面包屑返回正确）；`node --check` 校验通过。
- **Track 2（交付追踪）**：TaiChi 运行时与 `antigravity-leviosa` 仓库字节级一致；未执行 `git push`，刷新窗口后生效。
