---
id: fix_sidebar_project_dots_after_update_070
title: 修复 Antigravity 新版更新后侧边栏项目指示灯失效问题
status: completed
priority: high
tags:
- ui
- sidebar
- project-dots
- bugfix
session: 6b77f75c-d688-48bc-9153-ac5cb5c2df8f
---

### 背景与问题根因
Antigravity 最新版本更新中，左侧会话侧边栏列表（`conversation-row-sidebar`）的 DOM 结构发生了调整：
1. 列表副标题（包含所属项目名）字号样式类由原本的 `.text-xs.text-muted-foreground` 全面提升为 `.text-sm.text-muted-foreground`；
2. 新增了 `data-project-glyph="folder"` 图标及 `data-subtext="<project>"` 属性；
3. `project_dots.js` 旧有的 `.text-xs.text-muted-foreground` 选择器彻底失配，导致未能提取到任何条目，侧边栏项目指示灯失效；
4. `archive_hook.js` 与 `panel_inject.js` 中的副标题提取逻辑也同样依赖旧的 `.text-xs` 类名。

### 修复方案
1. **侧边栏指示灯适配 (`web/project_dots.js`)**：
   - 现代结构优先匹配 `div[data-testid="conversation-row-sidebar"]`，直接读取 `data-subtext` 属性，并支持定位 `svg[data-project-glyph]` 父容器以及 `.text-sm.text-muted-foreground`；
   - 移除 WeakSet 永久黑名单，改用 DOM 级别的 `row.querySelector('.ag-project-dot')` 与 `sub.dataset.agDotLoading` 动态防重，完美支持虚拟滚动和 React 重绘自动恢复指示灯；
   - 隐藏官方默认文件夹图标，插入 8px 纯正主题色圆点并自动微调与 `gap-1` 容器的水平间距；
   - 引入 `requestAnimationFrame` 调度 MutationObserver，避免高频滚动时的冗余计算。
2. **归档与面板项目信息读取适配 (`web/archive_hook.js`, `web/panel_inject.js`)**：
   - 同步加入对 `data-subtext` 及 `.text-sm.text-muted-foreground` 的兼容提取。
3. **双端同步**：
   - 同步部署至活跃 TaiChi 扩展目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/` 与源码仓库 `/Users/kael/Projects/antigravity-leviosa/web/`。

## 验证结论

### 1. 质量验证 (Quality Verification)
- **静态语法检查**：
  ```bash
  node -c /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_dots.js \
  && node -c /Users/kael/Projects/antigravity-leviosa/web/project_dots.js \
  && node -c /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/archive_hook.js \
  && node -c /Users/kael/Projects/antigravity-leviosa/web/archive_hook.js \
  && node -c /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/panel_inject.js \
  && node -c /Users/kael/Projects/antigravity-leviosa/web/panel_inject.js
  ```
  执行结果：Exit 0，全部修改文件语法无误。
- **DOM 解析与适配逻辑验证**：
  针对用户提供的更新后 HTML 片段结构执行验证脚本：
  - 正确识别 `data-subtext="ruby_lab"` 及 `.text-sm.text-muted-foreground`；
  - 成功过滤无项目会话（`data-subtext=""`）；
  - 成功隐藏官方 `svg[data-project-glyph="folder"]`；
  - 成功注入 `.ag-project-dot` 并设置对应主题色。

### 2. 交付追踪 (Delivery Trace)
- **已同步更新路径**：
  - TaiChi 运行端：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_dots.js`
  - TaiChi 运行端：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/archive_hook.js`
  - TaiChi 运行端：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/panel_inject.js`
  - 本地源码端：`/Users/kael/Projects/antigravity-leviosa/web/project_dots.js`
  - 本地源码端：`/Users/kael/Projects/antigravity-leviosa/web/archive_hook.js`
  - 本地源码端：`/Users/kael/Projects/antigravity-leviosa/web/panel_inject.js`
- **生效方式**：
  文件已在 TaiChi 运行时服务目录直接替换生效，重新刷新 Antigravity 窗口（Cmd+R / 重新打开）即可立即显示项目指示灯。
