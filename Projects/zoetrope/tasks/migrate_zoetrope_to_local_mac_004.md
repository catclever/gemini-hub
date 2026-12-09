---
id: migrate_zoetrope_to_local_mac_004
title: 将 Zoetrope 迁回 Mac 本地并清理 PVE 同步与远端目录
status: completed
priority: medium
tags:
- setup
- local
- git
- mutagen-cleanup
session: conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30
---

# 将 Zoetrope 迁回 Mac 本地并清理 PVE 同步与远端目录

## 变更概述
应用户要求将 `zoetrope` 从 `PVE-Native` 迁回 Mac 本地 `Local` 拓扑，取消 PVE 同步以避开 PVE 4 GiB / 无 GPU 内存瓶颈：
1. 终止 `zoetrope` Mutagen 会话（`mutagen project terminate`）并移除 `/Users/kael/Projects/zoetrope/mutagen.yml` 与 `mutagen.yml.lock`。
2. 清理远端 `/root/Projects/zoetrope`（确认无独有改动后删除）。
3. 清理 `.gitignore` 中 Mutagen 段落，在 Mac 本地 `/Users/kael/Projects/zoetrope` 初始化 Git `main` 分支并提交首批构想文档。
4. 更新 `~/.gemini/Projects/zoetrope/IRON_RULES.md`（切换为 `Local` 拓扑与本地 `18090` 预览端口）与 `git_status.md`。

## 验证结论
- 质量与功能验证：`mutagen sync list` 确认已无 `zoetrope` 同步会话；`ssh Antigravity` 确认 `/root/Projects/zoetrope` 已删除（`No such file or directory`）；本地 `git status -s` 返回空（工作树干净）。
- 交付与环境流向：Mac 本地仓库 `/Users/kael/Projects/zoetrope` 已提交 `e84cf5c`（`main` 分支，`3 files changed`）。

## 验证结论
- [x] 核心逻辑已实现并通过验证
