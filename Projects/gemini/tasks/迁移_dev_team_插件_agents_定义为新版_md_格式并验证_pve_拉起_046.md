---
id: 迁移_dev_team_插件_agents_定义为新版_md_格式并验证_pve_拉起_046
title: 迁移 dev-team 插件 agents 定义为新版 .md 格式并验证 PVE 拉起
status: completed
priority: medium
tags: []
session: conversation://2eda3cfc-f63b-4da4-886b-d60832d89c65
---

# 迁移 dev-team 插件 agents 定义为新版 .md 格式并验证 PVE 拉起

## 任务目标与背景
将 config/plugins/dev-team/agents/ 下的 dev.yaml、ops.yaml、merger.yaml 迁移为新版 Antigravity CLI 识别的 Markdown (.md) 格式（YAML frontmatter + 原 system_prompt 正文），确保同时兼容本地 invoke_subagent 与 PVE agy --agent dev/ops 调度，并通过 Mutagen 同步到 PVE 实测验证。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - 将 `config/plugins/dev-team/agents/` 下的 `dev.yaml`、`ops.yaml`、`merger.yaml` 迁移为新版 Markdown frontmatter 格式（`dev.md`、`ops.md`、`merger.md`，设 `subagent: true`、`mainAgent: true`、`model: inherit` 及显式 `tools`，不写入 `call_mcp_tool`），并删除旧 `.yaml` 文件。
   - 在 PVE 上执行 `agy plugins list` 与 `agy agents`，`dev-team (1.0.0)` 识别结果由 `12 skills` 恢复为 `12 skills, 3 agents`（`dev`、`merger`、`ops`）。
   - 在 PVE `/tmp` 下实测执行 `env -u GEMINI_API_KEY agy --dangerously-skip-permissions --agent dev --settings '{"modelProvider":"","trustedWorkspaces":["/tmp"]}' --model "gemini-4-hydrogen-high" -p "..."` 与 `--agent ops --model "gemini-4-hydrogen-medium"`，分别输出 `PVE_DEV_OK` 与 `PVE_OPS_OK`（退出码 `0`）。
2. **交付追踪**：
   - 本地 `config/plugins/dev-team/agents/{dev,ops,merger}.md` 已通过 `mutagen sync flush gemini-brain` 实时同步至 PVE `/root/.gemini/config/plugins/dev-team/agents/`（仅保留 3 个 `.md` 文件，无旧 `.yaml` 残留）；尚未执行中央仓库 `git commit`/`push`（工作区另有历史未提交修改）。
