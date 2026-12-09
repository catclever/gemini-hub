---
id: subagent_parent_escalation_and_single_test_rule_029
title: 落地子代理父级代提权交互软协议与单元测试单次执行规范
status: completed
priority: high
tags:
- subagent
- sandbox
- unit-test
- protocol
session: conversation://004e9919-bbd9-4cad-a6ce-433f812aed78
---

# 落地子代理父级代提权交互软协议与单元测试单次执行规范

## 任务目标与背景
升级全局软协议（GEMINI.md、dev/merger/ops 子代理定义、dev-manager/ops-manager/descartes-dispatch 技能及冲突 IRON_RULES.md）：1) 确立子代理禁止擅自触发 BypassSandbox/ask_question 弹窗、统一通过 [ESCALATE_TO_PARENT] / [ASK_USER_VIA_PARENT] 交由父代理在主窗口代提权与交互；2) 确立单测全局单次执行与结果复用准则，消除父代理合并后及 Descartes 手动验收时的重复单测。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 实施变更明细
- 全局规则：[`GEMINI.md`](file:///Users/kael/Library/XDG_Exile/gemini/GEMINI.md) 新增 `Parent-Delegated Escalation & Zero Sub-Agent Popups Rule` 与 `Single-Run Unit Test Rule`（复用 `dev` 单测实测证据、严禁合并后重复重跑）。
- 子代理定义：升级 [`dev.yaml`](file:///Users/kael/Library/XDG_Exile/gemini/config/plugins/dev-team/agents/dev.yaml)、[`merger.yaml`](file:///Users/kael/Library/XDG_Exile/gemini/config/plugins/dev-team/agents/merger.yaml)、[`ops.yaml`](file:///Users/kael/Library/XDG_Exile/gemini/config/plugins/dev-team/agents/ops.yaml)，统一注入父代理代提权与交互协议（`[ESCALATE_TO_PARENT]` / `[ASK_USER_VIA_PARENT]`，严禁子代理擅自调用未持久放行的 `BypassSandbox: true` 或 `ask_question`）及单测单次执行规则（含 `[POST_MERGE_TEST_REQUIRED]` 后缀导入例外）。
- 技能与项目铁律同步：更新 [`dev-manager/SKILL.md`](file:///Users/kael/Library/XDG_Exile/gemini/config/plugins/dev-team/skills/dev-manager/SKILL.md)、[`ops-manager/SKILL.md`](file:///Users/kael/Library/XDG_Exile/gemini/config/plugins/dev-team/skills/ops-manager/SKILL.md)、[`project-manager/SKILL.md`](file:///Users/kael/Library/XDG_Exile/gemini/config/plugins/dev-team/skills/project-manager/SKILL.md)、[`descartes-dispatch/SKILL.md`](file:///Users/kael/Library/XDG_Exile/gemini/config/plugins/dev-team/skills/descartes-dispatch/SKILL.md)（去除手动合并前第 3 次冗余测试）及 [`Projects/fun.upup.musicfree/IRON_RULES.md`](file:///Users/kael/Library/XDG_Exile/gemini/Projects/fun.upup.musicfree/IRON_RULES.md)。
- 知识沉淀：通过 `kb_record` 写入 [`Projects/gemini/kb/subagent_parent_escalation_and_single_test_protocol.md`](file:///Users/kael/Library/XDG_Exile/gemini/Projects/gemini/kb/subagent_parent_escalation_and_single_test_protocol.md)。

## 验证结论
1. **质量与功能验证**：执行 `/usr/bin/python3` 协议令牌断言校验（`GEMINI.md`、`fun.upup.musicfree/IRON_RULES.md`、`kb/subagent_parent_escalation_and_single_test_protocol.md`）输出 `VERIFIED_OK: 3 workspace documents checked, 0 errors`（退出码 `0`）；全量回读核验 `dev.yaml`、`merger.yaml`、`ops.yaml` 块标量缩进与字段完整性，确认 `0` 语法异常。
2. **交付与环境流向**：本地中央配置仓（`/Users/kael/Library/XDG_Exile/gemini`，即 `~/.gemini` 软链源）已实时生效（未执行远端 `git push`）；知识库索引 `Projects/gemini/kb/knowledge.md` 与看板任务 `subagent_parent_escalation_and_single_test_rule_029` 已同步闭环。
