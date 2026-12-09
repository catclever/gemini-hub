---
id: gemini_hub_daily_auto_sync_053
title: Configure daily LaunchAgent sync for Projects, GEMINI.md, and kb
status: completed
priority: medium
tags:
- automation
- launchd
- git
session: conversation://6c49772d-d79e-4a9d-9ef8-431776fa68f8
---

# Configure daily LaunchAgent sync for Projects, GEMINI.md, and kb

## 变更概述
Create config/scripts/sync_gemini_hub.sh to sync only Projects/, GEMINI.md, and kb/ to origin/main, and configure macOS LaunchAgent com.kael.sync-gemini-hub to run daily at 23:30 with logs in ~/Library/Logs/sync_gemini_hub.log.

## 验证结论
- [x] 核心逻辑已实现并通过验证
