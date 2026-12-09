# The Graveyard (Negative Knowledge Index)

- [AppKit 无界面应用冷启动弱引用 Delegate 释放与协议唤起静默失效反模式](appkit_cold_launch_weak_delegate.md): 禁止将栈局部 NSApplicationDelegate 赋给 weak app.delegate、禁止跳过本地 build/Glint.app 的 lsregister 注册，以及禁止在 CLI 冷启动场景仅依赖协作式 NSApp.activate()。
- [AppKit NSView.addSubview 与 addSubview:positioned:relativeTo: 互调无限递归栈溢出崩溃](nsview_addsubview_positioned_infinite_recursion.md): 禁止在 NSView 子类的 override addSubview(_:) 中调用 super.addSubview(_:positioned:relativeTo:)，否则在 AppKit 内部互调下必现无限递归 SIGSEGV 栈溢出崩溃；GUI 修复需经 CGWindowList 在屏验证。
