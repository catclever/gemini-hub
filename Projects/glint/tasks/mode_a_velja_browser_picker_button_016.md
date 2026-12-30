---
id: mode_a_velja_browser_picker_button_016
title: Mode A 顶栏新增 Velja 浏览器选择按钮与即选即毁闭环
status: completed
completed_at: 2026-12-30T07:58:23.891Z
priority: medium
tags:
- mode-a
- velja
- handoff
- ui
session: 72989683-89d1-4259-bc80-4a28605809f3
---

# Mode A 顶栏新增 Velja 浏览器选择按钮与即选即毁闭环

## 任务目标与背景
Mode A (PeekPanel) 顶栏右侧新增浏览器选择按钮与 ⌥⌘O 快捷键：触发 Velja 的交互式浏览器选择器 (velja://open?url=<encoded>&prompt，等同 Option+点击链接)，并在唤起后立即销毁当前 Glint Mode A 面板 (dismiss(restoreFocus: false))；未安装 Velja 时降级为原生外置浏览器 NSMenu。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 实现变更
- [BrowserHandoff.swift](file:///Users/kael/Projects/glint/Sources/GlintCore/BrowserHandoff.swift)：新增 `veljaBundleID` (`com.sindresorhus.Velja`)、`veljaPromptURL(for:)`（构造保留嵌套 query/fragment 编码的 `velja://open?url=<encoded>&prompt`）、`isVeljaInstalled()`、`openInVeljaPrompt(_:)`、`openInBrowser(_:applicationURL:activate:)` 与 `availableExternalBrowsers(for:)`（过滤 Glint/Velja 并按 bundle ID 去重）。
- [PeekHeaderView.swift](file:///Users/kael/Projects/glint/Sources/Glint/PeekHeaderView.swift)：顶栏右侧新增 `22×20pt` 图标按钮 `browserPickerButton`（SF Symbol `arrow.up.forward.app`，悬浮态电弧青描边与着色，tooltip `选择浏览器打开 (⌥⌘O)`），调整 `statusBadgeContainer` 约束避让按钮，并修正 `hitTest(_:)` 透传按钮点击/悬停事件同时保留顶栏其余区域拖拽与完整 URL tooltip。
- [PeekWindowController.swift](file:///Users/kael/Projects/glint/Sources/Glint/PeekWindowController.swift)：绑定按钮回调与 `⌥⌘O` 快捷键触发 `triggerBrowserPicker(anchorView:)`；唤起 Velja 选择器成功（`.opened`）后立即调用 `dismiss(restoreFocus: false)` 销毁当前 Mode A 面板与 `WKWebView` 进程；若未安装 Velja 则降级弹出外置浏览器 `NSMenu`。
- [URLRouterTests.swift](file:///Users/kael/Projects/glint/Tests/GlintTests/URLRouterTests.swift)：补充 4 个单元测试覆盖 `veljaPromptURL(for:)`、`openInVeljaPrompt(_:)`、`openInBrowser(_:applicationURL:activate:)` 与 `availableExternalBrowsers(for:)`。

## 验证结论
- 质量验证：`DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer CLANG_MODULE_CACHE_PATH=/tmp/glint-clang-cache swift test --disable-sandbox` 执行全部 89 项单元测试通过（`Executed 89 tests, with 0 failures (0 unexpected)`，含新增 4 项 `BrowserHandoff` 单测）。
- 交付状态：`bash scripts/build_app.sh --release --install` 编译 Release 产物成功，已安装至 `/Applications/Glint.app` 并完成 LaunchServices 注册（`Done: /Applications/Glint.app (cleaned up local build bundle)`）。待公主实机点击顶栏按钮或按 `⌥⌘O` 验收 Velja 弹窗与销毁闭环。

## 补充修复（Velja 识别 Glint 与 Fn+点击注释校准）
- [Info.plist](file:///Users/kael/Projects/glint/Resources/Info.plist)：新增 `CFBundleDocumentTypes`（`public.html`、`public.xhtml`，`CFBundleTypeRole = Viewer`，`LSHandlerRank = Default`），并为 `http`/`https` URL 类型补充 `LSHandlerRank = Default`，解决 Velja 因同时校验 `https://` 与 `public.html` 交集而看不到 Glint 的问题。
- [BrowserHandoff.swift](file:///Users/kael/Projects/glint/Sources/GlintCore/BrowserHandoff.swift)、[PeekHeaderView.swift](file:///Users/kael/Projects/glint/Sources/Glint/PeekHeaderView.swift)：将文档注释中的 `Option + Click` 校准为 `Fn + Click`。
- **补充实测验证**：
  - `plutil -lint Resources/Info.plist`：`Resources/Info.plist: OK`。
  - `bash scripts/build_app.sh --release --install`：成功重新打包安装至 `/Applications/Glint.app` 并刷新 `lsregister`。
  - `NSWorkspace.shared.urlsForApplications` 实测：`inHttps: true inHtml: true inIntersection: true`。

## 交互改版与全局主力浏览器切换（Chrome + Fn+Click + 顶栏域名点击区）
- [PeekHeaderView.swift](file:///Users/kael/Projects/glint/Sources/Glint/PeekHeaderView.swift)：移除右上角独立按钮，将居中的 `🔒 域名` 区域改造为 `PeekHeaderDomainRegionView`（默认无框保持极简，悬停显示电弧青柔和胶囊与小手光标；轻点触发 Velja 选择器并销毁 Mode A，拖拽距离 `>= 4pt` 或拖动顶栏其余区域仍可移动窗口）。
- [PeekWindowController.swift](file:///Users/kael/Projects/glint/Sources/Glint/PeekWindowController.swift)：
  - 网页内 `Fn + 左键点击` 链接（含 `target="_blank"`）拦截并剥离追踪参数后唤起 Velja 选择器，**保持当前 Mode A 面板打开**（`dismissOnOpen: false`）。
  - `⌘ + 左键点击` 与 `⌘O` / `⌘Return` 均改由 `GlintConfig.load().mainBrowserBundleId` 动态读取主力浏览器，并将错误浮层提示改为 `"⌘R Retry   ·   ⌘O Open in Browser   ·   Esc Close"`。
- [config.json](file:///Users/kael/.config/glint/config.json)：将 `mainBrowserBundleId` 统一切换为 `"com.google.Chrome"`。
- [URLRouterTests.swift](file:///Users/kael/Projects/glint/Tests/GlintTests/URLRouterTests.swift)：新增 `testBrowserHandoffOpensChromeInBackgroundWhenConfiguredAsMainBrowser`。

## 补充验证结论
- 质量验证：`DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer CLANG_MODULE_CACHE_PATH=/tmp/glint-clang-cache swift test --disable-sandbox` 全部 **98** 项单元测试通过（`Executed 98 tests, with 0 failures (0 unexpected)`）。
- 交付状态：`bash scripts/build_app.sh --release --install` 编译 Release 并安装注册至 `/Applications/Glint.app` 成功（`Done: /Applications/Glint.app (cleaned up local build bundle)`）。

## 交互微调（顶栏直接点击 = 主力浏览器晋升，Fn+点击 = Velja 选择器）
- [PeekHeaderView.swift](file:///Users/kael/Projects/glint/Sources/Glint/PeekHeaderView.swift)：`PeekHeaderDomainRegionView.mouseUp(with:)` 检测 `.function` / `CGEventSource.flagsState(.combinedSessionState).contains(.maskSecondaryFn)` 并通过 `onDomainRegionClick(isFnPressed, anchorView)` 回传；更新悬停提示为 `"点击用主力浏览器打开 (⌘O) · Fn+点击通过 Velja 选择浏览器 (⌥⌘O)"`。
- [PeekWindowController.swift](file:///Users/kael/Projects/glint/Sources/Glint/PeekWindowController.swift)：抽取 `promoteCurrentPageToMainBrowser()` 供 `⌘O`/`⌘Return` 与「直接点击顶栏域名」复用（在前台打开主力浏览器并销毁 Mode A）；`Fn + 点击` 顶栏域名或按 `⌥⌘O` 时唤起 Velja 选择器并销毁 Mode A。
- **验证**：`DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer CLANG_MODULE_CACHE_PATH=/tmp/glint-clang-cache swift test --disable-sandbox` 全部 **98** 项单元测试通过；`bash scripts/build_app.sh --release --install` 安装 `/Applications/Glint.app` 成功。
