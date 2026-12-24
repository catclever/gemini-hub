---
id: kb_domain_reorg_and_graveyard_backfill_058
title: invoker 知识库 8 域分域重组与 graveyard 负面避坑回填
status: completed
priority: medium
tags:
- kb
- governance
- invoker
session: conversation://2cdb9b45-97b0-41ec-848c-695a9a5cd9e0
---

# invoker 知识库 8 域分域重组与 graveyard 负面避坑回填

## 任务目标与背景
在不破坏历史实验战报与物理文件扁平路径的前提下，整理规范 invoker 知识库（~/.gemini/Projects/invoker/kb/）：
1. 按 8 个清晰研究领域（architecture-ops / substrate-sae-corpus / gearbox-alidade / slot2-cognition / slot3-attitude-cohab / slot4-concepts / world-constraint / oracle-eval）重组 knowledge.md 分域索引，并为存量 48 张 Active 卡片补齐 Frontmatter domain 字段（保留原有 date/title/description/tags/正文不变）。
2. 从 #031–#057 实证战报中提炼已实锤的硬性死胡同与反模式，通过 knowledge-manager MCP kb_record(scope='grave') 补齐至 graveyard/。
（注：本轮不改动 gemini 仓库 MCP 代码，不修改或删除历史 Active 战报正文结论；废弃知识管理策略待后续拍板。）

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与功能验证
- **分域重组脚本校验与执行**：`reorg_invoker_kb.py --apply` -> `exit 0`；`Total active cards: 50 | domains: 8`（`architecture-ops: 6`, `substrate-sae-corpus: 10`, `gearbox-alidade: 6`, `slot2-cognition: 8`, `slot3-attitude-cohab: 12`, `slot4-concepts: 3`, `world-constraint: 3`, `oracle-eval: 2`），`Frontmatter plan: {'added': 50, 'updated': 0, 'unchanged': 0, 'no_fm': 0}`，全部 50 张卡片原有 `title`/`description`/`date`/`tags`/正文逐项校验无损且物理路径保持扁平 `kb/*.md`。
- **Graveyard 补录与 MCP 审计回验**：通过 `knowledge-manager` MCP `kb_record(scope='grave')` 串行新建 9 张反模式卡片（公墓总数 3 → 12）；`kb_read` 校验 `knowledge.md`（77 行、8 分域全覆盖）、`graveyard/grave.md`（12 条）与抽样卡 `book_activator_055_final_l1_l2_signoff.md`（含 `domain: slot2-cognition`）均读取正常；构造反向测试提案调用 `kb_audit`，精确命中 `chinese_transparent_nll_blocks_1hop.md`、`gearbox_1p_dialogue_truncates_ab7_stance.md`、`lead_anti_unprojected_margin0_wtm_peak_loop.md` 等新入墓拦截项。

### 2. 跨项目挂单与交付流向
- **`invoker` 元数据目录**：`~/.gemini/Projects/invoker/kb/`（未改动 `/Users/kael/workbench/magician` 源码仓，无 Git 提交）。
- **`gemini` 协同挂单**：已创建 backlog 任务 `knowledge_mcp_domain_pitfalls_audit_upgrade_057`（`session` 留空，未改动 `gemini` 侧代码）。
