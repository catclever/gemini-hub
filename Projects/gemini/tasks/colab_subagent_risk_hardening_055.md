---
id: colab_subagent_risk_hardening_055
title: Colab Subagent 加固：清理遗留凭据、禁用自动切号与增加 GPU rclone 拦截
status: completed
priority: high
tags:
- colab
- pve
- security
- risk-control
session: conversation://77e8fb31-d9c8-4116-994a-e00b5108117f
---

### 变更概述
1. **清理 PVE 遗留明文凭据切片**：删除 `/tmp/rclone_probe_stage_1115398.conf`（`0644`）与 `/root/colab_staging/_tasks/holly_p5_v6_reasoning_1p6m/rclone_catclever.conf`（`0600`），并确认存在性已清空。
2. **审计 PVE `google-colab-cli` `history/`**：扫描 45 个文件（`12.79 MB`）；`probe_custom_cid_cpu.jsonl` 与 `probe_l4_pydrive.jsonl` 命中了字段名关键词（`client_secret`/`refresh_token`），进一步正则复核确认**无字面量密钥泄露**（`GOCSPX-`: `False`、`1//`: `False`、`ya29.`: `False`）。
3. **加固 `colab_cli_mcp.py`**：
   - 禁用 `colab_pve_dispatch` 与 `_build_pve_run_script` 中的自动按任务 `agy-account switch`（返回 `[AUTO_ACCOUNT_SWITCH_DISABLED]`，`_build_pve_run_script` 抛出 `ValueError`）。
   - 新增 `_check_gpu_rclone_guard` 并接入 `colab_drive_setup` / `colab_drive_sync`（默认 `allow_gpu_rclone=False`），命中 GPU 会话（`T4`/`L4`/`G2`/`G4`/`A100`/`V100`/`H100`/`Variant: GPU`）时拦截并返回 `[GPU_RCLONE_BLOCKED]`，引导改用纯 Python Drive REST v3。
   - 同步更新 `test_colab_cli_mcp.py` 并新增 2 项回归用例（自动切号拦截、GPU `rclone` 拦截）。

### 验证结论
- **Track 1（质量与单测）**：`uv run --with mcp python3 -m unittest discover -s /Users/kael/.gemini/config/plugins/colab-agent/tests -p "test_*.py" -v` -> **`Ran 47 tests in 3.893s — OK`**（47/47 全绿）。
- **Track 2（交付与同步）**：本地已生成 `.bak_20261220` 备份，Mutagen 同步状态已于终验核对；未执行 `git push`。
