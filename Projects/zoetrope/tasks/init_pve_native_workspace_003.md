---
id: init_pve_native_workspace_003
title: 初始化 Zoetrope PVE-Native 拓扑、Mutagen 同步与 PVE Git 仓库
status: completed
priority: medium
tags:
- setup
- pve-native
- mutagen
- git
session: conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30
---

# 初始化 Zoetrope PVE-Native 拓扑、Mutagen 同步与 PVE Git 仓库

## 变更概述
按 `project-manager` 与 `setup-mutagen` 规范完成 `zoetrope` 的 `PVE-Native`（Thin-Client Git）项目环境初始化：
1. 生成 `/Users/kael/Projects/zoetrope/mutagen.yml`（Python/Node/Blender 忽略规则 + `vcs: true`）与 `.gitignore`（排除 `mutagen.yml.lock` 等构建与临时文件）。
2. 启动 `mutagen project start` 建立 `/Users/kael/Projects/zoetrope` <-> `Antigravity:/root/Projects/zoetrope` 双向同步并 `flush` 验证。
3. 在 PVE 端 `/root/Projects/zoetrope` 初始化 Git `main` 分支并提交首批构想文档（Mac 端保持无 `.git` 瘦客户端）。
4. 在 `~/.gemini/Projects/zoetrope/` 补齐 `IRON_RULES.md`（注入 PVE-Native 铁律与 `18090` 专属预览端口）、`git_status.md` 及标准元数据目录树（`docs/`, `design/`, `commands/`, `kb/graveyard/`）。

## 验证结论
- 质量与功能验证：`mutagen project list` 确认 `zoetrope`（`sync_a4gvkyVn0U1FG6JgBY2W8oYHHWqsHJ9ouQXLv11Rc49`）Alpha/Beta 均 `Connected: Yes`（`Status: Watching for changes`），`5 files (22 kB)` 双向同步完成；PVE `git status -s` 返回空（工作树干净）。
- 交付与环境流向：PVE Commit `67fb81d`（`main` 分支，`4 files changed`）已提交于 `Antigravity:/root/Projects/zoetrope`。

## 验证结论
- [x] 核心逻辑已实现并通过验证
