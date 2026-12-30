---
id: focus_restoration_on_dismiss_008
title: 无缝焦点归还：退场时恢复唤起前的活跃应用焦点
status: completed
priority: high
tags:
- ux
- appkit
- focus
session: conversation://ee37aedc-6290-47de-a072-735c5d7564a6
---

# 无缝焦点归还：退场时恢复唤起前的活跃应用焦点

## 任务目标与背景
借鉴 Glint Mode A 退场体验：
1. 在 QledPanel 弹出激活前记录唤起前的活跃应用 `previousApp = NSWorkspace.shared.frontmostApplication`（排除自身）。
2. 按 Esc 或主动关闭（forceClose）退场时，若 Qled 当前处于激活态，先 orderOut 再平滑把焦点归还给 `previousApp`（必要时回退 `NSApp.hide(nil)`），避免切 Space 或焦点悬空。
3. 因点击外部应用触发失焦（windowDidResignKey / blur）退场时，不反向抢回焦点给 `previousApp`，确保用户新点击的目标应用保留焦点。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证（复用 `dev` 沙盒实测）**：
  - `swift build --disable-sandbox`（含 `QledPanel.swift` / `EditorWebViewController.swift` / `AppDelegate.swift` 焦点捕获与归还逻辑）：**PASS**，`Build complete! (27.08s)`，0 errors / 0 warnings。
  - 逻辑覆盖：`capturePreviousApplicationIfNeeded()` 弹出前记录非自身前台应用；`dismissPanel(restorePreviousApp:)` 含 `isDismissing` 防重入锁，`Esc`/`forceClose`/`Cmd+W` 退场且 Qled 处于激活态时温和 `activate(options: [])`（回退 `NSApp.hide(nil)`），`blur` 失焦退场不抢夺新点击目标应用焦点。
- **交付与环境流向**：代码已合入工作区并置为 `in_review`，待重编 `Qled.app` 后实测跨全屏 Space 的 `Esc` 归还焦点与外部点击失焦体验。
