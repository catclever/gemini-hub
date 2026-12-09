# AgentK Operational Playbook

## Verified Operational Commands

### 1. Development & Test Environment (Zellij)
- **Host Binding**: Bind dev server to `0.0.0.0` for remote accessibility.
- **Launch Command**:
  ```bash
  zellij --session Antiverse action new-tab -n '[agent_k] env' -- bash -c 'cd /root/workspace/agent_k && npm run dev -w @agent-k/shoggoth -- --host 0.0.0.0; echo "Test Environment Stopped"; sleep 86400'
  ```

### 2. Submodule Development & Mainline Sync
- **Submodule Build & Typecheck**:
  ```bash
  cd /root/workspace/agent_k/core && npm test && npm run build
  cd /root/workspace/agent_k/atoms && npm run build
  ```
- **Sync Submodule Pointers to Mainline**:
  ```bash
  cd /root/workspace/agent_k && git add core libs shoggoth atoms package-lock.json && git commit -m "<commit_message>" && git push
  ```
