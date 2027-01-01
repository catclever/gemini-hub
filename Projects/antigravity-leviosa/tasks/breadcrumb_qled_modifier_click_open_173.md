---
id: breadcrumb_qled_modifier_click_open_173
title: 面包屑与 data-uri 节点修饰键单击联动 Qled 打开
status: in_review
priority: medium
tags:
- ui
- qled
- taichi
session: conversation://8fe7b515-d29c-4ea6-9295-a4dba9630eea
---

# 面包屑与 data-uri 节点修饰键单击联动 Qled 打开

## 任务目标与背景
在 Antigravity 面包屑及任意 [data-uri^="file://"] 节点上支持修饰键单击 (Option/Alt+Click 或 Cmd+Click) 联动 Qled 打开支持的文档 (.md / .markdown / .json)；不支持的后缀及目录全部忽略且不干扰原生 Popover 菜单。同时新增安全的 TaiChi worker 接口 (worker/antigravity_open_qled.js) 使用 decodeURIComponent + encodeURIComponent + execFile('open', [qledUrl]) 唤起 Qled，前端支持 a[href="qled://..."] 兜底。仅在 Execution Workspace (/Users/kael/Library/Services/taichi/apps/com.google.antigravity) 开发与验证。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 交付记录与验证结论（待用户实测验收）

### 1. 变更范围（仅 Execution Workspace: `/Users/kael/Library/Services/taichi/apps/com.google.antigravity`）
- 新增 [worker/antigravity_open_qled.js](file:///Users/kael/Library/Services/taichi/apps/com.google.antigravity/worker/antigravity_open_qled.js)（5,814 bytes）：`decodeURIComponent` 单次安全解码、剥离 `file://` / `file://localhost`、校验绝对路径/常规文件/`.md|.markdown|.json` 白名单、可选正整数 `line` 参数、`execFile('open', [qledUrl])` 无 shell 拼接唤起 `Qled.app`。
- 新增 [web/qled_opener.js](file:///Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/qled_opener.js)（5,355 bytes）：纯 capture 阶段事件委托（`pointerdown` / `mousedown` 仅 `stopPropagation` + `stopImmediatePropagation` 防止 Base UI Popover 闪开；`click` 拦截并调后端），仅处理 `Option/Alt+Click` 或 `Cmd+Click` 且命中 `[data-uri^="file://"]` 的 `.md`/`.markdown`/`.json` 文件；目录与其他后缀完全忽略；仅在 `networkError: true` 时回退 `qled://` 直链。
- 更新 [web/api.js](file:///Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/api.js)（13,621 bytes，备份 `web/api.bak.js`）：新增 `openFileInQledBackend(fullPath, line)`，使用 `URLSearchParams` 并 `.replace(/\+/g, '%20')` 适配 TaiChi raw query。
- 更新 [web/main.js](file:///Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/main.js)（3,029 bytes，备份 `web/main.bak.js`）：引入并调用 `initQledOpener()`。
- 草稿清理：4 个 `*_task_173.js` 草稿经字节级比对后已全部删除；`antigravity-leviosa` Git 仓库未改动。

### 2. 质量验证（复用 `dev` 单次运行结果）
- `node --check`（Node v26.15.1）校验全部 4 个文件通过（Exit 0，`ALL_SYNTAX_OK`）。
- 沙盒单测 `node --test /Users/kael/.gemini/antigravity/brain/f7106544-403a-4c26-bef9-92ccdc999ae0/scratch/test_qled_task_173.mjs`：**13 tests, 13 pass, 0 fail, 0 skipped**（83.67ms，Exit 0）。
- 待用户重载 Antigravity 窗口后实测 GUI 联动。

### 3. Rework：适配 Artifact Viewer header
- 原因：`[aria-label="Artifact Viewer header"]` 无 `data-uri="file://..."` 属性，路径挂载在右侧面板 tab strip 的 `data-active-tab-id` 上。
- 更新 [web/qled_opener.js](file:///Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/qled_opener.js)（13,210 bytes，备份 `web/qled_opener.bak.js` 5,355 bytes，SHA-256 `ed243d9f8bd8e55c69e99dcad147925720178e2680c71e9f7f65372cb7567b87`，草稿已清理）：
  - 保留原有 `[data-uri^="file://"]` 优先匹配（面包屑逻辑不变）。
  - 新增 `[aria-label="Artifact Viewer header"]` 分支，跳过 `button, [role="button"], a, input, textarea, select` 交互按钮；对齐 `web/file_editor.js` 的 `NON_FILE_TAB_PREFIXES`、`findMatchingSidePanelStrip` 与 `parseSidePanelActiveTabId`；防双重解码保护；`data-active-tab-id` 为空时依次回退 header 内部属性与 `win.location.search` 的 `?tab=`；明确非文件或不支持后缀直接返回 `null`。
- 质量验证（复用 `dev` 单次运行结果）：`node --check` 通过，`node --test .../scratch/test_qled_rework_173.mjs` **7/7 pass, 0 fail**（80.17ms，Exit 0）。
