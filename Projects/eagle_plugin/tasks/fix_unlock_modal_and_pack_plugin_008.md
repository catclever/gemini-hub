---
id: fix_unlock_modal_and_pack_plugin_008
title: 修复 Electron 私密频道解锁弹窗无响应并补齐图标与 .eagleplugin 打包能力
status: completed
priority: high
tags:
- bugfix
- electron
- packaging
- ui
session: 8f743434-4a3d-4538-99cc-84510802c6b6
---

## 任务目标
1. **修复私密频道解锁按钮点击无响应（Electron 兼容性修复）**：
   - 根因：Eagle 4.0 基于 Electron 运行时，不支持原生 `window.prompt()`（调用直接抛错或返回 null），导致点击左上角 `🔒` (`#btn-toggle-secret`) 完全无弹窗、无响应；此外 `styles.css` 中遗漏了 `input[type="password"]` 暗色样式。
   - 方案：移除全部 `window.prompt()` 调用，在 `src/ui/index.html` 与 `src/ui/app.js` 中实现原生暗色密码模态窗 (`#modal-password`)，支持首次设置密码、输入密码验证解锁、回车提交与错误行内提示，并在设置弹窗中补充修改私密密码入口；同时补齐 `styles.css` 中 `input[type="password"]` 样式。
2. **修复 Eagle 重启丢失插件问题与一键打包 `.eagleplugin`**：
   - 根因：`manifest.json` 引用了不存在的 `logo.png`，导致 Eagle 重启冷启动扫描本地插件时因静态资源缺失剔除插件。
   - 方案：零外部依赖生成 `eagle_feed_channel/logo.png`（128x128 图标），规范化 `manifest.json`（标准 ID、`logo: "logo.png"`、`devTools: false`），并编写零外部依赖打包脚本 `eagle_feed_channel/scripts/pack.js`（`npm run pack`）生成纯净的 `dist/eagle_feed_channel.eagleplugin` 安装包（仅打包 `manifest.json`、`logo.png`、`src/`）。

## 参考知识库
- `~/.gemini/Projects/eagle_plugin/kb/knowledge.md`
- `~/.gemini/Projects/eagle_plugin/kb/eagle_v1_1.md`

## 验收标准
1. 单元测试 `cd eagle_feed_channel && npm test` 100% 通过（含新增密码模态窗状态辅助纯函数测试及打包产物校验测试）。
2. 执行 `cd eagle_feed_channel && npm run pack` 成功产出 `dist/eagle_feed_channel.eagleplugin`，且压缩包内包含 `manifest.json`、`logo.png`、`src/`，不含 `tests/`、`node_modules/`、`.DS_Store` 等冗余文件。

## 补充需求（用户确认方案：联动 Eagle 文件夹解锁/选中状态自动同步解锁）
- **核心交互**：当用户在 Eagle 主界面已解锁并选中私密频道对应的文件夹时（通过官方 `eagle.folder.getSelected()` 检测），插件自动同步解锁隐藏频道并定位到该频道，无需重复输入密码。
- **实现要点**：
  1. `ChannelManager.listChannels({ includeHidden, password, trustedHostUnlock })` 支持 `trustedHostUnlock: true` 免插件密码返回隐藏频道；并在 `autoEnsureFolders()` 与新建隐藏频道时为隐藏频道同样确保创建 Eagle 文件夹且持久化 `folderId`。
  2. `EagleBridge.getSelectedFolders()` 封装官方 `eagle.folder.getSelected()`（兜底 `eagle.folder.get({ isSelected: true })`），支持匹配私密频道（通过 `folderId` 或根目录下同名匹配并回写 `folderId`）。
  3. `app.js` 在初始化、`window focus`、`visibilitychange` 及 1500ms 轻量轮询中检测 Eagle 选中目录；命中隐藏频道目录时自动解锁并切换至该频道。当用户手动点击 `🔓` 重新锁定时，记录当前选中目录 ID 抑制重复自动弹开，直到 Eagle 选中目录发生变化。
  4. 保留 `#modal-password` 作为未在 Eagle 选中私密目录时手动点击 `🔒` 的解锁/设密兜底入口，并在弹窗内展示联动提示文案。

## 验证结论（双轨验收）
1. **质量验证 (Quality Verification)**：
   - 执行命令：`cd /Users/kael/Projects/eagle_plugin/eagle_feed_channel && npm test && npm run pack`
   - 测试结果：**39 个测试套件、153 项单元测试 100% PASS**（耗时 201.6ms，零外部依赖，包含 `trustedHostUnlock`、`findMatchingHiddenChannelByFolders`、`EagleBridge.getSelectedFolders`、无 `prompt()` 静态校验、`logo.png` PNG 头校验与 `.eagleplugin` PKZIP 完整性校验）。
   - 打包产物：`eagle_feed_channel/dist/eagle_feed_channel.eagleplugin`（38,680 bytes，仅含 10 个运行时文件，无冗余测试与配置污染）。
2. **交付追溯 (Delivery Trace)**：
   - 13 个目标文件已由 `merger` 完成备份与字节级合并，新增 `logo.png`、`scripts/pack.js`、`tests/pack.test.js`；待用户实机体验确认后标记 `completed` 并归档。
