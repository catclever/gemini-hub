---
title: 'AppKit NSView.addSubview 与 addSubview:positioned:relativeTo: 互调无限递归栈溢出崩溃'
description: 禁止在 NSView 子类的 override addSubview(_:) 中调用 super.addSubview(_:positioned:relativeTo:)，否则在
  AppKit 内部互调下必现无限递归 SIGSEGV 栈溢出崩溃；GUI 修复需经 CGWindowList 在屏验证。
date: '2026-11-17'
---

## 故障现象
启动 `Glint.app`（无论通过 `open -a build/Glint.app "https://..."` 还是直接运行二进制）均无窗口弹出，进程在启动 20ms 内静默崩溃退出（退出码 `139` / `SIGSEGV`），系统 `~/Library/Logs/DiagnosticReports/Glint-*.ips` 记录栈保护区溢出（`Stack Guard`，调用栈深达 `54,057` 帧）。

## 根因剖析（反模式警示）
在自定义 `NSView` 子类（`PeekSurfaceView`）中重写了 `override func addSubview(_ view: NSView)`，并在内部调用了：
```swift
super.addSubview(view, positioned: .below, relativeTo: borderOverlayView)
```
在 macOS AppKit（`AppKit 2685.70.102`）底层实现中，`-[NSView addSubview:positioned:relativeTo:]` 内部会回调 `[self addSubview:view]`，从而再次进入子类重写的 `@objc PeekSurfaceView.addSubview(_:)`，形成 `addSubview(_:)` $\leftrightarrow$ `-[NSView addSubview:positioned:relativeTo:]` 无限互调递归直至主线程栈溢出崩溃。

## 标准规避准则
1. **严禁在 `NSView` 子类的 `addSubview(_:)` 重写中调用 `addSubview(_:positioned:relativeTo:)`（反之亦然）**。
2. 当需要固定顶层装饰遮罩（如不响应点击的 `1pt` 描边层 `PeekBorderOverlayView`）始终位于业务内容视图上方时，应在 `init` 中按顺序挂载两个平级子容器：先 `addSubview(contentContainerView)`，再 `addSubview(borderOverlayView)`（无需 `override addSubview`），后续所有业务子视图统一挂载到 `contentContainerView` 内。
3. 所有涉及 GUI 弹窗的修复验收，必须通过 `CGWindowListCopyWindowInfo([.optionOnScreenOnly], kCGNullWindowID)` 实测校验窗口在 WindowServer 中真实上屏（`kCGWindowBounds` / `kCGWindowLayer` / `kCGWindowAlpha`），严禁仅凭 `open -a` 退出码 `0` 推断窗口已弹出。
