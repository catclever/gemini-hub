---
title: 状态栏歌词悬浮窗全生命周期与跨Space架构规范
description: macOS 状态栏歌词悬浮穿透窗全生命周期管理、失焦保活、Space 跨屏同步与全屏辅助规范。
date: '2026-11-12'
---

# macOS 状态栏歌词悬浮窗全生命周期与跨 Space 架构规范

## 1. 悬浮窗基础属性与保活规范 (Critical)
状态栏透明穿透悬浮窗（Floating Overlay `NSPanel`）必须满足以下四个物理硬性约束：
1. **失焦防隐身**：
   - AppKit 的 `NSPanel` 默认 `hidesOnDeactivate = true`。作为 Accessory/LSUIElement 后台应用，一旦前台发生应用切换或弹出 Popover，窗口会被系统强行隐藏。
   - 必须在初始化时显式设置：
     ```swift
     panel.hidesOnDeactivate = false
     panel.canHide = false
     ```
2. **窗口层级防遮挡**：
   - 严禁设置为与系统状态栏同级的 `.statusBar` (`25`)；
   - 统一提升为与灵动岛一致的 `mainMenu + 3` (`27`)，高于系统菜单栏，但远低于播控弹窗 `NSPopover` 的 `.popUpMenu` (`101`)。
3. **Space 与全屏多桌面穿透**：
   - 必须配置 `.fullScreenAuxiliary`，使悬浮窗在全屏应用桌面依然保持可见；
   - 必须注册进 `NotchSpaceManager.shared.notchSpace`（系统级最高优先级 `CGSSpace`），确保在 Space 切换完成后保持强力绑定：
     ```swift
     panel.collectionBehavior = [.stationary, .ignoresCycle, .fullScreenAuxiliary]
     NotchSpaceManager.shared.notchSpace.windows.insert(panel)
     ```
4. **强行置顶方法**：
   - 统一使用 `overlay.orderFrontRegardless()` 替代 `orderFront(nil)`，确保后台进程的窗口无需激活即可直接置顶呈现。

---

## 2. 状态机流转与生命周期事件管线

### 2.1 停止态完全回收机制
- 当媒体进入 `.stopped`（暂停超时 10 分钟或退出播放器）时：
  ```swift
  NotchSpaceManager.shared.notchSpace.windows.remove(overlay)
  overlay.orderOut(nil)
  ```
  彻底移出 `CGSSpace` 并注销合成，状态栏回退为原生常驻音符 `♪`，保证零合成与零待机消耗。

### 2.2 跨 Space 与多屏动态同步时序
在 Space 切换时，macOS 会经历：
1. `t = 0ms`: 开始手势或切屏，发送 `NSWorkspace.activeSpaceDidChangeNotification`；
2. `t ≈ 350ms`: 系统切屏过渡动画完成，目标 Space 窗口获取焦点；
3. `t ≈ 500ms`: `BrainManager` 切屏防抖锁释放，调用 Hammerspoon `hideAppIfOnScreen` 触发焦点锚定；
4. `t = 550ms`: 状态栏歌词二次校准防抖定时器触发，执行最终的坐标与层级锁定。

必须监听以下通知并执行双阶段校准：
```swift
// 1. 系统切屏通知立即同步
syncOverlayOnTransition()

// 2. 延迟 550ms 二次校准，覆盖系统动画与焦点锚定
spaceSyncWorkItem?.cancel()
let work = DispatchWorkItem { [weak self] in
    Task { @MainActor in
        self?.syncOverlayOnTransition()
    }
}
spaceSyncWorkItem = work
DispatchQueue.main.asyncAfter(deadline: .now() + 0.55, execute: work)
```

---

## 3. 尺寸与坐标系安全对齐规范
1. **消除初始 `.zero` 垂直裁剪**：
   - 动态更新 `updateOverlayPosition()` 时，使用 `cv.bounds.height > 0 ? cv.bounds.height : 24`，并取整计算 `floor((containerHeight - lbl.frame.height) / 2.0)`，防止布局未完成时 `origin.y` 计算为负数被 `masksToBounds` 裁剪；
2. **多显示器状态栏宿主跟随**：
   - 动态监听宿主窗口 `statusItem.button.window` 的 `didMoveNotification`、`didResizeNotification` 与 `didChangeScreenNotification`，实现菜单栏在多屏之间漂移时的绝对坐标无缝镜像。
