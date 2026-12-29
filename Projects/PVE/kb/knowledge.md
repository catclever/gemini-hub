# Knowledge Base Index

## infra

- [PVE 宿主机拓扑与容器清单](pve_topology.md): PVE 宿主机 (172.16.51.100) 版本、硬件资源、存储池、9 个 LXC 容器清单与 vzdump 定时备份策略基线
- [PVE 深度配置与服务依赖图](pve_deep_config.md): PVE 宿主机硬件/路由/Docker/rclone/宿主备份脚本、9 个 LXC 全量挂载透传依赖矩阵及 2026-12-28 只读审计发现
- [tv-cast 投屏播放器与 Sway 待机桌面](tv_cast_sway.md): PVE 宿主机 tv-cast 投屏容器、GTK4 混排待机界面与 tty1 开机自启最终生产配置
- [tv-cast AppArmor Unix Socket 修复记录](tv_cast_apparmor_fix.md): 记录 PVE Docker 默认 AppArmor 拦截 tv-cast Unix Socket 的根因与修复方案

## ops

- [PVE 常用运维 Playbook](playbook.md): PVE SSH 按需直连只读巡检、常规启停快照与变更前备份标准命令模板
- [PVE 115 异地备份方案](pve_backup_115.md): PVE vzdump 与宿主配置经 AList WebDAV 自动同步至 115 网盘 (Repository/pve-backups) 及 30/65 天自动清理方案
