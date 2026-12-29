---
id: pre_release_hygiene_and_clean_dismiss_007
title: 排雷与基建清理：修复前端构建断链、只读零触盘与隐私脱敏
status: in_review
priority: high
tags:
- hygiene
- bugfix
- pre-release
session: conversation://ee37aedc-6290-47de-a072-735c5d7564a6
---

# 排雷与基建清理：修复前端构建断链、只读零触盘与隐私脱敏

## 任务目标与背景
1. 修复 WebEditor/package.json 构建脚本（src/editor_task_002.js -> src/editor.js）及 WebEditor/src/editor.js 中遗留的 ./livePreview_task_002.js 导入，确保从源码可干净重编单文件 HTML bundle（严守 Source-First + Decoration 架构，禁止 AST 改写）。
2. 修复 EditorWebViewController.swift 中 `(dirtyFlag || true)` 导致的只读退场无条件写盘问题，改为仅 `isDirty == true` 时执行原子写盘，保护未修改文件的 mtime。
3. 隐私脱敏与仓库卫生：Info.plist 的 Bundle ID/URL Name 由 com.kael.qled 改为 dev.local.qled，清理 AppDelegate.swift 中的个人路径注释；补全 .gitignore（忽略 .vscode/、build/、dist/、*.dmg、*.zip、.drafts/、*.bak.*）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证（复用 `dev` 沙盒实测）**：
  - `swift build --disable-sandbox`（全量 canonical Swift 源码）：**PASS**，`Build complete! (27.08s)`，0 errors / 0 warnings。
  - 语法与完整性检查：`node --check WebEditor/src/editor.js`、`node --check WebEditor/scripts/build_html.mjs`、`JSON.parse(package.json)`、`plutil -lint Info.plist` 全部 exit code `0`。
  - 单文件 HTML 复现校验：`node WebEditor/scripts/build_html.mjs` 产物与 `Sources/Qled/Resources/index.html`（614,168 bytes）经 `cmp -s` 验证 **字节级完全一致**；同时确认预编译 `index.html` 已正确回传 `isDirty` 与 `reason`。
  - 脱敏与残留扫描：`grep -En 'kael|_task_002'` 全量变更文件 **0 命中**。
- **交付与环境流向**：已由 `merger` 备份原文件并完成 8 个文件替换（`cmp -s` 校验一致，草稿已清零），待主对话用户验收与重新打包 `.app` 实测。
