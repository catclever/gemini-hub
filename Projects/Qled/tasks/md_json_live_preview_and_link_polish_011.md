---
id: md_json_live_preview_and_link_polish_011
title: 补齐 MD 链接桥接/图片/GFM 表格预览与 JSON 跳错/压缩复制能力
status: in_review
priority: high
tags:
- markdown
- json
- editor
- ux
session: conversation://ee37aedc-6290-47de-a072-735c5d7564a6
---

# 补齐 MD 链接桥接/图片/GFM 表格预览与 JSON 跳错/压缩复制能力

## 任务目标与背景
面向 v0.1.0 对外开源质量，补齐 4 项高感知 Markdown & JSON 能力（严格坚持 Source-First + Decoration 架构，零 AST 格式改写）：
1. Markdown ⌘+点击链接原生桥接：将链接点击通过 `webkit.messageHandlers.qled.postMessage({ action: "openURL", url })` 桥接给 Swift 调用 `NSWorkspace.shared.open(url)`，修复 WKWebView 无 WKUIDelegate 时 `window.open` 静默失效的问题，并实现 Qled 内点外链原生路由至 Velja / Glint。
2. Markdown 图片 `![alt](url)` 识别与轻量预览：阻止 `[label](url)` 规则误吞图片语法留孤立 `!`；在非光标行渲染轻量内联图片缩略图（支持本地相对/绝对路径基于当前 `.md` 目录解析及远程 URL，加载失败优雅降级为图片胶囊），光标移入该行即刻展开纯文本源码。
3. GFM 表格（`| a | b |`）Source-First Live Preview：在 `livePreviewField`（StateField）中识别完整 GFM 表格块，光标在表格外时通过多行块级 Widget 渲染清爽表格（支持单元格内基础行内格式），点击表格任意位置或光标进入表格块即刻还原 100% 原始 Markdown 表格文本。
4. JSON 增强：错误横幅支持点击跳转定位至出错位置（`errPos`）并滚动居中；顶栏新增「压缩（Minify，保留 Undo）」与「复制（经 Swift NSPasteboard 桥接确保 file:// 100% 可用）」快捷操作。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证（复用 `dev` 沙盒实测）**：
  - `esbuild` 打包 + `build_html.mjs` 组装：**PASS**（`editor.bundle.js` 603.0kb / 65ms，`index.html` 635,258 bytes，含 `qled-minify-btn`/`qled-copy-btn`/`cm-md-table-wrap`/`cm-md-image-wrap`/`openURL`/`copyText`）。
  - Node 单元测试套件（`test_011.mjs`）：**PASS — 8 passed, 0 failed**（覆盖 GFM 表格转义管道与行内代码拆分/对齐/零格式改写、`![alt](url)` 避免残留 `!` 与路径解析、`openURL` 桥接回退、`locateJsonError` 三引擎定位及 `formatJson`/`minifyJson` 往返）。
  - Swift 编译（`swift build --disable-sandbox`）：**PASS**，`Build complete! (39.13s)`，0 errors / 0 warnings。
- **交付与环境流向**：5 个核心文件已由 `merger` 备份并完成替换（`cmp -s` 字节级一致，草稿清零），待重编正式 `Sources/Qled/Resources/index.html` 与 `Qled.app` 后交由用户交互验收。
