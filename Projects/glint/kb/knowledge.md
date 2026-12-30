# Knowledge Base Index

- [Glint 核心架构与工程规格 (SwiftPM + AppBundle)](architecture_spec.md): Glint 双模网页容器核心架构规格、窗口空间穿透机制、无痕/常驻沙盒策略及 SwiftPM + .app 打包工程结构规范。
- [Glint 构建、打包与协议联调 Playbook](playbook.md): Glint 日常 SwiftPM 编译单测、本地固定代码签名证书配置、Glint.app 打包签名、LaunchServices 协议刷新与命令行唤起实测标准指令集。
- [WebKit 本地代理穿透与可见期动态全局 Esc 热键规范](webkit_proxy_and_hotkey.md): Glint 基于 WKWebsiteDataStore.proxyConfigurations 的本地代理探测与 TUN Fake-IP 规避规范、SafeBrowsing XPC 规避与基于 Carbon RegisterEventHotKey 的可见期动态全局 Esc 键盘秒退机制。
- [Velja 与 macOS 浏览器识别的 Info.plist 双重声明规范](velja_browser_discovery_plist.md): 解释 Velja 通过 https URL 与 public.html 文档类型交集识别浏览器的机制，规范 Glint Info.plist 的 CFBundleDocumentTypes 与 CFBundleURLTypes 声明。
- [全局 Fn+点击抓链与本地固定代码签名规范 (GlobalLinkPickerMonitor)](global_link_picker.md): Glint 全局 Fn+点击 CGEventTap + AX 抓链唤起 Velja 选择器、3s 意图宽限期、Mode B 对齐与本地固定代码签名 TCC 持久化规范。

## ui-appkit

- [macOS 27.2.1 标题栏区自定义控件命中与事件投递规范](macos_titlebar_hit_test_rules.md): macOS 27.2.1 下 .titled + .fullSizeContentView 顶部 32pt 标题栏排除区内自定义 NSView 与 NSScrollView 的命中测试与点击事件投递规范。
