---
id: pve_kavita_mount_and_deploy_006
title: PVE LXC 107 挂载书库目录并部署 Kavita 阅读服务
status: completed
priority: high
tags:
- pve
- dockge
- kavita
- infra
session: conversation://bc6171c5-9d96-41c6-af22-c982ebd2c62d
---

### 目标
打通 PVE 书库底座：将 PVE 宿主机 `/mnt/pve/hdd-storage/CyberData/books` 绑定挂载至 LXC `107 DepotShip`（`/books`），并在 `107` 的 Dockge（`/opt/stacks`）中部署 Kavita 作为全平台阅读与进度/标注中枢。

### 关键技术要点（参考 `kb/architecture_v2_pve_kavita.md`）
- 检查 LXC `107` 现有挂载槽位（已有 `mp0` aria2、`mp1` wandb），新增 `mp2: /mnt/pve/hdd-storage/CyberData/books,mp=/books,backup=0`。
- 注意 LXC `107` 运行着 `dockge`、`personal_pg_db`、`descartes-hub`、`colab-relay` 等核心服务，挂载生效后需核验所有原有容器均为 `Up` / `healthy`。
- 在 `/opt/stacks/kavita/compose.yaml` 部署 `jvmilazz0/kavita:latest`（或官方镜像），挂载 `/books` 与持久化 `/kavita/config`，检查端口避免与 `107` 现有端口冲突（如 `:5000`），并配置中文字体与中文书库扫描。

### 验收标准
1. LXC `107` 内可读写 `/books` 且与宿主机 `/mnt/pve/hdd-storage/CyberData/books` 及 `103 alist-bridge` 一致。
2. Kavita Web UI 可从 Mac 正常访问并完成初始化书库扫描（至少放一本测试 EPUB 验证阅读与标注）。
3. `107` 原有全部 Docker 服务健康运行无异常。

## 验证结论
1. **质量与功能验证**：
   - 挂载核验：`pct set 107 -mp2 /mnt/pve/hdd-storage/CyberData/books,mp=/books,backup=0` 后重启 `107`，容器内 `touch/rm /books/.mount_check` 返回 `MOUNT_RW_OK`，`kavita` 容器内 `ls -ld /books` 为 `drwxrwxrwx+`。
   - 服务健康与连通：`docker ps` 显示 `kavita Up 2 minutes (healthy)`，原有 15 个容器（`dockge`, `personal_pg_db`, `descartes-hub`, `colab-relay`, `any-listen`, `aria2`, `searxng` 等）全部 `Up` 恢复正常；从 Mac 直连 `curl -sS -o /dev/null -w "HTTP %{http_code}" http://172.16.51.7:5151/` 返回 `HTTP 200`。
2. **交付与环境流向**：
   - PVE LXC `107 DepotShip` (`172.16.51.7`) `/opt/stacks/kavita/compose.yaml` 已上线（Dockge 可直接管理），暴露端口 `5151:5000`，运维手册已沉淀至 `kb/playbook.md`。
   - 待公主在浏览器访问 `http://172.16.51.7:5151` 完成管理员账号初始化并创建指向 `/books` 的书库后即可最终关闭本任务。

### 最终实测验收（2026-12-18）
- 公主已完成 Kavita 管理员初始化及书库配置（`Library` ID `1`，扫描目录 `/books`）。
- 实测 `zlib-sync` 通过新配置的 Kavita API Key 触发扫盘成功（`{'triggered': True, 'reason': 'ok', 'target': 'all'}`），Kavita 数据库 `Series count` 已从 4 增长至 25（包含 `/books/zlibrary` 与 `/books/onedrive`）。
