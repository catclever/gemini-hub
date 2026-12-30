---
id: header_filepath_reveal_in_finder_012
title: 顶栏文件路径支持点击在 Finder 中打开所在目录
status: completed
priority: low
tags:
- ux
- header
- finder
session: conversation://ee37aedc-6290-47de-a072-735c5d7564a6
---

# 顶栏文件路径支持点击在 Finder 中打开所在目录

## 变更概述
为顶栏文件路径 `#qled-filepath` 增加点击打开所在目录能力：
1. 前端 `WebEditor/src/editor.js` 新增 `QledBridge.revealInFinder()` 与 `#qled-filepath` 点击事件（悬停提示“点击在 Finder 中打开所在目录”）。
2. 样式 `WebEditor/src/styles.css` 为 `.qled-filepath` 设置 `-webkit-app-region: no-drag`、`cursor: pointer` 与 hover 高亮反馈，避免被顶栏拖拽区域吞掉点击。
3. 原生 `EditorWebViewController.swift` 处理 `revealInFinder` 消息，文件存在时调用 `NSWorkspace.shared.activateFileViewerSelecting([fileURL])` 在 Finder 中定位选中文件，不存在时向上回退打开最近存在的父目录。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量与功能验证**：
  - 前端打包：`esbuild` 产出 `WebEditor/dist/editor.bundle.js`（603.3kb，62ms），`build_html.mjs` 组装 `Sources/Qled/Resources/index.html`（635,867 bytes），exit code `0`。
  - 原生 Release 编译与安装：`bash scripts/build_app.sh --release --install` 完成编译（`Build complete! 5.27s`，0 errors / 0 Swift warnings）、Ad-hoc 签名并注册 `/Applications/Qled.app`。
  - 交互细节核查：`.qled-filepath` 设置 `-webkit-app-region: no-drag` + hover 高亮下划线，避免被 `#qled-header` 拖拽区吞掉点击；`updateHeaderUI()` 无重复绑定监听器；Swift `revealInFinder` 使用 `NSWorkspace.shared.activateFileViewerSelecting([fileURL])` 定位选中文件（不存在时向上回退至最近存在的父目录）。
- **交付与环境流向**：已更新 `EditorWebViewController.swift`、`WebEditor/src/editor.js`、`WebEditor/src/styles.css` 与 `Sources/Qled/Resources/index.html`，已安装并注册 `/Applications/Qled.app`。
