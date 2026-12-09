---
id: service_hub_standalone_hud_and_entrypoints_029
title: 系统服务独立悬浮 HUD (Service HUD) 与 TaiChi 端全入口闭环实现
status: completed
completed_at: 2026-12-07T06:12:21.629Z
priority: high
tags:
- service_hub
- hud
- ui
- descartes
session: conversation://29fd48b2-227d-4b2d-9cc2-ede7115b7f64
---

## 任务背景与目标
当前 `SystemServiceManager`、`DescartesHubClient` 及 `LauncherGateway` (`service` 命名空间) + `tai` CLI 后端均已打通，但缺乏 TaiChi 原生前端 UI 入口与主动初始化钩子（目前通过启动器触发 AI 纳管时 `onThought` / `onLog` 仅 `print` 到控制台）。
本任务实现 **独立悬浮 HUD (`ServiceHUD`)** 并补齐设置页、启动预热与启动器联动，形成完整闭环。

---

## 核心技术要求与设计约束

### 1. `SystemServiceManager.swift` 响应式实时状态扩展
- 新增 `@Published` 状态供 HUD 零轮询（Event-Driven）实时订阅：
  - `onboardingStatus`: `.idle` / `.running(dirName: String)` / `.success(String)` / `.failure(String)`
  - `onboardingStreamEntries`: `[DescartesStreamEntry]`（带时间戳、类型 `thought`/`log`/`error`、内容）
  - `serviceLogs`: `[String: [String]]`（在 `appendServiceLog` 同步更新 `@Published` 字典，淘汰私有静态缓存带来的不可观测问题，HUD 隐藏时不产生任何 Timer 轮询）
- `onboardService(...)` 在驱动外部传入的 `onThought`/`onLog`/`completion` 回调同时，自动写入上述 `@Published` 状态，确保无论是 HUD 点击还是 Alfred/`tai` 触发都能实时呈现。
- 提取公共方法 `openWebUI(serviceId: String)` 供 HUD 与 `LauncherGateway` 复用（避免重复逻辑）。

### 2. 独立悬浮窗管理器与视图 (`ServiceHUDWindowManager.swift` + `ServiceHUDView.swift`)
- **NSPanel 架构红线**（严格遵守 `kb/power_optimization_architecture.md`、`kb/macos_space_transition_gotchas.md`、`kb/graveyard/menubar_lyric_space_deactivate_anti_patterns.md`）：
  - 自定义 `ServiceHUDPanel: NSPanel`，覆写 `canBecomeKey -> true`（支持搜索框与端口编辑框输入），`canBecomeMain -> false`。
  - `styleMask: [.nonactivatingPanel, .titled, .closable, .fullSizeContentView]`，隐藏标题栏原生控件使内容透底毛玻璃，支持背景拖拽。
  - `isReleasedWhenClosed = false`，`hidesOnDeactivate = false`（点击打开服务 Web 页面切去浏览器时保持 HUD 稳定，不闪退），`collectionBehavior = [.moveToActiveSpace, .fullScreenAuxiliary, .transient]`，`level = NSWindow.Level(rawValue: NSWindow.Level.mainMenu.rawValue + 3)`。
  - **显隐铁律**：关闭/隐藏时**必须调用 `panel.orderOut(nil)`** 并移除局部 `ESC` 按键监听器，**严禁仅设 `alphaValue = 0`**（防止 WindowServer 后台 GPU 空转合成），也**严禁调用 `NSApp.hide(nil)`**（防止焦点回退引起 macOS Space 切屏拉回）。
- **HUD UI 与交互设计**：
  - **顶部栏**：搜索过滤框、当前 `servicesDirectoryPath` 徽章、刷新扫描按钮、关闭 (`ESC`) 按钮。
  - **主列表区**：
    - 「已纳管服务」：状态圆点（🟢/🟡/🔴/⚪️）、名称、分类标签、可编辑端口（Inline Edit/Popover 调用 `setServicePort`）、操作按钮（启/停、重启、打开 Web UI、查看日志、忽略）。
    - 「待纳管目录」：显示未纳管目录，提供「✨ AI 纳管」与「🚫 忽略」按钮。
  - **右侧/底部按需详情抽屉**：
    - **服务日志模式**：显示指定服务的实时输出日志（终端等宽字体、自动滚动、清空/复制）。
    - **Descartes AI 流模式**：实时渲染 `onboardingStatus` 与 `onboardingStreamEntries`（思考气泡 + 本地工具日志），支持中断取消。
    - **NECP / 局域网连接失败友好诊断**（依据 `kb/graveyard/necp_adhoc_uuid_lan_socket_drop.md`）：当 Hub 地址为局域网 IP 且报连接失败 / `EHOSTUNREACH` 时，直接展示原始错误并附带明确排查提示（建议改用 `ws://127.0.0.1:8089` 本地端口隧道，或检查系统设置「本地网络」权限）。

### 3. 全入口联动补齐
- **`LauncherGateway.swift` (`ServiceLauncherHandler`)**：
  - 增加 `service:hud` 动作：呼出 `ServiceHUDWindowManager.shared.show()`；在 `handleFilter` 列表顶部/搜索 `hud`/`面板` 时提供「🖥️ 打开 Service Hub 独立面板」条目。
  - `service:onboard:<dir>` 被触发时，同步调用 `ServiceHUDWindowManager.shared.showOnboardingStream(for: targetDirURL)` 自动弹窗呈现实时 AI 思考流。
  - `service:open:<id>` 复用 `SystemServiceManager.shared.openWebUI(serviceId:)`。
- **`SettingsView.swift` (`SystemSettingsTab`)**：
  - 在「底层服务配置」区域增加 `系统服务根目录`（`servicesDirectoryPath`）、`Descartes Hub 地址`（`descartesHubURL`）配置框（含 `127.0.0.1` 隧道提示）及「打开 Service Hub 面板」按钮。
- **`TaiChi.swift` (`AppDelegate.applicationDidFinishLaunching`)**：
  - 主动初始化 `_ = SystemServiceManager.shared`，确保 App 启动即扫描服务并注册退出清理钩子。

---

## 参考知识库路径
- `/Users/kael/.gemini/Projects/taichi_launcher/kb/power_optimization_architecture.md`
- `/Users/kael/.gemini/Projects/taichi_launcher/kb/macos_space_transition_gotchas.md`
- `/Users/kael/.gemini/Projects/taichi_launcher/kb/graveyard/menubar_lyric_space_deactivate_anti_patterns.md`
- `/Users/kael/.gemini/Projects/taichi_launcher/kb/graveyard/necp_adhoc_uuid_lan_socket_drop.md`

---

## 验收计划
1. `swift build` 在 Swift 6 严格并发模式下零错误编译通过（不自动运行 `build_app.sh` 重启进程）。
2. 通过 curl 测试 `/api/launcher/filter?q=service` 包含独立 HUD 入口项，且代码逻辑涵盖 `orderOut(nil)`、无闲置 Timer、`canBecomeKey = true` 等全部合规审计点。

## 验证结论（等待用户实机验收）
1. **质量验证 (Quality Verification)**：
   - Dev 阶段对 6 个草稿文件连同全量 44 个 Swift 源码文件执行了 Swift 6 (`-swift-version 6 -target arm64-apple-macosx13.0`) 全量类型检查，0 错误通过。
   - Merger 合并完成后，在工作区根目录执行 `swift build`（Swift 6 模式），**9.67s 构建通过，0 错误且新增/修改文件零新增警告**。
2. **交付追踪 (Delivery Trace)**：
   - 新增：[`ServiceHUDWindowManager.swift`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/ServiceHUDWindowManager.swift)、[`ServiceHUDView.swift`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/ServiceHUDView.swift)
   - 修改（已保留 `.bak` 备份）：[`SystemServiceManager.swift`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/SystemServiceManager.swift)、[`LauncherGateway.swift`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/LauncherGateway.swift)、[`SettingsView.swift`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/SettingsView.swift)、[`TaiChi.swift`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/TaiChi.swift)
   - `dev` 子代理 (`3e38500a-7978-45b1-b81e-3af50024718a`) 处于挂起待命状态，等待公主实机编译打包重启验证反馈。

### 返工迭代验证记录（不透明高对比 HUD + 外部运行进程识别）
1. **质量验证 (Quality Verification)**：
   - `dev` 完成 `ExternalProcessDetector` 单元测试（覆盖 `p83237` + `n*:8000` + `cwd=/Users/kael/Library/Services/hf-model-manager` + `.venv/bin/python main.py` 匹配、端口+入口匹配、无端口后台守护进程匹配及负向测试）与 Swift 6 全量类型检查，0 错误通过。
   - 合并后执行 `bash build_app.sh` 全量构建、AppIcon 生成与打包签名成功（`Build complete! (3.45秒)`）。
2. **交付追踪 (Delivery Trace)**：
   - 更新文件：[`SystemServiceModels.swift`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/SystemServiceModels.swift)、[`SystemServiceManager.swift`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/SystemServiceManager.swift)、[`ServiceHUDView.swift`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/ServiceHUDView.swift)、[`LauncherGateway.swift`](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/LauncherGateway.swift)，产物已写入 [`TaiChi.app`](file:///Users/kael/Projects/taichi_launcher/TaiChi.app)。
