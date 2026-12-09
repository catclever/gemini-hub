---
id: fix_menubar_lyric_disappear_on_deactivate_and_space_switch_025
title: 修复菜单栏歌词失焦隐身及切换Space闪现后消失问题
status: completed
priority: high
tags:
- menubar
- lyrics
- space
- windowserver
session: conversation://c34786fa-6f15-421a-95b4-9f7f7976af63
---

### 任务背景与问题现象
用户反馈：“菜单栏歌词又消失了，切换 Space 的时候会出现一下，然后就不见了。”

### 根因分析
1. **`NSPanel.hidesOnDeactivate` 默认 `true` 导致失焦自动隐身**：
   - `MenuBarLyricManager.overlayWindow` 使用 `NSPanel`，在 AppKit 中 `NSPanel.hidesOnDeactivate` 默认值为 `true`（不同于 `NSWindow`）。
   - `TaiChi` 作为 `.accessory` (`LSUIElement`) 进程，一旦经历激活→失焦（例如点击状态栏弹出播控 Popover、打开设置面板、双击唤醒播放器），AppKit / WindowServer 会立即通过 `kCGSHiddenOnDeactivateTagBit` 隐藏 `overlayWindow`。
   - 切屏滑动动画期间（~350ms），WindowServer 临时合成跨桌面层，使悬浮窗短暂闪现；切屏落地瞬间目标桌面应用接管焦点，且 `BrainManager` 在 500ms 后触发 Hammerspoon 焦点锚定，WindowServer 重新执行 `hidesOnDeactivate` 将其隐藏。
2. **窗口层级同级竞争 (`.statusBar == 25`) 与全屏桌面过滤**：
   - `overlayWindow.level` 原先设为 `.statusBar` (`25`)，与系统 `NSStatusBarWindow` / `ControlCenter` 同级；切屏后系统刷新菜单栏时会将系统状态栏窗口置顶遮挡同级窗口，且未加入 `NotchSpaceManager.shared.notchSpace` (`CGSSpace`) 及 `.fullScreenAuxiliary`。
3. **初始 `.zero` 尺寸导致文本垂直偏移裁剪 & 多显示器状态栏窗口跟随缺失**：
   - `clipView` 初始 `.zero` 时 `lbl.frame.origin.y` 被算为负数（`-8`），后续 `updateOverlayPosition()` 未重算垂直居中；且暂停态停止定时器后缺少对 `statusItem.button.window` 位移/跨屏事件监听。

### 修复方案
- 在 `MenuBarLyricManager.setupOverlayWindow()` 中显式设置 `panel.hidesOnDeactivate = false`、`panel.canHide = false`、`panel.level = .mainMenu + 3` (`27`，高于状态栏 `25` 且低于 `NSPopover` `101`)、`collectionBehavior = [.stationary, .ignoresCycle, .fullScreenAuxiliary]`，并纳入 `NotchSpaceManager.shared.notchSpace` 管理。
- 将 `orderFront(nil)` 升级为 `orderFrontRegardless()`，监听 `activeSpaceDidChangeNotification`（含 +0.55s 防抖二次校准覆盖 `BrainManager` 500ms 钩子）、`didResignActiveNotification` 以及 `statusItem.button.window` 的位移/缩放/切屏通知。
- 在 `updateOverlayPosition()` 中动态重算 `lyricLabel.frame.origin.y` 居中，彻底消除 `.zero` 初始裁剪。

## 验证结论
1. **质量验证 (Quality Verification)**：
   - 语法静态检查：`swiftc -parse Sources/TaiChi/Island/MenuBarLyricManager.swift` 返回 `exit code 0`，零语法错误；
   - 完整编译与打包：`bash build_app.sh` 全量构建通过（`Build complete! (6.98秒)`），成功生成并签名 `TaiChi.app`（遵循打包铁律未执行 `killall` 或自动重启进程）。
2. **交付追溯 (Delivery Trace)**：
   - 修改文件：`Sources/TaiChi/Island/MenuBarLyricManager.swift`（已备份 `MenuBarLyricManager.swift.bak`）；
   - 应用包产物：`/Users/kael/Projects/taichi_launcher/TaiChi.app` 已更新就绪，待用户手动重启验证。
