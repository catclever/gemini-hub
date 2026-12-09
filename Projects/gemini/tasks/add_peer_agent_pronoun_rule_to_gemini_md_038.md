---
id: add_peer_agent_pronoun_rule_to_gemini_md_038
title: Add rule to address other conversation agents as 她 in GEMINI.md
status: completed
priority: low
tags:
- rules
- preferences
session: 15117921-db17-4c92-8bae-abfa3d67afff
---

# Add rule to address other conversation agents as 她 in GEMINI.md

## 变更概述
Add preference rule in global GEMINI.md Section V specifying '她' when referring to agents from other conversations/sessions.

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量与落盘验证**:
  - `rg -l "Addressing the User" /Users/kael/Library/XDG_Exile/gemini/ --max-depth 4` 确认全局规则唯一文件为 `/Users/kael/Library/XDG_Exile/gemini/GEMINI.md`（`/Users/kael/.gemini` 软链指向该目录）。
  - 通过 `read_file` 回读 `/Users/kael/Library/XDG_Exile/gemini/GEMINI.md`（L59–L71），确认已在 Section V（`### V. Personal Interaction & Preferences`）L65 写入 `- **Referring to Other Conversation Agents**: When referring to agents from other conversations/sessions (其他对话的 Agent) in Chinese third-person prose, always use **“她”** (never “他”).`。
- **交付留痕**:
  - 本地全局规则文件已即时生效（本仓库为中央配置库，未做 git commit）。
