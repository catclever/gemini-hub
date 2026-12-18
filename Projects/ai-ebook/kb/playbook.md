---
title: ai-ebook PVE 运维手册 (Playbook)
description: PVE 书库挂载、Kavita、zlib-sync、OneDrive 单向同步脚本及 AiEbookApp Xcode Swift 构建运维手册
date: '2026-12-18'
---

# ai-ebook PVE 运维手册 (Playbook)

## 1. PVE 书库挂载（LXC 107 DepotShip）
- **宿主机目录**：`/mnt/pve/hdd-storage/CyberData/books`（权限 `777+`，兼容 unprivileged LXC）
  - `zlibrary/`：`zlib-sync` 自动落盘目录
  - `onedrive/`：Mac `OneDrive-个人/书架` 单向增量同步目录
- **LXC 107 挂载配置**：`mp2: /mnt/pve/hdd-storage/CyberData/books,mp=/books,backup=0`
- **查看/核验命令**：
  ```bash
  ssh pve "pct exec 107 -- ls -ld /books"
  ```

## 2. Kavita 阅读服务（Dockge Stack）
- **访问地址**：`http://172.16.51.7:5151`
- **Dockge 栈路径（LXC 107 内）**：`/opt/stacks/kavita/compose.yaml`
- **持久化配置目录**：`/opt/stacks/kavita/config` -> 容器 `/kavita/config`
- **书库挂载路径**：`/books` -> 容器 `/books`
- **镜像与时区**：`jvmilazz0/kavita:latest`，`TZ=Asia/Shanghai`

## 3. Z-Library 同步服务 `zlib-sync`（Dockge Stack）
- **访问地址**：`http://172.16.51.7:5152`
- **源码路径（Mac）**：`/Users/kael/Projects/ai-ebook/services/zlib-sync/`
- **Dockge 栈路径（LXC 107 内）**：`/opt/stacks/zlib-sync/compose.yaml`
- **落盘目录**：`/books/zlibrary`（对应宿主机 `/mnt/pve/hdd-storage/CyberData/books/zlibrary`）
- **数据与配置持久化**：`/opt/stacks/zlib-sync/data` -> 容器 `/data`（含 `settings.json` 与 `zlib_sync.db`）
- **构建注意事项**：LXC `107` 直连海外 Docker Hub / PyPI 易出现 TLS EOF；`Dockerfile` 基于 `107` 本地已缓存的 `python:3.11-slim` + 清华 PyPI 镜像（`https://pypi.tuna.tsinghua.edu.cn/simple`），重建时使用 `DOCKER_BUILDKIT=0 docker compose up -d --build`。
- **代理提示**：如 Z-Library 域名直连不稳定，可在 Web 设置页填 `http://172.16.51.6:7890`（`106 mihomo`）。

## 4. Mac OneDrive -> PVE 单向增量同步
- **同步脚本**：`/Users/kael/Projects/ai-ebook/scripts/sync_onedrive_to_pve.sh`
- **特点**：仅单向追加（无 `--delete`），自动设置 `D0777,F0666` 权限兼容 unprivileged LXC，支持 `--auto`（3s PVE 探测 + 锁 + 300s 冷却）与 `--dry-run`。
- **手动触发**：
  ```bash
  /Users/kael/Projects/ai-ebook/scripts/sync_onedrive_to_pve.sh
  ```

## 5. Mac 端 `AiEbookApp` 构建与运行
- **编译注意**：系统默认 `CommandLineTools` 缺少 `SwiftUIMacros`，构建时需指定 Xcode 工具链（`DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer`）：
  ```bash
  cd /Users/kael/Projects/ai-ebook/AiEbookApp && DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer swift build
  ```
- **沙箱内构建（带 `/tmp` 缓存重定向）**：
  ```bash
  cd /Users/kael/Projects/ai-ebook/AiEbookApp && DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer CLANG_MODULE_CACHE_PATH=/tmp/clang-module-cache swift build --disable-sandbox -Xswiftc -module-cache-path -Xswiftc /tmp/swift-module-cache --cache-path /tmp/swiftpm-cache --config-path /tmp/swiftpm-config --security-path /tmp/swiftpm-security
  ```
- **运行构建产物**：
  ```bash
  /Users/kael/Projects/ai-ebook/AiEbookApp/.build/debug/AiEbookApp
  ```

## 6. 常用 PVE 运维命令
```bash
ssh pve "pct exec 107 -- docker ps --filter name=kavita --filter name=zlib-sync"
ssh pve "pct exec 107 -- docker logs --tail 50 zlib-sync"
ssh pve "pct exec 107 -- sh -c 'cd /opt/stacks/zlib-sync && DOCKER_BUILDKIT=0 docker compose up -d --build'"
```
