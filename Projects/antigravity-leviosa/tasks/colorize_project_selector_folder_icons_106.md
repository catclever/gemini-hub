---
id: colorize_project_selector_folder_icons_106
title: 在项目选择下拉面板中按项目主题色染色前置文件夹图标
status: completed
priority: medium
tags:
- ui
- theme
- project-selector
session: 81ddc9df-1c2e-482a-b8cf-9d7412769718
---

# 在项目选择下拉面板中按项目主题色染色前置文件夹图标

## 变更概述
在 Antigravity 项目选择下拉面板（Project Selector）中，将每个项目条目前置的文件夹/项目图标动态染成对应的项目主题色；若项目未配置主题色则保持原样。

## 实现要点
- 在 `web/project_dots.js` 复用现有 rAF 节流 `MutationObserver`（零新增观察器开销），新增 `renderProjectSelectorFolders()` 并做快速存在性短路判断。
- 精准作用域限定于 `[data-testid="project-selector-item"]` 与 `[data-testid="project-selector-clone-local-item"]`（不触碰顶栏 `[data-testid="project-selector-trigger"]`，避免与主题色顶栏撞色）。
- 仅定位前置项目图标 SVG（`svg[data-project-icon]` / `:scope > span[data-icon] > svg` / `:scope > svg`，排除加载动画、角标与设置齿轮图标），直接使用 `data-project-name` 完整名查询 `fetchThemeColor`（原生兼容本地项目、纯远端项目与 `owner/repo`）。
- 通过 `dataset` 标记（`agFolderProject` / `agFolderStatus` / `agFolderLoading`）保证 React 节点复用清理与 SPA 内联样式丢失后的幂等恢复；无色项目严格清除残留色保持默认样式。

## 验证结论
1. **质量验证**：
   - `node --check` 校验 `antigravity-leviosa/web/project_dots.js` 与 `taichi/apps/com.google.antigravity/web/project_dots.js` 语法均通过（exit 0），且 `diff -u` 确认两份文件字节完全一致。
   - 通过 `node debug_probe.js --reload` 热重载 Antigravity 实时窗口，并用 CDP 实测运行中 `MutationObserver`：`antigravity-leviosa` 染为 `rgb(76, 154, 42)` (`#4c9a2a`)、`invoker` 染为 `rgb(91, 46, 107)` (`#5B2E6B`)、`Curio` (clone-local) 染为 `rgb(224, 122, 95)` (`#e07a5f`)；无色项目 `gemini`、`project-selector-item-badge`、`project-selector-item-settings` 及 `project-selector-trigger` 均保持原样（`""`）；模拟节点复用（`antigravity-leviosa` -> `gemini`）后自动清除旧色且状态切回 `none`。
2. **交付追踪**：
   - 已同步更新源码仓 `/Users/kael/Projects/antigravity-leviosa/web/project_dots.js` 与 TaiChi 实时运行目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_dots.js` 并完成热重载生效（工作区待提交，未自动 `git commit/push`）。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 追加更新：同步染色项目选择触发按钮 (`project-selector-trigger`)
- 抽离公共染色助手 `syncProjectFolderIconColor`，将 `[data-testid="project-selector-trigger"]` 内的前置 `svg[data-project-icon]` 纳入同一主题色染色逻辑（不触碰右侧下拉箭头与角标，忽略 `Select Project` 等占位文案）。
- 为每个触发按钮挂载轻量化定向 `MutationObserver`（`WeakSet` 防重，仅监听该按钮自身的 `characterData` / `aria-label` / `childList`），确保就地切换项目名时即使无全局 `childList` 变更也能即时换色或清色。

### 追加验证结论
1. **质量验证**：
   - `node --check` 校验双工作区 `web/project_dots.js` 通过且 `diff -u` 零差异。
   - `node debug_probe.js --reload` 热重载后 CDP 实测：初始 `antigravity-leviosa` 染为 `rgb(76, 154, 42)`、右侧下拉箭头保持 `""`；就地修改文本节点为 `invoker` 即时切换为 `rgb(91, 46, 107)`；再切为无色项目 `gemini` 自动清除颜色恢复默认（`status: "none"`）；下拉条目 `Curio` 保持 `rgb(224, 122, 95)`。
2. **交付追踪**：
   - 已同步更新源码仓与 TaiChi 实时运行目录 `web/project_dots.js` 并完成热重载生效。
