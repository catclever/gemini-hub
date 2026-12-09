---
id: pve_scheduled_cache_zellij_cargo_cleaner_050
title: 编写并部署 PVE 定时清理脚本（安全缓存 + Cargo 14天闲置 + Zellij 14天过期会话）
status: completed
priority: high
tags:
- pve
- cleanup
- systemd
- zellij
- cargo
session: conversation://8083f1fe-1656-47ab-a4f3-bf5553ddb2ff
---

# 编写并部署 PVE 定时清理脚本（安全缓存 + Cargo 14天闲置 + Zellij 14天过期会话）

## 任务目标与背景
参考 Mac `/Users/kael/Library/Scripts/clean_caches.sh` 编写 PVE 定时清理脚本 `~/.gemini/config/scripts/pve_clean_caches.sh`，部署至 PVE `/usr/local/bin/pve-clean-caches` 并配置每日 `systemd` 定时器（`pve-clean-caches.timer`）：1) 安全可再生缓存清理（`uv cache prune`、`npm cache clean --force`、`pip3 cache purge`、`go clean -cache`、`apt-get clean`、`mise downloads-cas` 过期清理，支持 `--runtimes` / `--aggressive`）；2) Rust `target/{debug,release}` 闲置超过 14 天（`--cargo-days 14`）且无运行中 cargo/rustc/descartes 时的安全清理（保留 `target/*_report.*` 等基准报告）；3) Zellij `(EXITED` 僵尸会话超期 14 天（`--zellij-days 14`）自动删除（不加 `--force`，绝不触碰运行中会话）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**:
   - `bash -n /Users/kael/.gemini/config/scripts/pve_clean_caches.sh` 退出码 `0`；
   - PVE 实测 `/usr/local/bin/pve-clean-caches --dry-run` 准确识别可清理项（`uv/npm/go/apt/mise/corrupted_bak` + 13 个 ≥14 天 Zellij `EXITED` 会话），且正确跳过仅闲置 10 天（`Nov 27`）的 `EnginEdge/target/{debug,release}`；
   - PVE 实测 `/usr/local/bin/pve-clean-caches --days 7 --zellij-days 14 --cargo-days 14` 退出码 `0`：`[SUMMARY] Freed 2.14 GiB (CLI pruners: 1.60 GiB, dirs/Cargo: 559.9 MiB); deleted 13 expired Zellij session(s) (>=14d).`，保留全部 `<14d` Zellij 会话与活跃 `[psy_garden] env`。
   - `systemctl list-timers pve-clean-caches.timer` 验证定时器已启用（下次触发 `2026-12-07 20:08:24 UTC` / 北京时间次日 `04:08`）。
2. **交付与环境流向**:
   - Mac 源码：`/Users/kael/.gemini/config/scripts/pve_clean_caches.sh`；
   - PVE 部署：`/root/.gemini/config/scripts/pve_clean_caches.sh` -> `/usr/local/bin/pve-clean-caches`，`/etc/systemd/system/pve-clean-caches.{service,timer}`，日志 `/var/log/pve-clean-caches.log`；PVE 根分区降至 **`26G`（`44%`）**，剩余 **`34G`**。
   - 已另行在 `gemini` 看板登记调研 backlog 任务 `pve_antigravity_conversation_archive_and_gc_strategy_049`（`session` 留空）。
