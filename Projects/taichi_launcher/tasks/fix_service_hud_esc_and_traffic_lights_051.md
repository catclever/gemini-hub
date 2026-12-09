---
id: fix_service_hud_esc_and_traffic_lights_051
title: 修复 Service Hub 面板 ESC 无法退出与残留原生关闭红灯问题
status: completed
completed_at: 2026-12-07T06:11:29.325Z
priority: high
tags:
- ui
- service-hub
- bugfix
session: conversation://60128804-2597-4d21-b5d9-3d57b3552b6f
---

# 修复 Service Hub 面板 ESC 无法退出与残留原生关闭红灯问题

## 任务目标与背景
修复 Service Hub (`ServiceHUD`) 面板的两个交互与窗口样式问题：

1. **ESC 无法退出面板**：
   - 根因：`ServiceHUDPanel` 使用 `.nonactivatingPanel` 且 `ServiceHUDWindowManager.show(drawerMode:)` 仅调用 `hudPanel.makeKeyAndOrderFront(nil)` 而未激活应用（`NSApp.activate(ignoringOtherApps: true)`）。TaiChi 为 `.accessory` / `LSUIElement` 应用，未激活时 WindowServer 不向本进程投递 `keyDown`，导致 `NSEvent.addLocalMonitorForEvents` 无法捕获 ESC；且未实现 `cancelOperation(_:)` 及 SwiftUI `.keyboardShortcut(.cancelAction)` 兜底。
   - 修复：在 `Sources/TaiChi/ServiceHUDWindowManager.swift` 中移除 `.nonactivatingPanel`，在 `show()` 中调用 `NSApp.activate(ignoringOtherApps: true)`（与 `SettingsWindowManager` / `MutagenWindowManager` 一致），为 `ServiceHUDPanel` 覆写 `cancelOperation(_:)` 触发 `hide()`，并在 `escMonitor` 中限定 `self.panel?.isKeyWindow == true` 以避免抢占弹窗/Popover 的 ESC 事件；在 `Sources/TaiChi/ServiceHUDView.swift` 为顶部 `"ESC"` 关闭按钮补充 `.keyboardShortcut(.cancelAction)`。

2. **禁掉原生红绿灯后仍残留红色关闭按钮**：
   - 根因：`ServiceHUDWindowManager.ensurePanel()` 在 `styleMask` 中保留了 `.closable`，且仅隐藏了 `.miniaturizeButton` 与 `.zoomButton`，遗漏了 `.closeButton`。
   - 修复：从 `styleMask` 中移除 `.closable`（保留 `[.titled, .resizable, .fullSizeContentView]`），并显式隐藏 `.closeButton`、`.miniaturizeButton`、`.zoomButton`；同时移除 `Sources/TaiChi/ServiceHUDView.swift` 顶部为原生关闭按钮预留的 `Spacer().frame(width: 24)`。

相关文件：`Sources/TaiChi/ServiceHUDWindowManager.swift`、`Sources/TaiChi/ServiceHUDView.swift`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：
  - `dev` 草稿 Swift 6 语法与严格并发检查通过（`swiftc -parse -swift-version 6`、`swiftc -typecheck -swift-version 6` 均退出码 0）。
  - 合并后执行 `bash build_app.sh`（使用 `/Applications/Xcode.app/Contents/Developer` 工具链）完成编译与打包：`swift build` 退出码 0（`Build complete! (3.35秒)`），`TaiChi.app` 已使用 `TaiChi Self-Signed (0A9703F17A35AA91FAE638B1D64DB9295FF5C9D2)` 完成自签并通过 `codesign --verify --deep --strict TaiChi.app`。
- **交付轨迹**：
  - 已更新源文件 `Sources/TaiChi/ServiceHUDWindowManager.swift` 与 `Sources/TaiChi/ServiceHUDView.swift` 并打包生成最新 `TaiChi.app`（未自动杀进程或重启运行中实例，待公主手动重启验证后标记为 `completed`）。
