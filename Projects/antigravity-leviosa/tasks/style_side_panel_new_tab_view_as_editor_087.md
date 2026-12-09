---
id: style_side_panel_new_tab_view_as_editor_087
title: 实现侧边栏新建标签页深色高透编辑器风格与展开无缝渲染
status: completed
priority: high
tags:
- ui
- editor-theme
- frosted-glass
- aux-panel
session: 9121fe6d-93bf-4b57-83c0-aa3e25a6da14
---

## 背景与目标
根据公主对侧边栏新建/总览面板（`[data-testid="side-panel-new-tab-view"]`）样式的期望，将其改造成类似编辑器风格（深色黑曜石暗调遮罩 + 高通透度磨砂毛玻璃透出桌面壁纸）。同时彻底消除在刚打开侧边栏时因分栏宽度动态动画（`transition: width 500ms`）导致 Chromium 视口同轴背景图（`background-attachment: fixed`）栅格化裁切、右侧出现纯黑断层的问题。

## 改动内容
1. **暗调通透磨砂毛玻璃（Editor Obsidian Frosted Glass）**：
   - 提取 `file_editor.js` 同款设计语言：设置 `linear-gradient(rgba(11, 14, 20, 0.60), rgba(11, 14, 20, 0.68)), var(--antigravity-bg, none) !important` 结合 `background-attachment: fixed` 与 `backdrop-filter: blur(24px) saturate(140%)`。
   - 同步定制输入框（`[data-testid="new-tab-search-input"]`）为暗色半透、微光边框与平滑聚焦特效。
2. **彻底消除展开阶段裁切黑边**：
   - 针对 `div[data-testid="aux-pane-split"] > div` 设置 `transition-duration: 0s !important`，移除 500ms 展开中间态，使分栏就绪即达全宽。
   - 注入 `newTabObserver` 动态监听，在面板挂载时立即分发 `resize` 事件与 rAF 回调，驱动 Chromium 即刻完成满宽视口栅格瓦片绘制。
3. **多环境实时同步**：
   - 双向同步更新 `/Users/kael/Projects/antigravity-leviosa/web/background.js` 与 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/background.js`。

## 验证结论
- **质量验证 (Quality Verification)**：
  - CDP 运行时探针探测 `#root [data-testid="side-panel-new-tab-view"]` 计算样式：
    - `bgImg`: `linear-gradient(rgba(11, 14, 20, 0.6), rgba(11, 14, 20, 0.68)), url(...)`
    - `bgAttachment`: `fixed, fixed`
    - `filter`: `blur(24px) saturate(1.4)`
    - `auxTransition`: `none`
  - 界面实测：打开新建标签页无需刷新页面即可直接呈现纯净通透的暗调毛玻璃，边缘无黑边断层。用户确认“目前应该是对的~”。
- **交付追踪 (Delivery Trace)**：
  - Git Commit: `458f525`
  - Push Target: `origin/main` (https://github.com/catclever/antigravity-leviosa.git)
  - 运行时状态：Taichi 宿主目录与 Git 仓库 `diff -u` 完全一致，CDP 热重载校验生效。
