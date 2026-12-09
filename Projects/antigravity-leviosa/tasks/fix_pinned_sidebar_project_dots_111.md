---
id: fix_pinned_sidebar_project_dots_111
title: 为固定会话与无副标题侧边栏行恢复标题左侧项目颜色提示灯（方案A）
status: completed
priority: medium
tags:
- ui
- sidebar
- project-dots
- bugfix
session: conversation://33eb8a9a-4871-4e09-9073-f7527cab8cd2
---

# 为固定会话与无副标题侧边栏行恢复标题左侧项目颜色提示灯（方案A）

## 任务目标与背景
修复新版 Antigravity 侧边栏固定会话（data-pinned="true"）及无副标题行（data-subtext=""）无法显示项目颜色指示灯（.ag-project-dot）的问题。

### 技术方案（方案 A）
1. **双级项目名解析（不依赖 data-subtext 与副标题 DOM）**：
   - 在 `web/project_dots.js` 的 `renderSidebarDots()` 中，不再因 `data-subtext === ""` 或缺少 `.text-sm.text-muted-foreground` 副标题节点而提前 `continue`。
   - 从行节点的 `data-cascade-id`（或降级 `a[href^="/c/"]`）提取会话 UUID。
   - **一级数据源**：沿用 `web/panel_inject.js` 与 `web/project_dots.js` 的 `__reactFiber$` 上下文穿透方式读取 Antigravity Redux `store.getState()`，按 `cascadeId` 从 `trajectorySummaries`/`externalSummaries`/`newConvoWorkspace`/`sidebarProjects` 解析所属项目名称。
   - **二级兜底**：复用 `web/project_dots.js` 已有的 `CONVO_PROJECT_CACHE` 与 `warmConvoProjectCache()`（`conversation_history_api?action=project_map`），过滤 `General`。
2. **标题左侧内联挂载（保持行高不变）**：
   - 当存在副标题容器 `sub` 时，保持现有 `sub.prepend(dot)` 挂载逻辑；若此前临时挂载在标题行，清理旧点避免双点。
   - 当不存在 `sub` 时（如独立固定会话或全局关闭 subtitle），定位标题行容器（`.flex.items-center.gap-1\\.5`），将 8px `.ag-project-dot`（`flex-shrink: 0`）`prepend` 到标题文字左侧，不改变虚拟列表（Virtualizer）单行高度。
3. **验证与同步**：
   - 使用 `node debug_probe.js` 探测真实 Antigravity 窗口中的 Redux Store 字段与固定行 DOM 渲染状态，验证所有带项目的固定会话均正确显示对应主题色圆点且无双圆点/报错。

### 相关知识文档
- `~/.gemini/Projects/antigravity-leviosa/kb/dom-manipulation.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/cdp_direct_debugging.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/dom_injection_loose_regex_and_scope_bleeding.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/kb-trigger-silent-crash-and-clipping.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证（单测 + 实时 CDP 巡检）**：
  - 沙箱单测（复用 `dev` 报告）：`node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_dots_task_111.js && node --test /Users/kael/.gemini/antigravity/brain/76ba7dd0-f4a4-4fbe-aacd-f7bb04ce8cb7/scratch/test_project_dots_111.mjs` -> 退出码 `0`（`tests 7`, `pass 7`, `fail 0`, `skipped 0`）。
  - 合并后热重载实测：`node /Users/kael/Library/Services/taichi/apps/com.google.antigravity/debug_probe.js --reload` 并执行 DOM 巡检，当前 3 条固定会话（`Agent-K Conversation Comparison` / `agent_k` `rgb(126, 34, 206)`、`Card Making Mechanism And Code Documentation` / `Cartridge` `rgb(58, 80, 107)`、`Board Game Engine Design Evaluation` / `ruby_lab` `rgb(204, 52, 45)`）均已按 `placement: "title"` 正确挂载 1 个 `.ag-project-dot`；普通会话保持 `placement: "subtitle"` 正常渲染。
- **交付状态**：
  - 已合并至运行区 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_dots.js`（原文件已备份为 `project_dots.bak.js`）。
  - 待用户界面目视确认后，再同步至 Git 版本库 `/Users/kael/Projects/antigravity-leviosa` 并清理备份。

- **版本库同步**：已将运行区 `web/project_dots.js` 同步至 `/Users/kael/Projects/antigravity-leviosa/web/project_dots.js`，并清理运行区备份 `web/project_dots.bak.js`。用户已验收结项。

- **Git 提交与推送**：Commit `167a4fe`（`fix(sidebar): restore project color dots on pinned rows (#111)`，7 files changed）已推送至 `origin/main`（`7e1e054..167a4fe`）。
