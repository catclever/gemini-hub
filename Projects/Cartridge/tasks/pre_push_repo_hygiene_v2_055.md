---
id: pre_push_repo_hygiene_v2_055
title: 推送前仓库卫生清理与 v2.7 版本文档对齐
status: completed
priority: medium
tags:
- hygiene
- docs
- release
session: conversation://95e82d12-f90e-401f-9ee1-957520932b4e
---

# 推送前仓库卫生清理与 v2.7 版本文档对齐

## 变更概述
清理推送远端前的硬编码本机路径（config.yaml / forge.py / hf_resolver.py / test_forge_v2_3.py）、内部模型名，并补齐 .env.example、pyproject.toml (2.7.0)、FORGING.md 与 Colab Notebook v2.7 说明对齐。\n\n## 验证结论\n- 质量验证: `uv run --no-sync python -m unittest Tests/test_forge_v2_3.py Tests/test_shared_libs_v2_5.py Tests/test_slot1_style_l24_recalibration.py Tests/test_slot1_style_bidirectional_042.py -v` -> 38/38 OK (4.492s)；`git grep` 检查无残留 `/Users/` 或 `magician` 硬编码路径。\n- 交付痕迹: 工作区已修改待与双语 README 一并提交推送。

## 验证结论
- [x] 核心逻辑已实现并通过验证
