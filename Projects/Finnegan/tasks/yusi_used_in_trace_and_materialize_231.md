---
id: yusi_used_in_trace_and_materialize_231
title: 「语丝」二期：used_in 跨语境流转足迹与「独立成卡」实体化逃生舱
status: backlog
priority: low
tags:
- yusi
- phase2
- weaving
session: null
---

# 「语丝」二期：used_in 跨语境流转足迹与「独立成卡」实体化逃生舱

## 任务目标与背景
「语丝」二期能力（接续一期虚拟语丝投影机制，见 design/2026-12-14_yusi_virtual_line_card_design.md）：
1. 流转足迹（used_in）：在外部编辑器（VS Code / Obsidian / Ulysses 等）写作小说复用该语丝时，支持复制纯句并顺手登记/编辑出处（如 `《某小说》`），无损回写至母卡 frontmatter excerpts[i].used_in（或独立 `.line.md` 卡），并在 420×420 聚焦态优雅展示流转足迹；为后续 `Weaving/` 项目挂载与 `@` 联动预留统一接口。
2. 独立成卡逃生舱（Materialize）：支持一键将虚拟语丝从母卡分蘖落盘为独立物理 `.line.md` 文件（保留 `origin_card` 单向溯源，母卡正文原文纹丝不动），使需要大幅改写人称或扩写人物设定的句子能彻底独立演化。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
