---
id: kitigravity_detect_and_hide_when_uninstalled_081
title: 实现 Kitty 伴生终端探活与未安装时自动隐藏快捷按钮
status: completed
completed_at: 2026-12-07T02:56:35.665Z
priority: medium
tags:
- feature
- kitty
- graceful-degradation
session: conversation://c2436b92-83b1-4b49-8de3-f39258ed44fd
---

# 实现 Kitty 伴生终端探活与未安装时自动隐藏快捷按钮

## 任务目标与背景
实现 Kitty 伴生终端探活与无 Kitty 环境自动隐藏降级方案：
1. 后端探针（worker/antigravity_kitty_api.js）：增加 isKittyInstalled(deps) 检查，扫描候选路径 (KITTEN_CANDIDATES / KITTY_CANDIDATES) 与 which kitten/kitty 探测。在 action === 'status' 中返回 installed: boolean。若未安装且调用 summon/send/toggle，返回 { success: false, code: 'NOT_INSTALLED', error: '未检测到 Kitty 终端，可运行 brew install kitty 安装' }。
2. 前端缓存与防抖探活（web/api.js）：导出 checkKittyInstalled(forceRefresh)，具备全局内存缓存与请求防抖。
3. 前端优雅降级（web/kitty_companion.js）：在初始化与渲染前异步探测 checkKittyInstalled()。若 installed === false，静默跳过代码块快捷小猫按钮 (.ag-codeblock-kitty-btn) 与划词 Kitty 按钮 (#ag-selection-kitty-btn) 的注入，在控制台输出优雅说明，彻底避免无效交互；若通过其他途径触发投递，弹出友好引导 Toast（推荐 brew install kitty）。
参考知识库：kb/dom-manipulation.md, kb/graveyard/kb-trigger-silent-crash-and-clipping.md, kb/graveyard/dom_injection_loose_regex_and_scope_bleeding.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 研发自测与验证记录
- **自测脚本与命令**：`node test_kitigravity_uninstalled.js` & `node --check worker/antigravity_kitty_api.js web/api.js web/kitty_companion.js`
- **实测指标**：`15/15 tests passed, 0 SyntaxErrors, 0 ReferenceErrors`（覆盖：未安装 Kitty 时 `action=status` 返回 `installed: false` 且 `state: uninstalled`；未安装时调用 `summon/send/toggle/send_chunk` 返回 `NOT_INSTALLED`；安装但未启动返回 `installed: true`；前端 `checkKittyInstalled()` 模块级缓存与会话防抖；`isKittyAvailable === false` 时自动跳过并清理 `.ag-codeblock-kitty-btn` 与 `#ag-selection-kitty-btn`；触发投递拦截与 `showKittyToast` 友好安装指引）。
- **合并流向**：已通过 merger 备份并落地至 live 运行目录：
  - `worker/antigravity_kitty_api.js`
  - `web/api.js`
  - `web/kitty_companion.js`
