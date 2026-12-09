---
title: Finnegan 外部插件与模块开发指南 (Host Freeze v1.0 SDK Guide)
description: Finnegan Host Freeze v1.0 外部单文件 .plugin 开发指南（含 :前缀 capture_card 协议、Card.Meta
  自定义字段、ExternalCardHost UI 协议与 curio.plugin 参考范式）
date: '2026-11-17'
---

# Finnegan 外部插件与模块开发指南 (Host Freeze v1.0 SDK Guide)

在 Host Freeze v1.0 架构下，`Finnegan.app` 作为固化微内核基座运行，所有新增业务能力（新探测源、新卡片品类、`:前缀` 录入语法、专属卡片 UI）均可直接开发为独立 `.plugin` 单文件并放入 `<home>/.finnegan/plugins/` 免重装热生效。仓库内的 [`plugins/curio/`](file:///Users/kael/Projects/Finnegan/plugins/curio/main.go) 是官方标准参考实现。

---

## 1. 单文件 `.plugin` 标准开发范式（参考 `plugins/curio/`）

### 1.1 推荐源码目录结构
```text
plugins/<name>/
├── main.go          # CLI 入口（--finnegan-manifest / --finnegan-ui / stdin JSON 路由）
├── ui.js            # 框架无关 ESM 卡片渲染器（通过 //go:embed ui.js 嵌入二进制）
├── <domain>.go      # 业务逻辑（如多模态解析、网络抓取、落盘辅助）
└── main_test.go     # 独立单元测试
```
一键编译安装（纯 Go 零 CGO 依赖）：
```bash
CGO_ENABLED=0 go build -o ~/Documents/Finnegan/.finnegan/plugins/<name>.plugin ./plugins/<name>
```
编译落盘后，正在运行的 `Finnegan.app` 会通过 `fsnotify` 自动检测并热挂载（也可在 OmniBar 输入 `/reload` 手动刷新）。

---

## 2. 后端协议全集 (`--finnegan-manifest` / `stdin` / `stdout`)

### 2.1 清单声明 (`<binary> --finnegan-manifest`)
输出 `ModuleManifest` JSON：
```json
{
  "name": "curio",
  "version": "1.0.0",
  "description": "商品网页快照与恋物藏品",
  "themeColor": "#10b981",
  "beaconType": "none",
  "cardTypes": [
    {
      "type": "curio",
      "name": "奇物标本",
      "description": "商品网页快照与恋物藏品",
      "icon": "🏺",
      "prefix": ":curio",
      "submitLabel": "标本入库",
      "badgeColor": "#10b981",
      "selectable": true,
      "uiEntry": "/api/plugins/curio/ui.js"
    }
  ],
  "commands": [
    {
      "id": "curio:ingest",
      "name": "奇物截图入库",
      "trigger": "curio",
      "description": "从本地截图路径提取奇物标本卡片",
      "namespace": "curio",
      "isPrimary": true
    }
  ]
}
```

### 2.2 子进程环境变量与请求格式
宿主每次调用插件时自动注入环境变量：
- `FINNEGAN_HOME`：用户数据根目录（内含 `Scattering/`、`assets/`、`archives/`）。
- `FINNEGAN_PLUGIN_DATA_DIR`：插件专属数据目录 `<home>/.finnegan/data/<name>`。

`stdin` 传入单行 JSON：
```json
{
  "method": "capture_card | execute_command | execute_action",
  "id": "curio",
  "params": { ... },
  "llms": { "satan_gemini": { "provider": "gemini", "api_key": "...", "default_model": "gemini-3.8-flash" } },
  "config": { ... }
}
```

### 2.3 处理 `:前缀` 新卡录入 (`method == "capture_card"`)
当用户在 OmniBar 输入 `:curio 备注 #标签`（可附带粘贴图片）按 `⌘+↵` 时，宿主调用 `capture_card`，插件只需向 `stdout` 返回 `CaptureResult`：
```json
{
  "result": {
    "title": "Sony Walkman TPS-L2",
    "body": "成色极佳的初代磁带机",
    "fileExt": ".curio.md",
    "tags": ["复古数码"],
    "images": ["curio/20261117-hero-01J.png"],
    "meta": {
      "brand": "Sony",
      "platform": "闲鱼",
      "price": "¥2800",
      "intent": "wish",
      "availability": "available"
    }
  }
}
```
宿主会自动生成标准 YAML Frontmatter 并将 `meta` 内的自定义字段原位内联写入 `<home>/Scattering/YYYYMMDD-HHMM-<slug>.curio.md`，随后加载上屏。

### 2.4 流式飞入临时卡片 (`method == "execute_command"`)
对于雷达/搜索类命令，插件可在运行过程中随时按行打印 NDJSON：
- `{"event": "spawn_card", "card": {"origin": "my_mod", "title": "...", "content": "...", "echoOf": "...", "meta": {...}}}`
- `{"event": "complete_session", "cardId": "..."}`
- 最后一行输出 `{"result": {"status": "ok"}}`。

---

## 3. 前端卡片 UI 沙箱协议 (`--finnegan-ui` / `ui.js`)

外部 `ui.js` 通过 `ExternalCardHost.svelte` 沙箱挂载，**不依赖主包 Svelte 版本**，任何原生 JS、Preact、Vue 或编译为 Custom Element 的 Svelte 5 组件均可永久兼容：

```js
export default {
  mount(container, props, host) {
    function render(p) {
      const { card, isFocused, displayTime } = p;
      const price = card.meta?.price ?? '';
      container.innerHTML = isFocused
        ? `<div class="focused-view"><h2>${card.title}</h2><div>${price}</div></div>`
        : `<div class="scatter-view"><strong>${card.title}</strong><span>${displayTime}</span></div>`;
    }
    render(props);
    return {
      update(nextProps) { render(nextProps); },
      destroy() { container.innerHTML = ''; },
    };
  }
};
```
**`host` 注入能力参考**：
- `host.resolveAssetUrl(img)`：将相对资源路径（如 `curio/xxx.png`）解析为 `/api/assets/curio/xxx.png`。
- `host.openURL(urlOrPath)`：通过系统默认浏览器或应用打开外部链接或本地快照路径。
- `host.emitTagClick(tag)`：触发 3D 星空舞台冰蓝突触标签召回连线。
- `host.executeAction(actionId, payload)`：回调本插件后端的 `execute_action` 方法。
