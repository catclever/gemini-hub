---
id: fix_file_editor_blank_area_tooltip_leak_145
title: 修复文件编辑器在空白区和顶栏误触双击编辑提示与双击打开
status: completed
completed_at: 2026-12-23T03:27:58.643Z
priority: high
tags:
- bugfix
- file_editor
- dom-scope
session: conversation://27e42917-9477-4f75-9344-165251afbd6c
---

# 修复文件编辑器在空白区和顶栏误触双击编辑提示与双击打开

## 任务目标与背景
修复 web/file_editor.js 在空白区域及主区域顶栏误触发“双击可编辑本地文件: index.html”原生 title 提示及误触发 dblclick 编辑的 Bug。需保留 fix_md_editor_bounds_and_chunk_save_persistence_115 对合法 Markdown/Artifact 预览编辑与分块保存的修复，严禁引入 MutationObserver 循环。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证（Sandboxed Mock-DOM + 语法检查，复用 `dev` 单次测试结果）**:
  - `node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/file_editor_task_145.js` → exit `0`
  - `node /Users/kael/.gemini/antigravity/brain/732c7f86-3642-418b-b922-96ef10d81388/scratch/test_file_editor_task_145.mjs` → exit `0`（`8 groups / 28 assertions passed`）
- **质量验证（宿主机 CDP 实测）**:
  - `debug_probe.js --reload` 热重载 `CDP:9222` 后，模拟 `mouseover` 探测主区域顶栏 `div.flex.w-full.min-w-0`、`span.truncate` 与会话正中节点，`totalHintEls: 0`、`title: null`。
  - 验证右侧空标签页（`data-active-tab-id="newTab__empty"`）下的 `[data-side-panel-body="true"]` 注入残留提示后触发 `mouseover`，已自动清除。
  - 注：实测顶栏 `SPAN` 到外层 `topbarDiv` DOM 深度为 `7`（`clearStaleHintsUpward` 仅向上清 3 层），但修复后新逻辑已彻底杜绝在顶栏写入 `title`，刷新后不存在残留；直接悬停 `topbarDiv` 也可清除。
- **交付轨迹**:
  - 备份：[file_editor.pre_145.bak.js](file:///Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/file_editor.pre_145.bak.js)（`95,672` bytes，`sha256: 55ba90013c1f2b1cbd2fa40ef4539d43a538087ecdf9b24767f44ca0b76d0fc0`）
  - 合入：[file_editor.js](file:///Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/file_editor.js)（`108,128` bytes，`sha256: 022dfef30c0585776af2a4b3f3a03c8aaf3f297d34c88f62067dd44b5cd8f1c2`）
  - 待用户实测验收后再同步至 Git 仓库 `antigravity-leviosa/web/file_editor.js`。
