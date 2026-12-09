---
id: colab_multi_account_config_and_concurrent_profiles_039
title: Support concurrent multi-account Colab Pro+ profiles with config-driven default
  account
status: completed
priority: high
tags:
- colab
- mcp
- multi-account
- pve
session: 15117921-db17-4c92-8bae-abfa3d67afff
---

# Support concurrent multi-account Colab Pro+ profiles with config-driven default account

## 任务目标与背景
Add multi-account concurrent Google Colab Pro+ support to colab-agent: config-driven default_account in accounts.json (defaulting to kaelina while preserving existing saint.archangel.satan@gmail.com as catclever on PVE /root without disrupting active sessions), per-profile HOME/XDG keyring isolation in colab_cli_mcp.py (all 16 Track 1 tools + Track 2 colab_pve_dispatch/cancel/list + new colab_accounts tool), PVE colab-as wrapper script, colab.md docs, and unit tests. Referenced KB: kb/colab_pve_resident_subagent_architecture.md, kb/antiverse_agy_resident_after_done.md, kb/graveyard/agy_oauth_hijack_and_cli_gotchas.md.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **单测（Dev 单次全量 + 联调补丁回归）**:
  - `dev` 沙箱单次运行全量单测 + 语法 + 自检：`bash -n colab_as_task_...sh`（exit 0）、`--self-test`（`tool_count: 24`, `default_account: "kaelina"`）、`unittest discover -s tests -p "test_*.py" -v` -> **Ran 32 tests in 1.257s — OK (32 passed, 0 failed)**。
  - 实机联调发现 `keyrings.alt.file.PlaintextKeyring` 会将 `keyring_pass.cfg` 中的节名/键名转义为 `[google_2Dcolab_2Dcli]` 与 `oauth_5ftoken`，已热修 `_has_plaintext_keyring_token()` 与 `_probe_accounts_pve()` 并运行定向回归：`unittest discover -s tests -p test_colab_cli_mcp.py -k TestColabAccountsTool -v` -> **Ran 4 tests in 0.008s — OK**。
- **Mac & PVE 实机无损联调**:
  - Mac `--self-test`: `exec_mode: "pve_bridge"`, `tool_count: 24`（含 `colab_accounts`）, `accounts_config_exists: true`, `default_account: "kaelina"`, `configured_accounts: ["kaelina", "catclever"]`。
  - PVE `--self-test`（`uv run /root/.gemini/config/plugins/colab-agent/scripts/colab_cli_mcp.py --self-test`）: `exec_mode: "local"`, `tool_count: 24`, `default_account: "kaelina"`。
  - PVE `/usr/local/bin/colab-as --list`、`/usr/local/bin/colab-as catclever whoami`（`Email: saint.archangel.satan@gmail.com`）、`/usr/local/bin/colab-as catclever sessions` 均通过，现有 `/root` OAuth 与目录零破坏。
  - Mac -> PVE 实机 `colab_accounts(probe_live=True)`：
    - `kaelina` (`kaelina1029@gmail.com`): `is_default: true`, `authenticated: false`, `needs_login: true`（无阻塞，直接返回 1 行登录命令 `ssh Antigravity -t 'colab-as kaelina usage'`）。
    - `catclever` (`saint.archangel.satan@gmail.com`): `is_legacy_home: true`, `authenticated: true`, `live_email: "saint.archangel.satan@gmail.com"`, `Current balance: 1434.41 compute units`。
  - 未知账号 fail-fast（`colab_usage(colab_account="nonexistent")`）返回 `exit_code: 2` 并列出有效账号；未登录账号快速失败（`colab_usage(colab_account="kaelina")`）秒返 `[AUTH_REQUIRED]` 登录提示，不挂死。

### 2. 交付轨迹（Delivery Trace）
- 变更文件（已通过 Mutagen 自动同步至 PVE `/root/.gemini/config/plugins/colab-agent/`）：
  - `config/plugins/colab-agent/accounts.json`（新增，动态读取，`default_account: "kaelina"`）
  - `config/plugins/colab-agent/scripts/colab-as`（新增，`0755`，PVE 已软链 `/usr/local/bin/colab-as`）
  - `config/plugins/colab-agent/scripts/colab_cli_mcp.py`（原版已备份至 `colab_cli_mcp.bak.py`）
  - `config/plugins/colab-agent/agents/colab.md`（保留 `model: inherit` 与 `tools: [read_file, manage_task]` frontmatter 不变，更新正文多账号规则）
  - `config/plugins/colab-agent/plugin.json`（`v2.1.0`）
  - `config/plugins/colab-agent/tests/test_colab_cli_mcp.py`（32 项单测）
- PVE 隔离目录已预初始化：`/root/.colab_profiles/kaelina/.config/python_keyring/keyringrc.cfg`（`PlaintextKeyring`, `0600`）。
- 知识库已同步更新：`Projects/gemini/kb/colab_pve_resident_subagent_architecture.md`。
- 状态置为 `in_review`，待用户完成 `kaelina` 一次性 OAuth 登录并验收后标记 `completed` 并回收 `dev` 子代理。

### 3. 最终双账号在线验收（2026-12-03 18:06 CST）
- 用户完成 `kaelina` 一次性 PVE OAuth 登录后，Mac → PVE 实机执行 `colab_accounts(probe_live=True)` 与默认 `colab_usage()` 均通过：
  - `kaelina` (`kaelina1029@gmail.com`, `is_default: true`): `authenticated: true`, `Current balance: 2500.00 compute units`, `Active assignments: 0`。
  - `catclever` (`saint.archangel.satan@gmail.com`, `is_legacy_home: true`): `authenticated: true`, `Current balance: 1434.41 compute units`, `Active assignments: 0`。
  - 默认 `colab_usage()` 无参数调用准确路由至 `kaelina`（`2500.00 compute units`），双 Pro+ 账号同时在线且完全隔离，验收闭环。
