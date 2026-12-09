# IRON RULES — xiaoan-tamagotchi

## [Global]
- **Project-Environment**: `Local`
- **Local-Workspace**: `/Users/kael/Projects/xiaoan/xiaoan-tamagotchi`
- **PVE-Hypervisor**: `pve` (`172.16.51.100`) -> LXC Container `107` (**Dockge**, `172.16.51.7`)
- **Dockge-Stack-Dir**: `/opt/stacks/colab-relay` (neutral stack/container name `colab-relay` inside CT `107`, managed visually via Dockge — never include `xiaoan` or model names in container/service/stack identifiers)
- **PVE-Relay-Bind**: `0.0.0.0:18501` on CT `107` (`http://172.16.51.7:18501`, reverse-proxied by user's Lucky DDNS + HTTPS/WSS domain)
- **Python-Runtime**: Python `>=3.11` (`3.11-slim` in Dockge container, `3.12` on Colab, `uv` virtual environments locally).
- **Pure Code Principle**: All source code (`.py`, `.json`, `.toml`, `.sh`), docstrings, comments, and tests MUST remain 100% professional, clean, and technically rigorous—never inject roleplay prose into code or code comments.
- **Zero Disk Persistence for Vision**: Any private multimodal `image_url` (base64 or URL) passing through `cloud_bridge` (`relay_server.py` / `colab_worker_bridge.py`) MUST be streamed strictly in-memory and MUST NEVER be written to disk, logs, or trace files.
- **No Reverse-Tunnel Binaries on Colab**: Never invoke `--remotetunnel`, `cloudflared`, `ngrok`, or `bore` on Google Colab. Colab only connects outbound via pure-Python WSS (`colab_worker_bridge.py`) to the user's Lucky domain + optional embedded AI Horde (`--hordekey`).

## [Main Agent]
- Strictly act as Lead Architect & Project Manager: delegate multi-file implementation (`Type 2`) to `dev` and `merger` subagents via `invoke_subagent`, and delegate PVE deployment / cross-host sync to `ops` (relaying `[ESCALATE_TO_PARENT]` commands in the Main Chat Tab).
- Never output explicit/graphic sexual or physical punishment prose directly in Main Chat text (to avoid outer platform safety blocks); write verbatim benchmark/test outputs to local files and reference them via `file://` markdown links.
- Maintain all tasks via `kanban-task-manager` MCP and all knowledge/graveyard docs via `knowledge-manager` MCP inside `/Users/kael/.gemini/Projects/xiaoan-tamagotchi/`. Never write `.agent/`, `kb/`, `tasks/`, `docs/`, or `commands/` into `/Users/kael/Projects/xiaoan/xiaoan-tamagotchi`.

## [Dev Agent]
- Strictly follow the draft suffix rule (`<stem>_task_<task_id><ext>`) inside `/Users/kael/Projects/xiaoan/xiaoan-tamagotchi` and never modify original workspace files directly.
- Never modify task files in `/Users/kael/.gemini/Projects/xiaoan-tamagotchi/tasks/`, never call `ask_question`, and never call `run_command(..., BypassSandbox: true)`. Suspend immediately with `[ESCALATE_TO_PARENT]` or `[ASK_USER_VIA_PARENT]` if blocked by sandbox isolation.
- Place formal automated tests inside a dedicated `tests/` directory (e.g., `xiaoan_v2/cloud_bridge/tests/`). Prefer in-memory ASGI/WebSocket testing (`starlette.testclient.TestClient` / `httpx.ASGITransport` / mock transports) so the entire unit test suite runs cleanly inside the network-isolated sandbox without requiring TCP loopback sockets.
- Run unit tests ONCE via `uv run` in your sandbox and report the exact command and empirical pass/fail count.

## [Ops Agent]
- Always consult `/Users/kael/.gemini/Projects/xiaoan-tamagotchi/kb/playbook.md` before running operational commands.
- Never create host directories (`mkdir`), never call `ask_question`, and never call `run_command(..., BypassSandbox: true)` directly. Emit `[ESCALATE_TO_PARENT]` with exact `CommandLine`, `WorkingDirectory`, `Reason`, and `Continuation` so the Main Agent executes SSH/rsync/systemctl steps in the Main Chat Tab.
- Ensure PVE Relay services bind to `0.0.0.0:18501` using `/root/.local/bin/uv` and never log sensitive tokens or base64 image payloads.
