---
id: pve_upstream_risk_hardening_054
title: PVE 上游风控收敛：清理旧账号、禁用多号配额轮询与准备 Watchdog 加固补丁
status: completed
priority: high
tags:
- pve
- security
- risk-control
- watchdog
- agy-account
session: conversation://77e8fb31-d9c8-4116-994a-e00b5108117f
---

### 背景
降低 PVE 侧连接 Google 上游的风控风险：移除废弃账号、禁用多账号并发 v1internal 配额轮询、切换 PVE 活跃账号并重启 daemon，以及为 watchdog/antiverse-run 准备降风控补丁。

### 已完成（PVE 实机生效）
1. **清理废弃账号**：确认 Mac `~/.gemini/.accounts/` 及 PVE `/root/.gemini/.accounts/` 已仅剩 `kaelina1029@gmail.com` 与 `saint.archangel.satan@gmail.com`；删除 PVE `/root/.gemini/antigravity-cli/accounts/fora.igrice865@gmail.com.json`。
2. **PVE 切号与 daemon 重启**：经 `flock` 互斥锁执行 `agy-account switch kaelina1029@gmail.com -r`；`journalctl --user -u antigravity-cli-daemon.service` 确认 `Authenticated as kaelina1029@gmail.com`（PID 1664904，`active`）。
3. **禁用多账号 `v1internal` 配额轮询**：备份 `/root/.local/bin/agy-account` 至 `agy-account.bak_20261220`，禁用 `cmd_quota`（直接提示并 exit 2）并移除 `cmd_list` 中的 quota 提示；Mac 侧 `antigravity-leviosa` 中 `worker/account_manager.js` 与 `web/account_login_inject.js` 确认已移除（仅 `web/model_search.js` 保留官方单账号内部调用）。
4. **网络体检结论**：PVE Google 域名 DNS（`google.com`、`oauth2.googleapis.com`、`daily-cloudcode-pa.googleapis.com`、`colab.research.google.com`、`accounts.google.com`）均走 Fake-IP `198.19.0.x`，`CT 106 mihomo` `Antigravity` 组当前 `now: Flower-Sin`（`Fallback: Guga-Sin / Flower-Sin`）；但 PVE `eth0` 仍持有公网 IPv6 前缀 `240e:...` 及默认 RA 路由，建议后续视需要关闭 IPv6 或严格保持 Fake-IP 分流。

### 待用户手动应用（因系统保护规则拦截了 `config/scripts/*` 直接写入）
- 补丁脚本已生成并校验语法：`/Users/kael/.gemini/antigravity/brain/77e8fb31-d9c8-4116-994a-e00b5108117f/scratch/apply_watchdog_hardening.py`
  - `pve_watchdog.sh`：默认去掉 `--remote-control`（新增 opt-in `--remote-control`），`agy models` 增加 24h 本地缓存（`--refresh-models` 强制刷新）
  - `remote_watchdog.sh`：禁用 `-a` 自动按任务切号、`agy models` 增加 24h 缓存、`Defense 2/3` 上限降至 2 并增加 120s 冷却
  - `antiverse-run`：默认去掉 `--remote-control`（新增 opt-in `--remote-control`）
- 应用命令：
  `python3 /Users/kael/.gemini/antigravity/brain/77e8fb31-d9c8-4116-994a-e00b5108117f/scratch/apply_watchdog_hardening.py`
  `scp /Users/kael/.gemini/config/scripts/antiverse-run Antigravity:/usr/local/bin/antiverse-run`

## 验证结论（2026-12-20 闭环完成）
- **Track 1（质量与功能验证）**：
  - 本地运行 `apply_watchdog_hardening.py`：`pve_watchdog.sh`、`remote_watchdog.sh`、`antiverse-run` 全部生成 `.bak_20261220` 备份并通过 `bash -n` 语法校验。
  - PVE `/usr/local/bin/antiverse-run`（独立副本，非软链接）已备份至 `antiverse-run.bak_20261220` 并同步更新，SHA-256 与 Mac 及 PVE `~/.gemini/config/scripts/` 完全一致（`acca4caa...`）。
  - 冒烟测试：`remote_watchdog.sh -t smoke_hardening_check -r catclever/test -p noop -a kaelina` 快速退出 `RC=1`，signal 写入 `FAILED: AUTO_ACCOUNT_SWITCH_DISABLED`（临时文件已清理）。
  - PVE `agy-account list` 仅余 `kaelina1029@gmail.com` (`[*]`) 与 `saint.archangel.satan@gmail.com`；`agy-account quota` 返回禁用提示且 `QUOTA_RC=2`；`antigravity-cli-daemon.service` 状态 `active`（PID 1664904，`Authenticated as kaelina1029@gmail.com`）。
- **Track 2（交付与同步追踪）**：
  - Mutagen 已字节级同步 3 份脚本至 PVE `/root/.gemini/config/scripts/`：
    - `pve_watchdog.sh`: `50d929d0182d0afc261c29efeb1332b03272fc241d7ba66b8896a65fb8c55368`
    - `remote_watchdog.sh`: `2d69c1377f5a15ca9d16282ab1612dfb11429d8b95d2562433598e1627acfc3a`
    - `antiverse-run`: `acca4caa0dad6c275a1c91bae65f201b58f2c9cb373147108b938fa3876aca41`
  - PVE `/usr/local/bin/antiverse-run` 已对齐为 `acca4caa...`（`0755`）；未执行 `git push`。
