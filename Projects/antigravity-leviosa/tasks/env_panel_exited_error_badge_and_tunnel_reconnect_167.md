---
id: env_panel_exited_error_badge_and_tunnel_reconnect_167
title: env_panel 非零退出红灯角标、tunnel 自动重连与 zoetrope 孤儿清理
status: completed
priority: medium
tags:
- env_panel
- tunnel
- cleanup
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# env_panel 非零退出红灯角标、tunnel 自动重连与 zoetrope 孤儿清理

## 变更概述
1) env_panel.js：normalizeServiceItem 透传 exit_status，新增 isErrorServiceStatus()，让非零退出的 exited 服务也亮红灯并计入角标/tab 计数，tooltip 附带 exit code；2) 将 Rameau tunnel 改为带 -o ControlMaster=no / 缩短心跳 / 2s 重连循环并重启恢复；3) 清理 zoetrope stage 12/24 遗留孤儿进程 (PID 12350/12351) 与失效 Zellij 会话，释放 18090 端口。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证**：
  - `env_panel.js` 语法检查：`node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/env_panel.js` → exit `0`。
  - `normalizeServiceItem` 冒烟验证：`NORMALIZE_OK { a_exit: 255, b_exit: 0 }`（非零 `exit_status` 与 `0` 均正确透传）。
  - `Rameau` `tunnel` 重启后实测：`lsof -iTCP:5217 -sTCP:LISTEN` 显示 `ssh` PID `66477` 正常监听，`curl http://localhost:5217/` → `TUNNEL_HTTP=200`，`envctl.py list --no-pve --json` → `status: "running", running: true`。
  - `zoetrope` `stage` 清理后实测：`PID 12350/12351` 已结束，`envctl.py stop zoetrope -s stage` 成功，`lsof -iTCP:18090` → `PORT_18090_FREE`，`envctl.py list --no-pve --json` → `status: "stopped", running: false`。
- **交付追踪**：
  - 已更新：[env_panel.js](file:///Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/env_panel.js)
  - 已更新注册：[services.json](file:///Users/kael/.gemini/Projects/services.json)（经 `envctl.py register` 原子写入）
