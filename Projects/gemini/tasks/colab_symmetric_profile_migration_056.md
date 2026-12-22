---
id: colab_symmetric_profile_migration_056
title: 将 catclever Colab 账号从 /root 迁平至 /root/.colab_profiles/catclever 实现双账号对称隔离
status: completed
priority: medium
tags:
- colab
- pve
- isolation
- refactor
session: conversation://77e8fb31-d9c8-4116-994a-e00b5108117f
---

### 变更概述
将 PVE 上 `catclever`（`saint.archangel.satan@gmail.com`）的 Colab profile 从历史遗留的 `/root`（`LEGACY: yes`）无损迁移至 `/root/.colab_profiles/catclever`（`LEGACY: no`），使 `kaelina` 与 `catclever` 两个 Colab 账号目录结构 100% 平行对称，同时清理 `/root` 下的旧副本以防止误用裸 `colab` 命令意外扣费。

### 实施细节
1. **PVE 数据平移与清理**：
   - 将 `/root/.config/colab-cli`、`/root/.config/python_keyring`、`/root/.local/share/python_keyring` 完整复制至 `/root/.colab_profiles/catclever/`（权限 `0700`/`0600`）。
   - 核对 `/root/.local/share/python_keyring/keyring_pass.cfg` 仅含 `['google_2Dcolab_2Dcli']` 后删除 `/root` 下的 3 个旧目录。
2. **配置与单测同步**：
   - 更新 `config/plugins/colab-agent/accounts.json`（备份 `accounts.json.bak_20261222`）：`catclever.pve_home` -> `/root/.colab_profiles/catclever`，`local_home` -> `~/.colab_profiles/catclever`。
   - 更新 `config/plugins/colab-agent/tests/test_colab_cli_mcp.py`（备份 `test_colab_cli_mcp.py.bak_20261222`）中的 `test_draft_accounts_json_schema` 断言。

### 验证结论
- **Track 1（质量与实机验收）**：
  - `uv run --with mcp python3 -m unittest discover -s /Users/kael/.gemini/config/plugins/colab-agent/tests -p "test_*.py" -v` -> **`Ran 47 tests in 5.045s — OK`**（47/47 全绿）。
  - PVE 实机验收：`colab-as --list` 显示 `kaelina`（`/root/.colab_profiles/kaelina`, `LEGACY: no`）与 `catclever`（`/root/.colab_profiles/catclever`, `LEGACY: no`）完全平行；清理 `/root` 旧副本后 `colab-as catclever whoami` 仍免登录返回 `saint.archangel.satan@gmail.com`、`colab-as catclever usage` 返回 `3401.22 compute units / Active assignments: 0`、`colab-as kaelina whoami` 返回 `kaelina1029@gmail.com`；裸 `colab whoami` 已不再自动登录 `catclever`。
- **Track 2（交付与同步）**：
  - Mutagen 已字节级同步至 PVE：`accounts.json` (`634a4569...`)、`test_colab_cli_mcp.py` (`8b774789...`) 双端 SHA-256 一致；未执行 `git push`。
