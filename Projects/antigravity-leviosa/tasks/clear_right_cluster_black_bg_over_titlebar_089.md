---
id: clear_right_cluster_black_bg_over_titlebar_089
title: 消除顶栏右上角浮动按钮区原生 shell-canvas 黑底与渐隐黑边
status: completed
priority: medium
tags:
- ui
- topbar
- shell-canvas
- fix
session: 9121fe6d-93bf-4b57-83c0-aa3e25a6da14
---

## 背景与定位
顶栏右侧 `[data-testid="pane-titlebar-toolbar"]` 末尾预留了 `padding-right`（对应 `--right-cluster-width`），其上方悬浮着 `.agy-inset-shell > div.absolute.right-0.z-50` 浮动集群（内含 `[data-testid="toggle-aux-sidebar"]`）。Antigravity 原生给该浮动容器赋予了 `bg-[var(--shell-canvas)]`（实测 `rgb(17, 17, 20)`，即 `#111114` 不透明黑块），并在其左侧挂载了 `pointer-events-none` 的 `[data-testid="right-cluster-fade"]`（内联样式 `linear-gradient(to right, transparent, var(--shell-canvas))`），导致项目主题色顶栏最右侧出现一块突兀的黑色方块与向内渗出的黑色渐变阴影，且穿透遮挡覆盖到 Overview 图标右侧。

## 改动内容
- 在 [topbar_color.js](file:///Users/kael/Projects/antigravity-leviosa/web/topbar_color.js#L102-L115) 中新增强制透明化规则，覆盖：
  - `div:has(> button[data-testid="toggle-aux-sidebar"])`
  - `.agy-inset-shell > div.absolute [class*="shell-canvas"]`
  - `[data-testid="right-cluster-fade"]` / `[data-testid="left-cluster-fade"]` / `[data-testid$="-cluster-fade"]`
  - `[data-testid="pane-titlebar-toolbar"]`
- 统一将上述节点 `background`、`background-color`、`background-image` 与 `box-shadow` 重置为透明/无，使底层主题色顶栏（`--topbar-bg-color`）或毛玻璃壁纸无缝贯通。
- 同步至 TaiChi 运行时副本并通过 `diff -u` 校验一致，执行 `Page.reload` 热生效。

## 验证结论
- **质量验证 (Quality Verification)**：
  - 执行 CDP 样式探测与整窗截图裁剪验证（端口 `9222`，Window: `右侧背景注入失效分析 - antigravity-leviosa - Antigravity`）：
    - 修改前：`rcInnerBg = "rgb(17, 17, 20)"`，`fadeBgImg = "linear-gradient(to right, rgba(0, 0, 0, 0), rgb(17, 17, 20))"`，右上角呈现黑色方块与左侧黑边渐变；
    - 修改并 reload 后：`rcInnerBg = "rgba(0, 0, 0, 0)"`，`rcInnerBgImg = "none"`，`fadeBg = "rgba(0, 0, 0, 0)"`，`fadeBgImg = "none"`，`tbBg = "rgba(0, 0, 0, 0)"`，`barBg = "color(srgb 0.298039 0.603922 0.164706 / 0.9)"`；实拍截图确认右上角整条顶栏呈纯绿无缝贯通，无黑底或渐隐阴影残留。
- **交付追踪 (Delivery Trace)**：
  - Git Commit: `72c05b5`
  - Push Target: `origin/main` (`https://github.com/catclever/antigravity-leviosa.git`, `b7c334a..72c05b5`)
  - 运行时同步：`diff -u` 检查 Git 工作区与 TaiChi 宿主目录 [topbar_color.js](file:///Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/topbar_color.js) 完全一致。
