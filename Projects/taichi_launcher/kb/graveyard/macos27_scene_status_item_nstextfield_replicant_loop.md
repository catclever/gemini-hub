---
title: macOS 27+ 多屏 NSSceneStatusItem 禁止挂载 NSTextField 子视图（92.5% CPU 自激死循环）
description: 记录 macOS 27+ 多屏模式下 NSSceneStatusItem.button 内挂载 NSTextField 引发 setAppearance
  -> _windowNeedsReplicantUpdate 自激 92.5% CPU 死循环的机理与禁止事项。
date: '2026-11-30'
---

# macOS 27+ 多屏 `NSSceneStatusItem` 禁止在 `statusItem.button` 内挂载 `NSTextField`/子视图

## 1. 试图解决什么问题
在 macOS 27 (`NSSceneStatusItem` / `MenuBarAgent`) 下，由于 `button.window.frame.height == 0` 导致旧的 `Floating Overlay NSPanel` 脱屏，尝试直接在 `statusItem.button` 内部挂载 `PassThroughView` (`clipView`) + `PassThroughTextField` (`NSTextField`) 子视图，并以 `0.1s` 定时器修改 `lyricLabel.frame.origin.x` 实现状态栏歌词跑马灯。

## 2. 为什么在单屏下看似正常，多屏下却瞬间爆发 92.5% CPU 死循环
1. **单屏假象**：单屏时 `NSSceneStatusItem._replicants == nil`，AppKit 不走 `_redrawReplicantSnapshot:sourceView:`，实测仅约 1% CPU。
2. **多屏激活 Replicant 自激死循环**：接上外接显示器后，macOS 27 仍调用 `-[NSStatusItem _updateReplicants]` -> `-[NSStatusItem _redrawReplicantSnapshot:sourceView:]` 为副屏镜像菜单栏：
   - `_redrawReplicantSnapshot` 内部会调用 `[sourceView setAppearance:]` 传播到子视图 `NSTextField` (`textColor = .labelColor`)；
   - `NSTextField` 在 `_viewDidChangeAppearance:` 中调用 `setNeedsDisplayInRect:` -> 触发 `NSStatusBarWindow._viewHierarchyDidUpdate` -> **`-[NSStatusItem _windowNeedsReplicantUpdate:]`**；
   - 同时触发 `NSStatusBarWindow` 的 `NSISEngine` AutoLayout 约束求解与 `NSStatusItemScene updateSettings:transition:` XPC 通信；
   - 快照渲染流程自己在最后关掉 `disableReplicantDirtying` 后又把自己标脏并立即预约下一次 `_updateReplicants`，导致主线程 **830/830 采样点 100% 忙碌（0 休眠）**、`TaiChi` 92.5% CPU、`WindowServer` 41.7% CPU、`MenuBarAgent` 18.0% CPU。

## 3. 绝对不要做什么
1. **绝对不要**在 macOS 27+ 多屏环境中往 `NSSceneStatusItem.button` 内部添加 `NSTextField` 或任何动态移动的 `NSView` 子视图，也**绝对不要**设置 `button.postsFrameChangedNotifications = true`。
2. **绝对不要**用懒加载 `NSImage(size:flipped:drawingHandler:)` 替代静态位图，因为每次 Replicant 快照都会重新触发 `drawingHandler` 内的 CoreText 排版。
3. **正确做法**：彻底清空 `button.subviews`，在切句时用 CoreText 预先光栅化整行歌词到 2x `CGImage`，滚动时裁剪视口为具体 `NSImage(cgImage:size:)`（`isTemplate = true`）直接赋给 `button.image`。
