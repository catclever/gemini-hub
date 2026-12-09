---
title: Eagle 插件标准 Dist 产物与 .eagleplugin 打包规范
description: 定义 Eagle 插件标准 dist 产物与 .eagleplugin 打包规范：清单规范、白名单打包、零依赖 PKZIP 打包脚本与自动化校验要求
date: '2026-11-12'
---

# Eagle 插件标准 Dist 产物与 .eagleplugin 打包规范

## 1. 核心目标与原则
为了彻底避免因“导入本地项目”导致的重启失效、重复挂载、路径丢失及开发控制台乱弹等问题，**本项目所开发的所有 Eagle 插件，均必须具备标准化生成 `.eagleplugin` 正式安装包的能力**。
`.eagleplugin` 双击或拖入 Eagle 后会正式安装至 `~/Library/Application Support/Eagle/Plugins/<id>/`，与官方插件中心下载的插件地位完全一致，常驻且永不丢失。

---

## 2. 插件元数据规范 (`manifest.json`)
每一个插件的 `manifest.json` 必须严格遵守以下规范：
1. **`id` 规范**：使用纯英文字母与数字组合（大写驼峰或纯大写，例如 `EAGLEFEEDCHANNEL`），禁止使用特殊字符或非标准格式。
2. **`logo` 图标强制存在**：
   - 必须配置 `"logo": "logo.png"`（或对应名称），且该图片文件必须真实存在于插件根目录（推荐尺寸：128x128 RGBA PNG）。
   - **冷启动铁律**：Eagle 在每次冷启动扫描插件时，若发现 `manifest.json` 引用的图标文件缺失，会判定插件损坏并静默从列表中剔除。
3. **`devTools` 生产默认关闭**：
   - 生产打包时必须设为 `"devTools": false`，严禁让日常用户每次打开插件都自动弹起 Chromium 控制台。
4. **窗口与尺寸定义**：必须在 `main` 节点中合理定义 `url`、`width`、`height`、`minWidth`、`minHeight`、`resizable` 与 `backgroundColor`。

---

## 3. 打包产物目录与文件白名单
打包生成的文件必须输出至：
```text
eagle_feed_channel/dist/<plugin_name>.eagleplugin
```

### 3.1 必须包含的文件（白名单）
- `manifest.json`（插件清单配置文件）
- `logo.png`（插件高清图标）
- `src/**`（运行时核心代码，包含 UI、Core、Providers、Styles、Assets）

### 3.2 严禁打入的文件（黑名单）
打包器必须具备严密的排除机制，严禁将以下内容打入 `.eagleplugin`：
- 开发测试代码：`tests/`、`test/`、`__tests__/`
- 打包构建脚本：`scripts/`、`build/`、`dist/`
- 依赖与缓存：`node_modules/`、`package.json`、`package-lock.json`
- 系统与编辑器冗余：`.DS_Store`、`Thumbs.db`、`.vscode/`、`.idea/`
- 任务草稿与备份：`*_task_*`、`*.bak*`、`*.tmp*`
- 版本控制：`.git/`、`.gitignore`

---

## 4. 零外部依赖打包实现规范 (`scripts/pack.js`)
为了保证在任何运行环境（本地 Mac 沙箱、PVE Linux 容器、无外置 `zip` 二进制或 CI/CD 环境）下均能 100% 幂等执行：
1. **纯原生实现**：必须使用 Node.js 22 原生内置模块（`node:fs`、`node:path`、`node:zlib`）构建标准 PKZIP 格式，实现 zero-dependency 归档。
2. **标准命令挂载**：在插件根目录的 `package.json` 中必须配置 `"pack": "node scripts/pack.js"` 脚本。
3. **版本联动**：打包输出时自动读取 `manifest.json` 与 `package.json` 的版本号，输出文件大小、包含文件列表及 CRC 校验结果。

---

## 5. 验收标准与自动化单测
每一个插件都必须在 `tests/pack.test.js` 中包含针对打包产物的自动化校验：
1. **图标完整性校验**：读取 `logo.png` 前 8 字节，确认符合 PNG 魔数（`89 50 4E 47 0D 0A 1A 0A`）。
2. **打包执行校验**：执行 `node scripts/pack.js`，产物状态码必须为 0，目标 `.eagleplugin` 必须成功生成在 `dist/` 下。
3. **压缩包结构校验**：验证生成的文件具有标准 ZIP 头部魔数（`PK\x03\x04`），解压探测包含所有白名单文件，且绝对不包含黑名单测试与构建代码。
