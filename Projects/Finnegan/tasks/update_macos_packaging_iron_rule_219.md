---
id: update_macos_packaging_iron_rule_219
title: 更新 Finnegan macOS 打包自签与 /Applications 安装铁律
status: completed
priority: medium
tags:
- rules
- macos
- playbook
session: conversation://ebc42c03-ab02-467f-8b48-2422dc6daca2
---

# 更新 Finnegan macOS 打包自签与 /Applications 安装铁律

## 变更概述
根据用户要求更新 IRON_RULES.md 与 kb/playbook.md：明确后续每次 macOS 打包必须使用 ./scripts/build_finnegan.sh --all --install，一并构建外部插件、使用 Finnegan Self-Signed 自签并自动安装到 /Applications/Finnegan.app。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论

- **质量与功能验证**：
  - 复核 [IRON_RULES.md](file:///Users/kael/.gemini/Projects/Finnegan/IRON_RULES.md) 中 `[Main Agent]` 与 `[Ops Agent]` 章节，确认已明确写入 Mac 打包铁律：`./scripts/build_finnegan.sh --all --install`（构建 `Finnegan.app` + `curio.plugin`/`agora.plugin`、使用 `"Finnegan Self-Signed"` 签名校验并安装至 `/Applications/Finnegan.app`），同时保留 PVE 日常编译/单测规范。
  - 通过 `knowledge-manager` MCP 的 `kb_record` 成功创建 `kb/playbook.md` 并自动同步至 `kb/knowledge.md`。
- **交付与环境流向**：
  - 更新文件：[IRON_RULES.md](file:///Users/kael/.gemini/Projects/Finnegan/IRON_RULES.md)、[playbook.md](file:///Users/kael/.gemini/Projects/Finnegan/kb/playbook.md)、[knowledge.md](file:///Users/kael/.gemini/Projects/Finnegan/kb/knowledge.md)。
