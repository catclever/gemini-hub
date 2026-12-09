---
id: archive_v2_design_docs_007
title: 归档 Alchemy v2 蓝图与 Cartridge v2 规范至项目 docs/ 并挂链任务卡
status: completed
priority: medium
tags:
- docs
- housekeeping
session: f0cb5440-c89b-443e-a922-480d7509bf7f
---

# 归档 Alchemy v2 蓝图与 Cartridge v2 规范至项目 docs/ 并挂链任务卡

## 变更概述
将散落在旧会话 brain (d99b2b3e) 的 alchemy_meta_furnace_blueprint.md 与 cartridge_v2_optimization_spec.md 归档到 ~/.gemini/Projects/invoker/docs/（前者重命名为 alchemy_v2_blueprint.md），并在 Task 003/004/005 追加「设计文档」引用段。

## 验证结论
- 质量验证：`ls -la ~/.gemini/Projects/invoker/docs` 显示 alchemy_v2_blueprint.md (9688 B) 与 cartridge_v2_optimization_spec.md (15984 B)，字节数与源文件一致；update_task_content 对 003/004/005 均返回成功。
- 交付追踪：仅元数据目录变更，不涉及 magician 源码仓库提交。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 追加：设计评审文档
- 新增 `docs/alchemy_v2_design_review.md`：P0（Soft Clamp 全局常数化缺陷 / rel_jepa 循环裁判与关键路径风险 / Step 1 缺量化协议 / 主力基座口径冲突）+ P1/P2 建议 + 修订路线图。kb_audit 无冲突。待公主拍板后落实到 003/004/005。

## 追加：2026-11-21 修订
- 公主确认「已拍板 Qwen3.5-9B」为历史遗留：已修订 `docs/cartridge_v2_optimization_spec.md` §1.1 为「主力底座由 Step 1 三基座平等对比决定，以下 Qwen3.5-9B 仅为示例」；评审文档 P0-4 标记已处理。
- 多译本语料调研已派发 research 子代理（1b9fd6d2）。

- 多译本语料调研完成：归档为 `docs/multi_translation_corpus_survey.md`（PKU Paraphrase Bank / 圣经多译本 / NIST08+WMT21 / 公版文学多译本书目 / 对齐工具 / 按 B_content vs B_delta 的用途批注）。未下载任何数据。
