---
id: colab_rclone_drive_sync_and_auth_040
title: Implement headless multi-account rclone Google Drive integration for PVE and
  Colab VMs
status: completed
priority: high
tags:
- colab
- rclone
- gdrive
- pve
session: conversation://15117921-db17-4c92-8bae-abfa3d67afff
---

# Implement headless multi-account rclone Google Drive integration for PVE and Colab VMs

## 任务目标与背景
Upgrade colab-agent plugin (v2.2.0) and PVE host with headless multi-account rclone Google Drive API v3 support, replacing error-prone interactive colab drivemount / DriveFS 404 workflows.

Key deliverables:
- Install official rclone (linux/amd64) on PVE (/usr/local/bin/rclone) and isolate master OAuth tokens in PVE /root/.config/rclone/rclone.conf (0600, never synced to Git/Mac)
- Extend accounts.json with rclone_remote mapping (kaelina -> gdrive_kaelina, catclever -> gdrive_catclever)
- Add scripts/colab-gdrive-auth CLI helper to authorize Mac browser OAuth tokens directly into PVE rclone.conf and verify quota
- Upgrade colab_cli_mcp.py to 26 tools (+colab_drive_setup, +colab_drive_sync) with zero-secret-leak colab upload staging, batched rclone probing in colab_accounts(probe_live=True), and updated worker SOP
- Update agents/colab.md, plugin.json, and unit tests in tests/test_colab_cli_mcp.py

KB refs: Projects/gemini/kb/colab_pve_resident_subagent_architecture.md, Projects/gemini/kb/graveyard/agy_oauth_hijack_and_cli_gotchas.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **单测与语法（Dev 单次全量执行，主 Agent 直接复用）**:
  - `bash -n config/plugins/colab-agent/scripts/colab_gdrive_auth_task_colab_rclone_drive_sync_and_auth_040.sh`: exit code `0`。
  - Draft `--self-test`: exit code `0`, `tool_count: 26`, `default_account: "kaelina"`, `rclone_config_path: "/root/.config/rclone/rclone.conf"`。
  - `COLAB_MCP_MODULE_PATH=... COLAB_GDRIVE_AUTH_PATH=... COLAB_ACCOUNTS_DRAFT_PATH=... python -m unittest discover -s config/plugins/colab-agent/tests -p "test_*.py" -v` -> **Ran 43 tests in 5.753s — OK (43 passed, 0 failed, 0 errors, 0 skipped)**（完整覆盖 `colab_drive_setup`、`colab_drive_sync`、`colab_accounts` rclone 探活、`colab-gdrive-auth`、`history/*.jsonl` 零 token 注入与 `bootstrap_py`/`sync_py` 沙箱实跑）。
- **Mac & PVE 实机联调**:
  - PVE 实机安装官方静态 `rclone v1.76.0`（`/usr/local/bin/rclone`）并创建隔离主配置 `/root/.config/rclone/rclone.conf`（目录 `0700`、文件 `0600`）。
  - Mac 与 PVE 双端合并后 `--self-test` 均返回 `tool_count: 26`（新增 `colab_drive_setup`、`colab_drive_sync`）、`default_account: "kaelina"`、`rclone_config_path: "/root/.config/rclone/rclone.conf"`。
  - `/opt/homebrew/bin/colab-gdrive-auth --list` / `--status` 与 PVE Bridge `colab_accounts(probe_live=True)` 均正确探测 `rclone_installed: true`、`rclone_configured: false`（等待 OAuth 授权），Colab 双 Pro+ 账号在线（`kaelina`: 2489.15 CU；`catclever`: 1428.06 CU）。
  - `colab_drive_setup(colab_account="kaelina")` 在未授权时准确拦截返回 `status: "setup_required"` 与 `[RCLONE_AUTH_REQUIRED]` 指引，不挂死。

### 2. 交付轨迹（Delivery Trace）
- 正式落盘文件（Mutagen 已确认同步至 PVE `/root/.gemini/config/plugins/colab-agent/`）：
  - `config/plugins/colab-agent/accounts.json`（备份在 `accounts.bak.json`，新增 `rclone_remote`: `gdrive_kaelina` / `gdrive_catclever`）
  - `config/plugins/colab-agent/scripts/colab_cli_mcp.py`（备份在 `colab_cli_mcp.bak.py`，v2.2.0 / 26 工具）
  - `config/plugins/colab-agent/scripts/colab-gdrive-auth`（`0755`，已软链到 Mac `/opt/homebrew/bin/colab-gdrive-auth` 与 PVE `/usr/local/bin/colab-gdrive-auth`）
  - `config/plugins/colab-agent/agents/colab.md`（保留 `model: inherit` 与 `tools: [read_file, manage_task]` frontmatter 不变，升级正文 `rclone` 默认工作流与安全约束）
  - `config/plugins/colab-agent/plugin.json`（升级至 `v2.2.0`）
  - `config/plugins/colab-agent/tests/test_colab_cli_mcp.py`（43 项单测）
- 知识库已同步：`Projects/gemini/kb/colab_pve_resident_subagent_architecture.md`。
- 状态置为 `in_review`，待用户完成一次性 `colab-gdrive-auth` OAuth 授权与验收后标记 `completed` 并回收 `dev` 子代理。

### 3. 最终双账号授权与实机端到端验收（2026-12-04 11:26 CST）
- 用户在 Mac 终端完成一次性 `colab-gdrive-auth` OAuth 授权后，Mac → PVE 实机核验全部通过：
  - `/root/.config/rclone/rclone.conf` 权限 `-rw-------`（`0600`），仅保留在 PVE。
  - `colab_accounts(probe_live=True)` 返回双账号全绿在线：
    - `kaelina` (`kaelina1029@gmail.com`, default): Colab 已登录（活跃 `[psy-v2]` A100 未受任何干扰，`2485.54 CU`）；`rclone` (`gdrive_kaelina:`) `rclone_authenticated: true`，`30.00 TB total, 0 B used`。
    - `catclever` (`saint.archangel.satan@gmail.com`): Colab 已登录（`1428.06 CU`, `Active assignments: 0`）；`rclone` (`gdrive_catclever:`) `rclone_authenticated: true`，`5.00 TB total, 374.8 GB used`。
  - PVE 实机 `rclone lsd gdrive_kaelina: --max-depth 1` 验证快捷方式直读正常：根目录可见 `Colab Notebooks`、`Colab Notebooks (catclever)`、`hollyshit`（下含 `checkpoints`、`data`、`embs`）、`magician`（下含 `data`、`models`）。
- 验收闭环，任务完成。
