---
id: prune_projects_and_fix_taxonomy_008
title: 移除 3 项旧个人项目并重构正交双维度项目标签
status: completed
priority: medium
tags:
- side-tracks
- taxonomy
- html-viewer
session: conversation://93801d0e-d23d-488a-9cb5-e48f216c4fff
---

# 移除 3 项旧个人项目并重构正交双维度项目标签

## 变更概述
移除个人项目中的 3 项过时笼统条目（AI 剧本与网文创作框架、个人 Prompt 工程与 AI Demo 工具包、前沿大模型机制与可控生成自研探索），并将个人项目的标签模型从混杂枚举拆分为正交双维度：category 赛道分类（Agent 与工程系统 / 模型与推理研究 / 垂直领域应用 / 原生与效率工具 / 独立远程项目）+ type 公开落地形态（GitHub 开源 / 已商业授权 / 在线 Demo / 独立远程），同步更新 side_tracks.yaml 与 build_master_viewer.py 渲染与编辑表单。

## 验证结论
- 质量与功能验证：`python3 scripts/build_master_viewer.py` 编译通过（exit code 0, phone_leaks=0）；`node --check` 内联 JS 语法校验通过；Ruby Psych 验证 `COUNT=22, REMOVED_STILL_PRESENT=[]`，22 项全部具备正交 `category` 与 `type`。
- 交付与环境流向：更新 `master/side_tracks.yaml`、`scripts/build_master_viewer.py`，重建 `master/Master_Resume_Viewer.html` 并重启本地服务 `studio`（`http://127.0.0.1:8765/`）。

## 验证结论
- [x] 核心逻辑已实现并通过验证
