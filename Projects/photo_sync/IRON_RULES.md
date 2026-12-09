## [Global]
- **Project-Environment**: `Local`（Mac 本地开发 + GitHub 私有库 `catclever/photo_sync` 为源码单一事实源；生产运行于独立 PVE 实例 `/home/kael/photo_sync`，通过 Mutagen 同步源码）。
- **GitHub-Repo**: `catclever/photo_sync` (Private)
- **三层架构边界**：规则层 (`rules/`)、核心领域层 (`src/`)、脚本调度层 (`bin/`)，辅以 Web 面板 (`web/`) 与独立 SDK (`lib/`)。不得破坏此分层。
- **Schema-First**：`src/models/core_schema.rb` 为核心资产库（PostgreSQL）权威 DDL，对子代理只读，未经用户显式批准禁止擅自变更表结构。
- **凭证安全铁律**：严禁向代码或 Git 仓库写入任何明文数据库密码、AList 密码、百度/一刻 Cookie 或登录态调试文件。所有环境敏感配置统一放在被 `.gitignore` 忽略的本地 `config.yml` / `cookie.txt` 或环境变量中；提交仓库仅保留脱敏模板 `config.yml.example`。
- **Mutagen 同步隔离规范**：独立 PVE 实例开机同步时，Mutagen MUST 忽略 `data/`、`*.sqlite3*`、`*.log`、`vendor/`、`.bundle/`、`config.yml`、`cookie.txt`、`staged/`、`staging/`，严禁将运行中的 SQLite 数据库、日志文件与 Linux 原生 gem 扩展双向同步回 Mac。
- 所有日常运维命令、任务提交流程，务必参照项目操作手册：`~/.gemini/Projects/photo_sync/kb/operations_manual.md`。

## [Main Agent]
- 当需要管理、查询或干预系统任务时，必须通过 `bin/cli.rb` 或查阅 `kb/operations_manual.md`，不要直接修改 `data/tasks.sqlite3` 内容。
- 系统出现报错时，使用 `bin/cli.rb list error` 获取错误详情。
- 所有 Git 推送、GitHub CLI (`gh`) 等需要网络/认证的操作由主代理在主对话窗口统一提权执行。

## [Dev Agent]
- 在修改 Amber 规则或 Worker 脚本前，务必先在本地环境完成语法与逻辑验证，并严格遵守三层架构边界（外部命令/网络副作用优先收口在 `src/adapters/` 与 `src/repositories/`）。
- 新增独立任务或运维命令，统一在 `bin/cli.rb` 中新增 subcommand 收口，禁止在项目根目录散落一次性调试脚本或补丁脚本。
- 严禁将任何凭证、Cookie 或明文连接串写入代码、注释或自动生成的文件（如 `src/entities.rb`）。

## [Ops Agent]
- 推送 GitHub 前必须二次确认 `config.yml`、`cookie.txt`、`data/`、`*.log`、`vendor/` 均处于 `.gitignore` 忽略状态且待提交 diff 无敏感信息。
- 涉及独立 PVE 实例同步或服务重启时，优先使用 `./start_pipeline.sh restart|status` 管理进程，禁止裸跑重复守护进程。
