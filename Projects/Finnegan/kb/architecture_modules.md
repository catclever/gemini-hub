---
title: Finnegan 双模可插拔与微内核封版架构设计 (Host Freeze v1.0)
description: Finnegan 微内核封版架构（Host Freeze v1.0）：Card.Meta 无损透传、CaptureProvider 动态
  :前缀录入、ExternalCardHost 框架无关 UI 沙箱与免重启热重载机制
date: '2026-11-17'
---

# Finnegan 双模可插拔与微内核封版架构设计 (Host Freeze v1.0)

## 1. 架构定位与设计原则

Finnegan 采用**微内核宇宙基座（Host Freeze v1.0）+ 双模同构插件（Built-in `=y` & External `=m`）**架构：
- **`Finnegan.app` 固化基座（慢速演进层）**：只负责“宇宙物理定律”——3D 景深与视差、重力半衰期、OmniBar 核心交互、全文检索、本地 Markdown 监视器与主题星轨。打包安装后无需因新业务模块而重装。
- **零反向依赖（Zero Core-to-Module Coupling）**：`package main` 与 `Finnegan/core/*` 严禁直接 `import` 任何模块子包（通过 `go list -f '{{.Deps}}' .` 强制校验）。
- **内置与外部同构共存**：
  - **Built-in (`=y`, `modules/*`)**：`atproto`、`bugu`、`diary`、`geo` 编译进主程序。
  - **External (`=m`, `<home>/.finnegan/plugins/`)**：独立单文件 `<name>.plugin`（如 `curio.plugin`，源码位于 `plugins/curio/`）或目录插件（`plugin.yml`），支持运行时免重启热加载、热替换与卸载优雅回退。

---

## 2. Host Freeze v1.0 五大核心扩展原语

### 2.1 开放卡片元数据无损透传槽 (`Card.Meta`)
- 后端 `Card`（`cards.go`）、`BabelCard`（`core/models/babel.go`）与前端 `CosmicCard`（`frontend/src/types/card.ts`）均包含通用扩展槽 `Meta map[string]interface{}`（前端 `meta?: Record<string, any>`）。
- `ParseCardFile`（`storage.go`）解析 Markdown YAML Frontmatter 时，自动剥离核心保留键，将任意插件自定义字段（如 `brand`、`price`、`platform`、`intent`、`snapshotPath`、`isbn`、`rating`）无损透传至 `Card.Meta`；`PromoteToLocal` 与 `CaptureModuleCard` 落盘时亦原样内联写回 YAML Frontmatter。

### 2.2 声明式 `:前缀` 卡片录入管道 (`CardTypeSpec` & `CaptureProvider`)
- `CardTypeSpec`（`core/module/manifest.go`）支持声明：`type`、`name`、`description`、`icon`、`prefix`（如 `":curio"`）、`submitLabel`（如 `"标本入库"`）、`badgeColor`、`selectable`、`customElementTag`、`shellStyle`、`uiEntry`。
- 模块实现 `CaptureProvider`（外部插件响应 `"method": "capture_card"` 请求）：
  - 前端 `OmniBar.svelte` 与 `TopActionBanner.svelte` 动态读取所有激活模块的 `CardTypeSpec`，零硬编码生成 `:` 下拉菜单、顶部徽章提示与 `⌘+↵` 提交路由。
  - 提交时调用 Wails 绑定 `App.CaptureModuleCard(cardType, text, images, extraMeta)`，基座将文本、标签、线程引用与图片载荷转发给对应插件，并将插件返回的 `CaptureResult`（含 `meta`）统一通过 `GlobalWatcher.WriteFile` 写入 `<home>/Scattering/<timestamp>-<slug>.<type>.md` 并广播 `EventThoughtCaptured`。

### 2.3 框架无关的外部卡片 UI 沙箱 (`ExternalCardHost.svelte`)
- 彻底解除外部 `ui.js` 对主包 Svelte 内部实例栈的耦合，支持两种标准长寿协议：
  1. **Mount Adapter 协议**：ESM 默认导出 `{ mount(container, props, host) }`（返回 `{ update(nextProps), destroy() }`）。
  2. **Web Component 协议**：通过 `customElementTag` 挂载标准 Custom Element。
- 宿主向插件 UI 注入标准 `host` 能力包：`openURL(urlOrPath)`、`emitTagClick(tag)`、`executeAction(actionId, payload)`、`resolveAssetUrl(img)`。
- 当外部 `.plugin` 被移走时，`cardRegistry.ts` 自动注销其卡片类型，舞台上已有的该类型历史卡片实时安全降级为 `ThoughtCardBody` 展示，数据零丢失。

### 2.4 插件环境变量上下文注入
- `ExternalModule`（`core/module/external_bridge.go`）在每次拉起子进程时自动注入：
  - `FINNEGAN_HOME`：当前生效的 Finnegan 数据根目录（如 `~/Documents/Finnegan`）。
  - `FINNEGAN_PLUGIN_DATA_DIR`：插件私有持久化目录 `<home>/.finnegan/data/<plugin_name>`（自动创建）。

### 2.5 免重启实时热重载 (`ReloadExternalPlugins` & `/reload`)
- 后端提供 `module.ResetExternalPlugins()`（保留内置模块快照并清理已移除外部插件）与 `App.ReloadExternalPlugins()` Wails 绑定。
- 内置系统斜杠命令 `/reload`（`system:reload_plugins`）与针对 `<home>/.finnegan/plugins/` 的 `fsnotify` 防抖监听器（400ms）：一旦 `.plugin` 文件新增、覆盖或删除，自动重扫注册表并向前端发射 `"modules:reloaded"` 事件；前端自动刷新命令列表并附带时间戳缓存破除（`?t=...`）热替换卡片 UI。
