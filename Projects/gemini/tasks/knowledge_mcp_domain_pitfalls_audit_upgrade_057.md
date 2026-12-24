---
id: knowledge_mcp_domain_pitfalls_audit_upgrade_057
title: 升级 knowledge-manager MCP：支持 domain 分域、pitfalls 自动入墓与检索审计降噪
status: in_review
priority: medium
tags:
- mcp
- knowledge-manager
- dx
session: conversation://13de5ffc-2ac3-409e-9f08-df05b0c4aa39
---

# 升级 knowledge-manager MCP：支持 domain 分域、pitfalls 自动入墓与检索审计降噪

## 任务目标与背景
反向升级 knowledge-manager MCP（config/scripts/knowledge_mcp_server.py 及 extract-knowledge/SKILL.md），降低手动维护负担并修复检索/审计信噪比问题：
1. kb_record 新增可选参数 pitfalls: list[str]，写入主卡片同时原子化同步避坑红线至 graveyard/grave.md（附来源卡片反链），单次调用自动闭环进入 kb_audit 雷达。
2. kb_record / kb_search 新增可选参数 domain: str（写入 Frontmatter 并自动将 knowledge.md 按 `## <domain>` 分章节维护；kb/*.md 物理路径保持扁平以兼容 EnginEdge 与云端）。
3. 修复 kb_search include_indexes=True 导致 knowledge.md 自身霸榜的自污染。
4. 优化 kb_audit：补充中文常见停用词（如“同时/方案/新增/研究/阶段”）、消除同一公墓条目的卡片+索引双重重复告警、对 Active 命中按相关性排序并 Top-K 限流（避免全量贴回 knowledge.md 造成 50KB 输出膨胀）。
（可选后续评估：supersedes 指针自动降权旧战报，暂不纳入本轮必做范围。）

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 变更与验证结论

### 1. 核心变更清单
- [config/scripts/knowledge_mcp_server.py](file:///Users/kael/Library/XDG_Exile/gemini/config/scripts/knowledge_mcp_server.py)：
  1. `kb_record` 新增 `domain: str = ""` 与 `pitfalls: list[str] | None = None`；物理路径保持扁平 `kb/*.md`，原子写入卡片与索引，兼容精确 `## <domain>` 与既有中文注释分域头（如 `## 7. ... (\`world-constraint\`)`），并按来源反链幂等同步 `**[Pitfall]**` 至 `kb/graveyard/grave.md`。
  2. `kb_search` 新增 `domain: str = ""` 过滤，并将关键词搜索改为 `include_indexes=False` 根治 `knowledge.md` 霸榜自污染，同时在 `grave`/`all` 范围下独立检出 `grave.md` 中的 `**[Pitfall]**` / 孤立条目。
  3. `kb_audit` 新增 `top_k: int = 8` 与 `domain: str = ""`，补充 `CJK_STOPWORDS`（含 `同时/方案/新增/研究/阶段` 等）与中文虚词切分，经 `_parse_grave_index` 消除同一公墓卡片+索引双重重复告警，Active 命中按相关性排序并 Top-K 限流，移除 `knowledge.md` 全量贴回并限制 `grave.md` 预览上限至 3500 字符。
- [config/plugins/dev-team/skills/extract-knowledge/SKILL.md](file:///Users/kael/Library/XDG_Exile/gemini/config/plugins/dev-team/skills/extract-knowledge/SKILL.md)：同步更新 `domain` 先查后写规范、`pitfalls` 一键避坑入墓用法及与分支 3 `scope="grave"` 的分工边界。
- [kb/knowledge_mcp_architecture.md](file:///Users/kael/.gemini/Projects/gemini/kb/knowledge_mcp_architecture.md)：同步更新 MCP 架构与工具签名文档。

### 2. 质量与功能验证（复用 `dev` 单次单测实测证据）
- **自测命令**：
  `uv run --offline --with mcp --with pyyaml python -m py_compile .../knowledge_mcp_server_task_057.py && uv run --offline --with mcp --with pyyaml python .../test_knowledge_mcp_server_task_057.py -v`
- **实测结果**：`Ran 14 tests in 0.164s — OK`（14 passed, 0 failed, 0 errors；覆盖 MCP 工具 Schema 注册、`domain` 新建/既有注释头插入/跨域迁移/扁平路径、`pitfalls` 原子入墓与幂等更新、`kb_search` 零自污染与分域过滤、`kb_audit` 中文停用词零误报/公墓零重复告警/Top-K 限流，以及基于真实 `Projects/invoker/kb/` 的只读烟雾验证，审计输出体积 `< 8000` 字符）。

### 3. 交付与环境流向
- 已备份原文件至会话暂存目录并覆盖合入 `/Users/kael/Library/XDG_Exile/gemini/config/scripts/knowledge_mcp_server.py` 与 `config/plugins/dev-team/skills/extract-knowledge/SKILL.md`（尚未 `git commit`/`push`，待验收确认；需在 Antigravity 中重载/重启 `knowledge-manager` MCP 进程使新工具 Schema 在活跃会话生效）。
