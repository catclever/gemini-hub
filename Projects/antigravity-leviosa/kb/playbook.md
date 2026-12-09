---
title: Antigravity Leviosa Operational Playbook
description: Operational commands for dashboard generation, Git release, and deep
  archive cloud offload/restore via pve rclone alist:115.
date: '2026-11-11'
---

# Antigravity Leviosa Operational Playbook

## Verified Operational Commands

### 1. Dashboard Generation
```bash
python3 commands/generate_dashboard.py
```

### 2. Git Release & Deployment
- Working Directory: `/Users/kael/Projects/antigravity-leviosa`
- Command:
  ```bash
  git add -A && git commit -m "<commit_message>" && git push origin main
  ```

### 3. Deep Archive Cloud Offload & Cold Restore (`alist:115` via `pve`)
- Execution Workspace: `/Users/kael/Library/Services/taichi/apps/com.google.antigravity`
- Host & Remote Parameters:
  - Staging Host: `pve` (Proxmox host via passwordless `ssh pve` / `scp ... pve:/tmp/...`; NEVER run `mkdir` on `pve`)
  - Rclone Destination: `alist:115/Repository/antigravity-archives`
  - Archive Directory: `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/archives`
- Batch Offload All Local Deep Archives (verifies `rclone lsjson` byte size before local eviction):
  ```bash
  node /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/agy_archive.js offload --all --json
  ```
- Single Conversation Cold Restore:
  ```bash
  node /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/agy_archive.js restore <uuid> --json
  ```
