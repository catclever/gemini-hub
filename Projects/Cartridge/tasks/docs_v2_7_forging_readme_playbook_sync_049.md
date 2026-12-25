---
id: docs_v2_7_forging_readme_playbook_sync_049
title: '补齐 Cartridge v2.7 文档（FORGING / README / Playbook）并本地提交 #047'
status: completed
priority: low
tags:
- docs
- v2.7
- playbook
session: conversation://f9b84d0b-707f-4afb-8c8e-c591f0856a77
---

# 补齐 Cartridge v2.7 文档（FORGING / README / Playbook）并本地提交 #047

## 变更概述
同步更新 FORGING.md、README.md 与 kb/playbook.md 至 Cartridge v2.7（覆盖 #037 单 L24 Style、#044 自动寻层与 c2a_tapa_bal、#045 1D 动态正交与 Chat User-Span 锁存、#046/#048 零摘要 BookActivator 与剥离 ISM、#047 hard_gate & strict_no_write），并本地提交 main@e728f24 (#047) 与 main@00b34b8 (v2.7 docs)。

## 验证结论
- **质量核验**：核对 `cartridges/Qwen3-8B_小王子_v2_7_book_act_mode_a/manifest.json`、`pipeline/forge.py`、`pipeline/runtime/` 与 `Tests/`（302 个单元测试基线），确认 `FORGING.md`、`README.md` 与 `kb/playbook.md` 参数、四槽命名与 CLI 命令与当前 `v2.7` 代码完全一致。
- **交付记录**：
  - `main@e728f24`：`feat(slot4): close #041 with hard_gate contract and invoker #054 schema compat (#047)`
  - `main@00b34b8`：`docs(v2.7): update FORGING.md and README.md for BookActivator, single-L24 Style, and #044-#048`
  - `kb/playbook.md` 已通过 `knowledge-manager` 同步至 `v2.7`。
  - 工作区 `git status -sb` 干净（仅本地提交，未执行 `git push`）。

## 验证结论
- [x] 核心逻辑已实现并通过验证
