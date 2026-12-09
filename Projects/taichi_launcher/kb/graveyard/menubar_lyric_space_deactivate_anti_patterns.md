---
title: 状态栏歌词悬浮窗失焦隐身与切屏闪现防坑记录
description: 记录使用 NSPanel 作为状态栏歌词悬浮窗时，因 hidesOnDeactivate 默认 true、同级层级竞争及切屏焦点时序导致的失焦隐身与切屏闪现反模式。
date: '2026-11-12'
---

# macOS 状态栏歌词悬浮窗失焦隐身与切屏闪现防坑记录

## 1. 试图解决什么问题
在 macOS 状态栏（`NSStatusItem`）上方使用透明穿透的独立悬浮窗（Floating Overlay `NSPanel`）渲染 Metal/GPU 硬件加速滚动歌词，解决原生在 `NSStatusItem.button` 内部高频做动画触发 `_updateReplicants` 导致的 50%+ CPU 飙升问题，并要求歌词在任何应用激活失焦、虚拟桌面（Space）切换和全屏应用下均稳定常驻。

---

## 2. 失败的方案是什么

### 方案 A：直接使用默认配置的 `NSPanel`
- **做法**：实例化 `NSPanel(contentRect:styleMask:backing:defer:)`，仅设置 `styleMask: [.borderless, .nonactivatingPanel]` 和 `ignoresMouseEvents = true`。
- **现象**：平时正常，但用户只要点击菜单栏弹出播控 Popover、打开设置窗口、或双击激活第三方播放器后，悬浮歌词窗瞬间消失，只留下状态栏 `150pt` 的空白占位。

### 方案 B：依赖 `collectionBehavior = [.canJoinAllSpaces, .stationary, .ignoresCycle]` 且层级设为 `.statusBar` (25)
- **做法**：窗口层级设为 `panel.level = .statusBar`，并在三指切屏时以为只要有 `canJoinAllSpaces` 就能常驻。
- **现象**：三指滑动切屏的 ~350ms 过程中歌词短暂闪现一下，切屏落地瞬间歌词立刻彻底消失；切到全屏 Space 时更是直接被丢弃。

### 方案 C：仅在播放状态通过 0.1s 定时器 `orderFront(nil)`
- **做法**：在暂停态调用 `stopTimer()` 停止定时器（为了 0 CPU 优化），依赖上一次的渲染状态。
- **现象**：在暂停播放时切屏，由于定时器已停，失焦或切屏后没有任何逻辑重新唤醒窗口，导致暂停状态下切屏必定永远丢失歌词显示。

---

## 3. 为什么失败

1. **`NSPanel` 的固有属性陷阱**：
   - 普通 `NSWindow` 的 `hidesOnDeactivate` 默认为 `false`，但 **`NSPanel.hidesOnDeactivate` 默认为 `true`**（即便传入了 `.nonactivatingPanel` 也是如此）。
   - `TaiChi` 是一个 `.accessory` (`LSUIElement`) 状态栏应用，通常处于非前台活跃状态。一旦用户点击播控面板或切换前台应用，TaiChi 触发 `NSApplication.didResignActiveNotification`，AppKit 会无情地将 `hidesOnDeactivate == true` 的 Panel 强行隐藏（通过 WindowServer 的 `kCGSHiddenOnDeactivateTagBit`）。
2. **切屏时序与焦点回退冲突**：
   - 在 Space 切换动画进行中（~350ms），WindowServer 处于过渡动画混合模式，全局图层被临时合成，悬浮窗短暂显露出来；
   - 切屏一旦落地，目标 Space 的前台应用立即激活，TaiChi 再次确立为 Deactivated 状态，WindowServer 重新执行隐藏；
   - 紧接着 500ms 后，`BrainManager` 触发 `spaceChanged` 钩子调用 Hammerspoon 的焦点锚定（`hs.window.desktop():focus()` / `app:hide()`），进一步锁死了失焦状态。
3. **窗口层级同级竞争与全屏过滤**：
   - 系统 `NSStatusBarWindow` 与 `ControlCenter` 的层级就是 `.statusBar` (`25`)。同级窗口在 Space 切换刷新时极易被系统状态栏遮挡；
   - 未包含 `.fullScreenAuxiliary` 的窗口在进入 Full-Screen Space 时会被系统 WindowServer 判定为非全屏辅助窗口而直接屏蔽。

---

## 4. 绝对不要做什么

1. **绝对不要**在后台常驻 Accessory 应用中使用未关闭 `hidesOnDeactivate` 的 `NSPanel` 做状态栏覆盖，**必须**显式设置：
   ```swift
   panel.hidesOnDeactivate = false
   panel.canHide = false
   ```
2. **绝对不要**将状态栏覆盖窗口层级设为同级的 `.statusBar` (`25`)，**必须**提升至高于状态栏但低于 Popover (`101`) 的安全层级：
   ```swift
   panel.level = NSWindow.Level(rawValue: Int(NSWindow.Level.mainMenu.rawValue) + 3) // 27
   ```
3. **绝对不要**遗漏 `.fullScreenAuxiliary` 和 `CGSSpace` 绑定：
   ```swift
   panel.collectionBehavior = [.stationary, .ignoresCycle, .fullScreenAuxiliary]
   NotchSpaceManager.shared.notchSpace.windows.insert(panel)
   ```
4. **绝对不要**只依赖 `orderFront(nil)`，针对后台面板必须使用 `orderFrontRegardless()`；并在 `activeSpaceDidChangeNotification` 触发时加上 `+0.55s` 防抖二次刷新，以彻底覆盖 macOS 动画及焦点锚定延迟。
