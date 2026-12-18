---
id: onedrive_to_pve_sync_script_013
title: Mac OneDrive 书架单向同步 PVE 脚本与初始全量同步
status: completed
priority: medium
tags:
- sync
- onedrive
- pve
session: conversation://bc6171c5-9d96-41c6-af22-c982ebd2c62d
---

### 目标
完成 Mac `OneDrive-个人/书架` -> PVE `/mnt/pve/hdd-storage/CyberData/books/onedrive/` 的单向全量初始同步，并沉淀幂等增量脚本 `scripts/sync_onedrive_to_pve.sh`（供手动执行及 `#009` `AiEbookApp` 启动时静默自动触发）。

### 验证结论
1. **质量与功能验证**：
   - 初始全量同步（档位 C，排除 `.DS_Store`）：`rsync -av --exclude='.DS_Store' --no-perms --no-owner --no-group --chmod=D0777,F0666` 成功将 161 个文件（`856,156,653` 字节 / PVE `du -sh` `817M`）落盘至 PVE `/mnt/pve/hdd-storage/CyberData/books/onedrive/`，LXC `107` 内 `/books/onedrive/` 可见全部 39 个顶层条目。
   - 脚本验证：`bash -n scripts/sync_onedrive_to_pve.sh` 通过；连续两次运行 `scripts/sync_onedrive_to_pve.sh --auto`，首次仅传 7,086 bytes 增量元数据（`speedup is 120,145.47`），第二次命中 300s 冷却机制直接跳过并正常退出（退出码 0）。
2. **交付与环境流向**：
   - 脚本路径：`/Users/kael/Projects/ai-ebook/scripts/sync_onedrive_to_pve.sh`
   - PVE 目录：`/mnt/pve/hdd-storage/CyberData/books/onedrive/`（严格单向追加，不覆盖或删除 `/books/zlibrary/`）。
