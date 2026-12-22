---
id: mac_kavita_webkit_shell_009
title: AiEbookApp 重构：WKWebView 内嵌 Kavita 阅读壳与 rclone 书库管理双模式
status: completed
priority: medium
tags:
- mac
- swift
- webkit
- kavita
session: conversation://bc6171c5-9d96-41c6-af22-c982ebd2c62d
---

### 目标
将 `AiEbookApp` 重构为“Kavita WebKit 阅读壳 + 本地 rclone 书库管理与 EPUB 处理”双模式原生 Mac 应用。

### 前置依赖
- `pve_kavita_mount_and_deploy`（提供可访问的 Kavita 服务地址）
- `mac_aiebook_env_fix_and_slimming`（移除旧版内嵌 `foliate-js` 后的干净工程底座）

### 关键技术要点（参考 `kb/architecture_v2_pve_kavita.md`）
- 新增可配置的 Kavita 服务地址与 API Key 设置项（`@AppStorage`），使用 `WKWebView` 加载 PVE Kavita Web UI，配置持久化 `WKWebsiteDataStore` 保持登录态。
- 支持沉浸无标题栏窗口与自定义 CSS 注入（`WKUserScript`）微调 Kavita 网页顶部留白/视觉风格。
- 保留侧边导航/模式切换：一键在“Kavita 阅读”与“本地 `rclone` 书库管理 / EPUB 流水线工具 / AI 脚本工作台”之间切换；EPUB 工具写回原文件后提供快捷触发 Kavita 扫盘按钮（调用 Kavita REST API）。

### 验收标准
1. `AiEbookApp` 可稳定打开 PVE 上的 Kavita，重启 App 后无需重复登录。
2. 书库管理模式正常挂载本地 `rclone` 的 `CyberData/books` 目录并运行 EPUB 工具。
3. `swift build` 编译通过并完成实机打开验证。

### 新增需求补充（2026-12-18）
- **启动自动单向同步 OneDrive -> PVE**：在 `AiEbookApp` 启动时（及管理面板提供手动按钮），在后台静默执行 `/Users/kael/Projects/ai-ebook/scripts/sync_onedrive_to_pve.sh --auto`（自带 PVE 可达性 3s 快速检测、文件锁与 300s 冷却保护，只增量写入 `/books/onedrive/`，不触碰 `/books/zlibrary/`），并在 UI 展示最近同步状态。

## 验证结论
1. **质量与功能验证**：
   - Swift 6 编译检查（复用 `dev` 子代理实测）：`DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer ... swift build --disable-sandbox` 退出码 `0`，耗时 `3.79s`，`AiEbookApp-product` 目标零错误零警告编译通过。
   - 新增核心模块：
     - `Services/KavitaService.swift`（默认 `http://172.16.51.7:5151` / `5152`，支持 `/api/Plugin/authenticate` -> `/api/Library/scan-all` 全库扫盘）
     - `Services/OneDriveSyncService.swift`（启动静默执行 `scripts/sync_onedrive_to_pve.sh --auto`，支持手动触发与冷却/PVE 离线识别）
     - `Views/WebShellView.swift`（`WKWebView` + `WKWebsiteDataStore.default()` 持久化登录态、可选 macOS CSS 注入、导航与离线重试）
     - `Views/AppSettingsView.swift` & `ContentView.swift`（双模式侧边栏、`ZStack` 保活切换、保留 `#008` 延后前的全部既有本地管理/工具/阅读器模块）
2. **交付与环境流向**：
   - 产物路径：`/Users/kael/Projects/ai-ebook/AiEbookApp/.build/debug/AiEbookApp`
   - 待公主实机运行验证 Kavita 登录保持、Z-Lib 同步页切换、启动自动同步 OneDrive 与扫盘按钮后正式结单。

### 实机反馈修复与主题色统一（2026-12-18）
- **键盘无法输入修复**：在 `AiEbookApp.swift` 补充 `AppDelegate` 调用 `NSApplication.shared.setActivationPolicy(.regular)` + `activate(ignoringOtherApps: true)` + `makeKeyAndOrderFront(nil)`，并在 `Views/WebShellView.swift` 新增 `FocusableWebView` 在点击时自动切回 First Responder，解决裸可执行文件启动时按键落空问题。
- **工程主题色 `#E06C75` 统一**：新增 `Theme/AppTheme.swift`（`#E06C75` 珊瑚粉、`#E9969D` 柔粉、`#D7424D` 深粉、`#83E37B` 薄荷绿），同步应用至 SwiftUI 全局 `.tint` / 侧边栏 / 工具栏 / 设置页，并通过 Kavita CSS 变量注入（`--primary-color` 等）将内嵌 Kavita 网页主色同步切换为 `#E06C75`。
- **重编验证**：Xcode 工具链 `swift build` 退出码 `0`（`Build complete! (5.26秒)`）。

### 侧边栏与默认页微调（2026-12-18）
- 默认首页改为 `"library"`（**本地书架**）。
- 新增侧边栏收起/展开控制（`NavigationSplitView(columnVisibility: $columnVisibility)`），并在菜单栏绑定全局快捷键 **`⌘\`**（`CommandGroup(after: .sidebar)`），支持在 WebKit 获得焦点时直接按键收起/展开。
- 在 `Theme/AppTheme.swift` 新增浅灰粉色 `dustyRose`（`#CFA3A8`, opacity `0.80`），应用至未选中侧边栏项图标。
- 重编验证：Xcode 工具链 `swift build` 退出码 `0`（`Build complete! (3.72秒)`）。

### 侧边栏精简与主入口强化（2026-12-18）
- 顶部改用无标题分组依次放置三个放大主入口：**本地书架** -> **Kavita 阅读** -> **Z-Library**（字号 `14.5pt`、图标 `15.5pt`、`4pt` 垂直间距）。
- 下方工具分组收口为“工具与加工”，系统分组保持“服务设置”。
- 重编验证：Xcode 工具链 `swift build` 退出码 `0`（`Build complete! (3.16秒)`）。

### 名称精简与本地书架直跳 Kavita（2026-12-18）
- 侧边栏 `"Kavita 阅读"` 精简为 `"Kavita"`；移除 `LibraryView` 顶栏多余的 Kavita 扫盘按钮。
- 在 `Services/KavitaService.swift` 新增 `findBookSeriesURL(title:filenames:)`（对接 `/api/Search/search`，多候选词降级匹配并拼装 `/library/{libraryId}/series/{seriesId}`）。
- 在 `BookDetailView` 新增显著的 **“在 Kavita 中阅读”** 按钮，点击后自动匹配 PVE Kavita 书目、跳转至对应网页端位置并切回 `Kavita` 标签页；同时保留原本地 `Read` 按钮作为 `.mobi`/`.azw3` 或离线兜底。
- 重编验证：Xcode 工具链 `swift build` 退出码 `0`（`Build complete! (3.45秒)`）。

### Kavita 直跳 Continue 阅读页与双向进度同步（2026-12-18）
- `Services/KavitaService.swift` 新增 `KavitaBookMatch`、`resolveBookInKavita()`（联合 `/api/Search/search` 与 `/api/Reader/continue-point` 按 `MangaFormat` 直出 `/book/{chapterId}` / `/pdf/{chapterId}` / `/manga/{chapterId}` 阅读页 URL）以及 `pushLocalProgress()`（`GET /api/Series/volumes` + `POST /api/Reader/progress`）。
- `BookDetailView` 点击 **“在 Kavita 中阅读”** 直接跳入 Kavita 正文阅读视图（旁附可选“详情页”入口）；进入详情页时自动从 Kavita 拉取非零页数进度更新至本地书架，若 Kavita 为 0 页且本地有历史进度则显示 **“将本地进度同步到 Kavita”** 快捷按钮。
- 重编验证：Xcode 工具链 `swift build` 退出码 `0`（`Build complete! (3.96秒)`）。

### 屏蔽 Kavita `NoSleep.js` 媒体焦点劫持（2026-12-18）
- 根因定位：Kavita 内置 `NoSleep.js` 在 `WKWebView` 缺少 `navigator.wakeLock` 时，会播放隐藏 `<video title="No Sleep">` 导致 macOS Now Playing 劫持 Taichi 音乐播放器。
- 修复方案（`Views/WebShellView.swift`）：配置 `mediaTypesRequiringUserActionForPlayback = .all`，并通过 `.atDocumentStart` 常驻 `WKUserScript` 提供无操作 `navigator.wakeLock` shim 及拦截 `title === 'No Sleep'` 的 `.play()` 调用。
- 重编验证：Xcode 工具链 `swift build` 退出码 `0`（`Build complete! (1.76秒)`）。

### 远端存在性门控与零延迟跳转优化（2026-12-18）
- `BookDetailView` 改为仅在 `.task(id: book.id)` 成功匹配到 `kavitaMatch != nil` 时显示 **“在 Kavita 中阅读”**（及次级“详情页”按钮），检测期间显示轻量匹配状态，远端不存在（如纯 `.mobi`/`.azw3` 或未入库）时隐藏该按钮并提示可使用本地打开。
- 点击 **“在 Kavita 中阅读”** 直接复用已解析的 `match.readerURL` 零延迟跳转正文阅读页。
- 重编验证：Xcode 工具链 `swift build` 退出码 `0`（`Build complete! (3.50秒)`）。
