# Taichi Launcher Operational Playbook

## Verified Operational Commands

| Operation | Working Directory | Command | Notes |
| :--- | :--- | :--- | :--- |
| **Package & Build App** | `/Users/kael/Projects/taichi_launcher` | `bash build_app.sh` | Builds release binary and application bundle. Requires `BypassSandbox: true`. Do not auto-restart process. |
| **Git Deploy / Push** | `/Users/kael/Projects/taichi_launcher` | `git push origin main` | Pushes verified commits to GitHub remote. Requires `BypassSandbox: true` due to network and git lock access. |

### Packaging Policy
- To package or build the project, execute `bash build_app.sh`.
- **CRITICAL RULE**: DO NOT automatically kill existing application processes (e.g., using `killall`) and DO NOT automatically restart processes after packaging or building (e.g., using `open`). The user will handle restarting the application manually.
