---
id: standardize_pve_ssh_target_routing_058
title: 规范化 PVE 宿主机与 CT 109 (Antigravity) SSH 路由规则及技能文案
status: completed
priority: medium
tags:
- pve
- ssh-routing
- global-rules
- docs
session: conversation://9f417707-4fc4-4271-8fe7-b37dd0f29021
---

# 规范化 PVE 宿主机与 CT 109 (Antigravity) SSH 路由规则及技能文案

## 变更概述
规范化全局 PVE SSH 路由与技能文案，明确区分 `ssh Antigravity` (172.16.51.19, CT 109 unprivileged LXC 开发/算力节点) 与 `ssh pve` (172.16.51.100, PVE 宿主机，默认承载 `rclone` 网络挂载与宿主级操作)。

变更范围（6 个文件）：
- `GEMINI.md`（全局规则）：在 `## II.` 新增 `PVE SSH Target Routing` 路由铁律（+4 行）
- `config/plugins/dev-team/skills/pve-dispatch/SKILL.md`：更新标题与 SSH 路由提示
- `config/plugins/dev-team/skills/setup-mutagen/SKILL.md`：统一为 CT 109 (`Antigravity`) 开发节点并注明与 `ssh pve` 区分
- `config/plugins/dev-team/skills/dev-server/SKILL.md`：注明 `ssh Antigravity` 为 CT 109 开发节点而非宿主机
- `kb/colab-usage.md`：将 5 处混淆表述修正为 CT 109 (`Antigravity`) 并标注 `rclone-tianyi.service` 等宿主挂载走 `ssh pve`
- `config/plugins/colab-agent/skills/colab-usage/SKILL.md`：将 4 处混淆表述修正为 CT 109 (`Antigravity`) 并标注宿主挂载走 `ssh pve`

验证结论：
- 质量与功能验证：`grep -rn -E "PVE 宿主机|Antigravity PVE server|PVE host / Mac" <6 files>` 仅命中 `GEMINI.md:42` 中 `ssh pve (172.16.51.100, PVE 宿主机)` 这一处准确定义，0 处残留误导性表述；`git diff --stat GEMINI.md kb/colab-usage.md` 返回 `2 files changed, 9 insertions(+), 5 deletions(-)`。
- 交付与环境流向：本地配置目录 `/Users/kael/Library/XDG_Exile/gemini`（`~/.gemini` 软链指向此处）原地生效，未执行 `git commit/push`。

## 验证结论
- [x] 核心逻辑已实现并通过验证
