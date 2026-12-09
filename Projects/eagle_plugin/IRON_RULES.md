## [Global]
- **Plugin Check Rule**: Before developing any plugin, first check if there is already an available plugin that satisfies this function.
- **Documentation Reference Rule**: Plugin development MUST heavily refer to the official Eagle documentation:
  - Plugin API: https://developer.eagle.cool/plugin-api
  - Web API: https://developer.eagle.cool/web-api
- **Mandatory .eagleplugin Dist Rule (强制交付正式安装包铁律)**:
  - 本项目所有开发的 Eagle 插件，**交付物必须包含标准化生产级 `.eagleplugin` 安装包**（位于各插件子目录的 `dist/<plugin_name>.eagleplugin`），严禁仅交付未打包的本地文件夹！
  - 核心要求与校验规范详见知识库规范：`kb/eagle_dist_eagleplugin.md`（《Eagle 插件标准 Dist 产物与 .eagleplugin 打包规范》）。
  - **清单与图标铁律**：`manifest.json` 必须包含真实存在的高清图标（如 `logo.png`，128x128 RGBA PNG），生产包必须设为 `"devTools": false`，严禁缺失图标引发 Eagle 冷启动时静默从列表剔除插件。
  - **白名单纯净打包**：打包产物严禁包含 `tests/`、`scripts/`、`node_modules/`、`*.bak*`、`*_task_*`、`.git*` 等开发冗余，仅允许打入 `manifest.json`、`logo.png` 与 `src/**`。
  - **零依赖打包脚本**：每个插件根目录必须配置 `"pack": "node scripts/pack.js"`，打包脚本必须使用 Node 原生能力（`node:fs`、`node:zlib`）构建标准 PKZIP 文件，确保在 Mac 沙箱、PVE Linux 及 CI 环境下 100% 幂等执行。

## [Main Agent]
- **DoD Packaging Gatekeeper**: 在验收任务或交付成果前，必须确认子代理已成功执行 `npm run pack`，产出有效的 `.eagleplugin` 安装包并完成单测验证；向用户交付时必须明确告知安装包路径与双击安装指引。

## [Dev Agent]
- **Packaging Implementation & Automated Testing**:
  - 开发任何插件时，必须同步实现零依赖的 `scripts/pack.js` 与 `npm run pack` 脚本。
  - 必须编写打包测试套件（如 `tests/pack.test.js`），自动验证图标 PNG 魔数、`.eagleplugin` PKZIP 结构、解压文件白名单及黑名单排除机制。
  - 产出清单必须包含 `dist/<plugin_name>.eagleplugin`。

## [Ops Agent]
