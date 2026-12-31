---
id: dual_mode_pinned_transient_window_014
title: 双态编辑窗（默认钉住/参数瞬态）与失焦静默保存
status: in_review
priority: high
tags:
- appkit
- window-management
- dual-mode
session: conversation://3ab97903-8939-4add-a5bf-ca757da7515b
---

# 双态编辑窗（默认钉住/参数瞬态）与失焦静默保存

## 任务目标与背景
将 Qled 编辑窗改造为「开窗参数决定、运行时不可切换」的双态机制，并采用保守关闭策略（不注册全局 Esc 热键）：
1. 默认态（pinned / A 态）：跨 Space 穿透且失焦不关闭；windowDidResignKey 时静默保存（遵循只读零触盘原则：仅 dirty 或新建非空文件落盘）；JSON 语法错误时仅窗内标红提示与横幅预警，绝不抢回焦点。
2. 瞬态（transient / B 态）：保留原失焦保存并关闭行为。
3. 参数入口：qled:// / file:// URL query `?mode=pinned|transient`（默认 pinned）；CLI 支持 `--mode <pinned|transient>` / `--mode=<pinned|transient>`；窗口 UI 不提供切换按钮。
4. 唤起加固：presentNearMouseOrCenter 中先 orderFrontRegardless() 再 makeKeyAndOrderFront(nil) 与 NSApp.activate(ignoringOtherApps: true)。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
### 1. 质量验证（复用 `dev` 单测结果 + 合并后构建验收）
- **JS 构建与 HTML 组装（`dev` 沙盒）**：`./node_modules/.bin/esbuild src/editor.js --bundle --format=iife --target=es2020 --minify --outfile=dist/editor.bundle.js` 通过（`603.7kb`），`node scripts/build_html.mjs` 生成 `index.html`（`636196 bytes`）。
- **Swift 单元测试（`dev` 沙盒，复用单次运行结果）**：`QledTests` **37 passed, 0 failed**（覆盖 `QledWindowMode.parse`、`AppDelegate.parseIncomingURL`、`AppDelegate.parseCLIArguments`、`QledPanel` 默认态与无全局热键约束、`fallbackHTML` `saveSilent`）。
- **Node 单元测试（`dev` 沙盒，复用单次运行结果）**：`test_save_silent.mjs` **8 passed, 0 failed**（覆盖 clean 无操作、dirty MD 静默保存与 `isDirty` 重置、dirty 非法 JSON 静默报错不抢焦点、手动 `Cmd+S` 原行为兼容）。
- **合并后构建与安装**：`bash scripts/build_app.sh --release --install` 退出码 `0`（`Build complete! (6.29秒)`，ad-hoc 签名并注册 `/Applications/Qled.app`）。

### 2. 交付轨迹
- 已备份原文件至 `/Users/kael/Projects/Qled/.backups_014/`（未入库），草稿目录 `.drafts_014/` 已清理。
- 已合并 6 个文件：`Sources/Qled/{QledPanel,AppDelegate,EditorWebViewController}.swift`、`WebEditor/src/editor.js`、`WebEditor/dist/editor.bundle.js`、`Sources/Qled/Resources/index.html`。
- 已更新集中知识库 `kb/architecture_mvp.md`。
- 待公主实机交互验收（切 Space、失焦静默保存、JSON 错误不抢焦点、`mode=transient` 失焦即关）；验收通过后可按需提交 Git 并更新中英文 README。
