---
title: Eagle 文件夹状态联动解锁与 .eagleplugin 正式打包规范 (v1.1.0)
description: 记录 Electron 禁用 window.prompt 避坑、基于 eagle.folder.getSelected() 的私密频道联动自动解锁机制，以及
  logo.png 冷启动校验与零依赖 .eagleplugin 打包规范
date: '2026-11-11'
---

### Eagle 文件夹状态联动解锁与 `.eagleplugin` 正式打包规范 (v1.1.0)

#### 1. Electron 运行时禁区：`window.prompt()` 不可用
- Eagle 4.0 插件窗口运行在 Electron 渲染进程中，原生 `window.prompt()` 不受支持（调用即抛错或静默返回 `null`）。所有用户输入交互必须使用原生 HTML/CSS 模态窗（如 `#modal-password`），且密码框需显式配置 `input[type="password"]` 样式与 `user-select: text`。

#### 2. 联动 Eagle 主界面加密文件夹状态自动解锁 (`eagle.folder.getSelected`)
- **沙盒限制与破局**：Eagle 官方 Plugin API 不直接暴露主界面全局密码哈希或内存解锁布尔态，但未解锁的受密码保护文件夹在 Eagle 主界面中无法被选中进入；一旦用户在 Eagle 主界面输入 Eagle 密码并点选该文件夹，`eagle.folder.getSelected()` 即返回该目录对象。
- **双轨匹配与防抖闭环**：
  1. 启动及新建隐藏频道时，通过 `trustedHostUnlock: true` 确保隐藏频道也在 Eagle 中预先建好专属目录并回写持久化 `folderId`；
  2. 在启动、`window focus`、`visibilitychange` 及 1.5s 轻量轮询中调用 `EagleBridge.getSelectedFolders()`，匹配隐藏频道（`folderId` 优先，根目录下同名兜底）；命中后自动解锁隐藏频道并定位到对应频道；
  3. 用户手动点击 `🔓` 重新锁定时，将当前 Eagle 选中目录 ID 记入 `suppressedAutoUnlockFolderIds`，避免原文件夹仍高亮时轮询反复自动弹开，直至 Eagle 选中目录切换后自动解除抑制。

#### 3. 冷启动防丢失与零依赖 `.eagleplugin` 打包
- `manifest.json` 引用的 `logo.png` 必须真实存在于插件根目录，否则 Eagle 重启冷启动扫描本地插件注册表时会判定插件损坏并静默剔除；日常使用应保持 `"devTools": false`。
- `scripts/pack.js`（`npm run pack`）基于 Node 原生 `node:zlib`（`deflateRawSync` + IEEE CRC32）直接构建标准 PKZIP 格式的 `dist/eagle_feed_channel.eagleplugin`，仅打包 `manifest.json`、`logo.png` 与 `src/**`，双击或拖入 Eagle 即可正式常驻安装于 `~/Library/Application Support/Eagle/plugins/`。
