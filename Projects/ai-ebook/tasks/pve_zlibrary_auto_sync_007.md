---
id: pve_zlibrary_auto_sync_007
title: PVE Dockge 部署 Z-Library 账号自动拉书同步服务
status: completed
priority: high
tags:
- pve
- dockge
- zlibrary
- sync
session: conversation://bc6171c5-9d96-41c6-af22-c982ebd2c62d
---

### 目标
在 PVE LXC `107 DepotShip` 的 Dockge 中部署 Z-Library 账号自动拉书同步栈，实现从个人 Z-Library 账号自动拉取电子书并落盘至 `/books`（宿主机 `/mnt/pve/hdd-storage/CyberData/books`）。

### 前置依赖与待确认项
- **依赖**：`pve_kavita_mount_and_deploy`（需先将 `/books` 挂载进 LXC `107`）。
- **开工前需确认**：个人可用域名、鉴权方式（推荐使用 Cookie `remix_userid`/`remix_userkey` 或客户端 EAPI Token 规避 Cloudflare 登录验证码）、同步范围（下载历史 / 收藏夹 / 指定书单）、以及是否需要走 `106 mihomo`（`172.16.51.6`）代理。

### 关键技术要点（参考 `kb/architecture_v2_pve_kavita.md`）
- 维护本地已下载状态表（按 Z-Lib Book ID / 文件 hash 去重），支持每日下载配额感知、速率限制与断点续传/失败重试。
- 规范落盘目录与文件名清洗，下载完成后可自动触发 Kavita API 扫盘刷新。
- 凭证过期或风控拦截时输出明确告警日志，支持热更新 Cookie/Token 配置。

### 验收标准
1. 在 Dockge 中正常运行并可手动/定时触发同步。
2. 实测成功拉取账号内电子书落盘 `/books`，二次运行正确去重不重复消耗配额。
3. 落盘后 Kavita 与 `103 alist-bridge` 均可见新书。

### 公主确认的最终需求规格（2026-12-17）
- **去掉 P1（每 15 分钟轮询新收藏自动拉取）**，精简为双层调度：
  1. **P0 手动按需拉取**：通过 Web 管理页（`172.16.51.7:5152`）刷新/查看收藏列表与剩余额度，点击任意未下载书籍立即拉取落盘 `/books/zlibrary/` 并触发 Kavita 扫盘。
  2. **P1 额度刷新前自动清仓**：每日配额重置前（按 Z-Lib profile 返回的重置时间提前 45 分钟，或配置的兜底时间）自动使用当日全部剩余额度拉取未下载收藏存量，避免每日额度浪费。
- **格式**：严格按收藏条目原格式（`book_id` + `hash` + `extension`）拉取。
- **鉴权**：支持邮箱密码 EAPI 登录缓存 `remix_userid`/`remix_userkey`，同时支持手动配置 Cookie 覆盖兜底。
- **代理**：支持可选 `ZLIB_PROXY`（默认空走网关/策略组自动代理，可选填 `http://172.16.51.6:7890`）。
- **源码与部署**：源码置于 `services/zlib-sync/`，部署至 PVE LXC `107` `/opt/stacks/zlib-sync`（端口 `5152`，落盘 `/books/zlibrary/`）。

## 验证结论
1. **质量与功能验证**：
   - 本地单元测试（复用 `dev` 子代理沙箱实测结果）：`python -m py_compile app/*.py tests/*.py && python -m unittest discover -s tests -v` -> **10 passed, 0 failed**（`0.119s`）；前端内联 JS 经 `node --check` 校验无语法错误。
   - PVE 线上实测：在 LXC `107` `/opt/stacks/zlib-sync` 使用缓存 `python:3.11-slim` + 清华 PyPI 镜像成功构建并启动容器；从 Mac 直连实测 `GET http://172.16.51.7:5152/api/health` 返回 `{"status":"ok","service":"zlib-sync"}`，`GET /api/status` 返回完整状态与清仓调度器状态（`next_check_at` 正常），`GET /` 返回 `HTTP 200`。
2. **交付与环境流向**：
   - 本地源码：`/Users/kael/Projects/ai-ebook/services/zlib-sync/`
   - PVE 部署：LXC `107 DepotShip` (`/opt/stacks/zlib-sync`，Dockge `:5001` 可直接管理，Web 管理页 `http://172.16.51.7:5152`，落盘 `/books/zlibrary/`)；运维手册已同步更新至 `kb/playbook.md`。
   - 待公主在 `http://172.16.51.7:5152` 填入 Z-Library 账号/Cookie（及可选代理与 Kavita API Key）完成首次真实拉书验收后关闭本任务。

### 增量功能验收（合并下载历史 + 书单快捷导入）
- 单测：`py_compile` + `node --check` + `unittest` **15 passed, 0 failed** (`0.160s`)。
- PVE 线上热更新：已重建并重启 `/opt/stacks/zlib-sync`，Mac 直连 `http://172.16.51.7:5152/api/health` 返回 `ok`，首页已包含“导入书单”入口。

### 增量功能验收（`ZLibraryModelList` 书单解析 + 列表分页）
- 单测与语法校验：`node --check`（JS syntax OK）+ `unittest` **15 passed, 0 failed** (`0.150s`)。
- PVE 线上热更新：已完成重构并重启 `zlib-sync`（`/opt/stacks/zlib-sync`），Mac 直连 `http://172.16.51.7:5152/api/health` 返回 `{"status":"ok","service":"zlib-sync"}`，首页已包含分页栏（`paginationBar`，默认每页 10 本，可选 10 / 20 / 50 本）。

### 最终实测验收（2026-12-18）
- Z-Library 账号拉书与清仓调度实测跑通：`2026-12-17 23:35–23:42` 已自动拉取 10 本书落盘 `/mnt/pve/hdd-storage/CyberData/books/zlibrary/`（约 230 MB）。
- `zlib-sync` 触发 Kavita 扫盘实测返回 `{'triggered': True, 'skipped': False, 'reason': 'ok', 'target': 'all', 'error': None}`。
