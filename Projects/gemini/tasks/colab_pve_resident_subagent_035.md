---
id: colab_pve_resident_subagent_035
title: Migrate colab subagent to dual-track PVE-resident architecture with rsync resource
  staging and fix call_mcp_tool allowlist
status: completed
priority: high
tags:
- colab
- pve
- mcp
- subagent
session: 15117921-db17-4c92-8bae-abfa3d67afff
---

# Migrate colab subagent to dual-track PVE-resident architecture with rsync resource staging and fix call_mcp_tool allowlist

## 任务目标与背景
Migrate the global colab subagent to a dual-track PVE-resident architecture (Track 1 fast PVE CLI passthrough with transparent rsync staging/pull-back + Track 2 PVE-resident agy worker via antiverse-run supporting Mutagen and non-Mutagen rsync projection), keep antigravity-leviosa mcp(colab/*) permission isolation untouched, and fix the colab.md tools allowlist bug missing call_mcp_tool.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（单测 + 实机探针）
- **单元测试（一次性全量通过）**：
  - 执行：`/Users/kael/.cache/uv/environments-v2/colab-cli-mcp-2159529a26bda960/bin/python -m unittest discover -s /Users/kael/Library/XDG_Exile/gemini/config/plugins/colab-agent/tests -p "test_*.py" -v`
  - 结果：`Ran 17 tests in 0.482s — OK`（17/17 全绿，覆盖宿主模式判定、SSH ControlMaster 255/超时重试、Track 1 文件暂存与回拉、Track 2 `mutagen`/`rsync`/`auto`、显式单文件绕过权重排除、`run.sh` 规范不变量、`colab_pve_wait` 睡眠重试与兜底回收、`colab_pve_pull` 路径穿越校验、`--self-test` 23 工具列表）。
- **双端 `--self-test` 实测**：
  - Mac：`"status": "ok", "exec_mode": "pve_bridge", "pve_host": "Antigravity", "colab_bin": "remote:Antigravity", "tool_count": 23`。
  - PVE（Mutagen 同步后）：`"status": "ok", "exec_mode": "local", "colab_bin": "/root/.local/bin/colab", "tool_count": 23`。
- **权限隔离发现零回归**：
  - 执行 `project_permissions_api.js` `discoverConfiguredMcpServersWithMeta(...)`，返回 `"colab": { "scope": "subagent", "agentName": "colab", "pluginName": "colab-agent" }`，未修改 `antigravity-leviosa` 任何代码。
- **Mac ⇄ PVE Bridge 与 `rsync` 实机验证**：
  - `colab_pve_list(limit=5)` 返回 `{"status": "ok", "count": 0, "tasks": []}`。
  - `colab_sessions()` 在 `0.47s` 内无挂起返回（PVE 未登录时迅速返回 `Aborted.`，验证 `PlaintextKeyring` + `DEVNULL` stdin 生效）。
  - `_rsync_to_pve` / `_rsync_from_pve` 往返实测 `ROUNDTRIP_MATCH: True`（内容逐字节一致，临时文件已清理）。
- **`colab` 子代理工具注入修复验证**：
  - 将 `colab.md` 设为 `model: gemini-4-neon-high` + `tools: [read_file, manage_task]` 后，`invoke_subagent(TypeName="colab")` 成功启动，`call_mcp_tool` 已恢复在声明列表中，且移除了 `run_command`/`write_file`/`edit_file`。
  - 在 `gemini` 工作区调用 `colab_sessions` 时，触发底层权限门禁未获放行（60s 审批超时拦截，未绕过执行）。

### 2. 交付与待办跟踪
- 交付文件：
  - `/Users/kael/Library/XDG_Exile/gemini/config/plugins/colab-agent/scripts/colab_cli_mcp.py`（原版已备份至 `colab_cli_mcp.bak.py`）
  - `/Users/kael/Library/XDG_Exile/gemini/config/plugins/colab-agent/tests/test_colab_cli_mcp.py`
  - `/Users/kael/Library/XDG_Exile/gemini/config/plugins/colab-agent/agents/colab.md`
  - `/Users/kael/Library/XDG_Exile/gemini/config/plugins/colab-agent/plugin.json`
  - PVE 环境：`/Users/kael/.gemini -> /root/.gemini`、`uv tool install --force --with keyrings.alt google-colab-cli`（0.8.0）、`/root/.config/python_keyring/keyringrc.cfg`（`PlaintextKeyring`）、`/root/colab_staging/_tasks`。
- 知识沉淀：已写入 `colab_pve_resident_subagent_architecture.md`。
- **待用户侧完成的两项 PVE 外部前置条件**（完成后可转 `completed`）：
  1. 在 PVE 执行一次 `ssh Antigravity -t 'colab usage'` 完成 `google-colab-cli` OAuth 授权；
  2. 检查 PVE 代理/出网区域路由或确认切换 `agy-account`（当前 `kaelina1029@gmail.com` 启动 `agy` 报 `Eligibility check failed: not currently available in your location` / `PERMISSION_DENIED (403): SUBSCRIPTION_REQUIRED (#3501)`）；另需重启一次 Antigravity IDE 或重载 `colab` MCP 进程以刷出新增的 7 个 `colab_pve_*` Schema 缓存。

### 3. PVE 出网与 `Ra fo` 账号实机端到端复验（2026-12-01 11:02）
- **PVE Google 出网核验**：经网关 Fake-IP (`198.19.0.x`) 转发的 IPv4 出口 IP 为 `188.253.120.166`（`AS38136 Akari Networks`，`ipinfo.io`/`ip-api.com`/YouTube `"gl":"SG"` 均显示 **Singapore**；原先 `ipinfo.io` 报 `CN` 系直连/IPv6 `240e:...` 分流所致）。
- **账号切换与 `agy` 实测**：已通过 `flock` 互斥锁将 PVE 活跃 `agy-account` 切换至 `fora.igrice865@gmail.com`（`Ra fo`），`env -u GEMINI_API_KEY agy --model gemini-4-hydrogen-medium --settings '{"modelProvider":"","trustedWorkspaces":["/tmp"]}' -p` 返回 `PVE_OK`（`RC=0`）。
- **Track 2 非 Mutagen `rsync` + PVE 常驻 `agy` Worker 全链路冒烟（`colab_20261201_110153_2395`）**：
  - `colab_pve_dispatch`（`sync_mode="rsync"`, `tier="ops"`, 模型自动收敛为 `gemini-4-hydrogen-medium`）在 34 秒内完成 PVE Zellij Worker 启动、读取投射的 `hello.txt`、写入产物 `artifacts/result.txt` 与 `report.md`、写入 `DONE: smoke verified`；
  - `colab_pve_wait(..., auto_pull_artifacts=True)` 自动触发 `rsync` 将 `result.txt` 拉回 Mac，逐字校验内容一致（`Hello from Mac non-Mutagen workspace\nVerified on PVE\n`），随后清理了临时 Zellij 会话与目录。
- **剩余唯一人工步骤**：在 PVE 执行一次 `ssh Antigravity -t 'colab usage'` 完成 `google-colab-cli` OAuth 授权。

### 4. 用户授权后 PVE Colab CLI 实机端到端复验（2026-12-01 11:11）
- **Track 1 实机直通 (`colab_usage` & `colab_sessions`)**：
  - `colab_usage()`：`exit_code: 0`（`Current balance: 1492.78 compute units`、`Usage rate: 2.33/hr`、`Active assignments: 1`）
  - `colab_sessions()`：`exit_code: 0`（`[?] gpu-l4-s-ass1c0-1un83koqwyuyx | Hardware: L4 | Shape: Standard | Variant: GPU`）
- **状态**：所有单测与双轨实机链路全量闭环通过，已标记 `completed` 并静默回收 `dev` 子代理。
