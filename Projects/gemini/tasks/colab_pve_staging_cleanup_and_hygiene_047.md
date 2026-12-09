---
id: colab_pve_staging_cleanup_and_hygiene_047
title: 清理 PVE 残留并加固 colab-agent 目录卫生与清理机制
status: completed
priority: high
tags:
- colab-agent
- pve
- hygiene
session: conversation://8083f1fe-1656-47ab-a4f3-bf5553ddb2ff
---

# 清理 PVE 残留并加固 colab-agent 目录卫生与清理机制

## 任务目标与背景
1) Safely clean up finished PVE leftovers (/root/colab_staging/phase3_chunks, _direct, batch1_25_run, phase3_run, phase3b_legacy5_run, HollyShit, colab_smoke, _tasks, /tmp/p1_v3_best_pull, and finished /root/p1_v3_* files) while preserving currently running batch2_30_run and p2_p4_v3 jobs; 2) Harden colab-agent (colab.md + colab_cli_mcp.py): auto-clean _direct/<run_id> in finally, expand DEFAULT_SYNC_EXCLUDES (wandb/.uv_cache/etc.), add automatic stale staging GC + colab_pve_clean tool + cleanup_staging on cancel, and enforce strict PVE directory hygiene in colab.md and _build_worker_prompt; 3) Update and run tests/test_colab_cli_mcp.py, then sync plugin to PVE.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**:
   - `uv run --with mcp python3 -m py_compile /Users/kael/.gemini/config/plugins/colab-agent/scripts/colab_cli_mcp.py` 退出码 `0`；
   - `uv run --with mcp python3 -m unittest discover -s /Users/kael/.gemini/config/plugins/colab-agent/tests -p 'test_colab_cli_mcp.py' -v` 全量通过：`Ran 45 tests in 6.269s, OK`（覆盖 `_direct` `finally` 自动清理、`DEFAULT_SYNC_EXCLUDES` 新增 `wandb`/缓存排除、`colab_pve_clean` 安全边界与 `dry_run`、`colab_pve_pull/cancel(..., cleanup_staging=True)`、`_build_worker_prompt` 目录卫生规则、27 工具 `--self-test`）；
   - `PYTHONPATH=/Users/kael/.gemini/config/plugins/colab-agent/scripts uv run --with mcp python3 -c "import colab_cli_mcp as m; print(m.colab_pve_clean(older_than_hours=24, dry_run=True))"` 实测 PVE 返回 `{"status": "dry_run", "task_id": "", "removed_count": 0, ...}`。
2. **交付与环境流向**:
   - PVE (`Antigravity`) 已清理完毕（保留运行中的 `batch2_30_run` PID `492588`/`501425` 与 `p2_p4_v3` PID `492866`/`496015`）：`/root/colab_staging` 由 `854M` 降至 `12M`，`/tmp/p1_v3_best_pull` (`354M`) 及 `/root/p1_v3_*` 已移除，根分区可用空间恢复至 `32G`（已用 `28G / 47%`）；
   - `rsync` 同步 `colab-agent` v2.3.0 至 `Antigravity:/root/.gemini/config/plugins/colab-agent/`，并在 PVE 本地执行 `COLAB_EXEC_MODE=local uv run --with mcp python3 /root/.gemini/config/plugins/colab-agent/scripts/colab_cli_mcp.py --self-test` 验证 `status=ok, tool_count=27`。
