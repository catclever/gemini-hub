---
id: filter_high_multiplier_nodes_in_pve_auto_group_051
title: 为 PVE CT 106 mihomo Auto 策略组过滤高倍率节点
status: completed
priority: medium
tags:
- pve
- mihomo
- clash
session: conversation://46611d22-d4b6-4d34-b83c-933193237ca5
---

# 为 PVE CT 106 mihomo Auto 策略组过滤高倍率节点

## 变更概述
按用户要求修改 PVE `CT 106 (mihomo)` 的 `/etc/mihomo/config.yaml`（备份至 `/etc/mihomo/config.yaml.bak_20261208`）：仅更新 `Auto` 策略组的 `exclude-filter`，在完整保留原有排除条件（`移动|电信|联通|一下|套餐|重置|剩余|官网|官方|群组|欢迎|以下`）的同时过滤 `2x`、`3x`、`3.5x` 等所有高倍率节点，并清理第 91 行遗留非法字符 `ø`；`Antigravity` 等其余策略组与规则均保持不变。

## 验证结论
- **质量与功能验证（Track 1）**：
  - 配置语法校验：`pct exec 106 -- /usr/local/bin/mihomo -t -d /etc/mihomo` -> `configuration file /etc/mihomo/config.yaml test is successful`。
  - 服务与接口验收：`systemctl restart mihomo && systemctl is-active mihomo` -> `active`；查询 `http://127.0.0.1:9090/proxies` -> `Auto now: 香港 02`，`Auto all` 仅包含 `internation` 与 `guga` 的 `1x` 节点（`🇩🇪 1x 德国 01–06`、`🇺🇸 1x 美国 01–08`），所有 `2x`/`3x`/`3.5x` 及原排除词已全部过滤；`Antigravity now: 🇸🇬 新加坡标准 IEPL 专线 5` 保持未改。
- **交付与环境流向（Track 2）**：
  - 生效环境：PVE `CT 106 (172.16.51.6)` `/etc/mihomo/config.yaml`（原文件备份 `/etc/mihomo/config.yaml.bak_20261208`）。
  - 看板卡片：`/Users/kael/Library/XDG_Exile/gemini/Projects/gemini/tasks/filter_high_multiplier_nodes_in_pve_auto_group_051.md`。

- **后续清理**：已按用户确认删除 `/etc/mihomo/config.yaml.bak_20261208`，`/etc/mihomo` 目录仅保留正式 `config.yaml`。
