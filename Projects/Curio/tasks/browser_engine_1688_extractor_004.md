---
id: browser_engine_1688_extractor_004
title: 'Task 3: 实现 WKWebView 逛页内核与 1688/淘宝旁路提取器'
status: completed
priority: high
tags:
- phase1
- browser
- wkwebview
- '1688'
session: null
---

# Task 3: 实现 WKWebView 逛页内核与 1688/淘宝旁路提取器

## 变更概述
- 实现 `CapturedPagePayload`（含 `CapturedNetworkTransport` 与兼容中文单位/百分比的弹性解码）。
- 实现 `BrowserCaptureScript`（`.atDocumentStart` 零额外请求被动包裹 `fetch`、`XMLHttpRequest` 与阿里系 `mtop` JSONP 回调存入环形缓冲，按需抽取 DOM 标题/SKU/价格/运费/起批量/店铺字段/懒加载详情图与 `__INIT_DATA` / `__INITIAL_STATE__` / `g_config` 首屏注水对象）。
- 实现 `EcommerceExtractor`（支持 `1688` / `taobao` / `tmall` / `jd` 平台识别、防伪造域名校验、商品 ID 解析、1688 双形态 `__INIT_DATA` + 淘宝 `mtop` JSONP `apiStack` + DOM 兜底混合解析、主图 CDN 尺寸后缀还原及 `<300px` 详情图过滤）。
- 实现 `BrowserSessionManager` 与 `CurioWebView`（固定 UUID `WKWebsiteDataStore` 保活登录、Safari `605.1.15` UA、弱引用消息代理、`WKUIDelegate` 多标签页接管 `target="_blank"` 与 1688 图搜、`1688/淘宝/天猫/京东` 快捷入口与 `captureActivePage()`）。
- 编写 `BrowserExtractorTests.swift` 离线夹具与 `JavaScriptCore` 脚本实跑单测。

## 验证结论
- **质量与功能验证**：
  - `swift build`（`CurioCore` & `CurioApp`）：`Build complete! (6.25秒)`，退出码 `0`，零 Swift 错误与警告。
  - `swift test --filter BrowserExtractorTests`：退出码 `0`，`Suite "Browser Extractor & Capture Script Tests" passed after 0.006 seconds.`（8/8 通过，含 `JSContext` 端到端脚本拦截与组件化 `__INIT_DATA` 验证）。
- **交付与环境流向**：
  - 新增文件：`Sources/CurioCore/Browser/{CapturedPagePayload,BrowserCaptureScript,EcommerceExtractor}.swift`、`Sources/CurioApp/Browser/{BrowserSessionManager,CurioWebView}.swift`、`Tests/CurioCoreTests/BrowserExtractorTests.swift`。
