---
title: Operational Playbook — xiaoan-tamagotchi
description: Curated operational commands and verified network topology (relay.cathouse.host:7777
  -> CT 100 Lucky :443 -> CT 107 Dockge colab-relay :18501).
date: '2026-11-12'
---

## 1. Local Unit & Integration Testing (`xiaoan_v2/cloud_bridge`)

```bash
cd /Users/kael/Projects/xiaoan/xiaoan-tamagotchi/xiaoan_v2/cloud_bridge
uv run pytest -q
```

## 2. PVE Network & Deployment Topology (`colab-relay`)

- **Public Endpoints (via Main Router WAN `:7777` -> CT `100` Lucky `:443` -> CT `107` Dockge `:18501`)**:
  - **Public HTTPS Base URL**: `https://relay.cathouse.host:7777`
  - **Public Colab Worker WSS URL**: `wss://relay.cathouse.host:7777/worker/ws`
  - **Internal LAN Endpoint**: `http://172.16.51.7:18501`
- **PVE Hypervisor Host**: `pve` (`172.16.51.100`)
- **Reverse Proxy Container**: `CT 100` (`Cyber-Door`, `172.16.51.254:443`, Lucky TLS + WS upgrade)
- **Target Dockge Container**: `CT 107` (`DepotShip`, `172.16.51.7:18501`, stack `/opt/stacks/colab-relay`)
- **Update Stack from Mac via `pve` + `pct`**:
  ```bash
  tar --no-xattrs --no-mac-metadata \
    -C /Users/kael/Projects/xiaoan/xiaoan-tamagotchi/xiaoan_v2/cloud_bridge \
    --exclude=.venv --exclude=__pycache__ --exclude=.pytest_cache \
    -czf /tmp/colab-relay-stack.tgz .
  scp /tmp/colab-relay-stack.tgz pve:/tmp/
  ssh pve "pct push 107 /tmp/colab-relay-stack.tgz /tmp/colab-relay-stack.tgz && \
    rm -f /tmp/colab-relay-stack.tgz && \
    pct exec 107 -- sh -c 'tar -xzf /tmp/colab-relay-stack.tgz -C /opt/stacks/colab-relay && rm -f /tmp/colab-relay-stack.tgz && cd /opt/stacks/colab-relay && docker compose up -d --build && docker compose ps'"
  ```

## 3. End-to-End Verification (`verify_bridge.py`)

```bash
cd /Users/kael/Projects/xiaoan/xiaoan-tamagotchi/xiaoan_v2/cloud_bridge
uv run python verify_bridge.py \
  --base-url "https://relay.cathouse.host:7777" \
  --token "${BRIDGE_TOKEN}" \
  --mode all \
  --output-file /tmp/colab_relay_verify_out.txt
```
