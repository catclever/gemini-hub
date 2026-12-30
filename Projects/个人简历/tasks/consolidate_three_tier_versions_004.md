---
id: consolidate_three_tier_versions_004
title: 收敛主线每项目为「详/标/简」标准三版本
status: completed
priority: high
tags:
- content-curation
- three-tier-versions
- main-timeline
session: conversation://93801d0e-d23d-488a-9cb5-e48f216c4fff
---

# 收敛主线每项目为「详/标/简」标准三版本

## 任务目标与背景
按用户要求精简并规范主事件线每个项目的版本模型：保留高信息密度项目标题（title），移除 88 条碎片化 extra_versions，将所有历史版本独有要点按逻辑（背景/动作机制/量化结果）无损融合进 full_narrative（详细版），并提炼与之严格对齐的 standard_bullet（标准版）和 compact_bullet（简版），每条项目严格保留 3 个版本（泛钛客保持原样不动），重新编译 Master_Resume_Viewer.html 并重启 studio 服务。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - `python3 scripts/build_master_viewer.py` 编译通过（`exit code 0`, `phone_leaks=0`, 输出 `238.4 KB`）。
  - Ruby Psych 全量结构断言：`total_projects=47, missing_tier=0, extra_versions=0`（7 家主线公司全部 47 个项目均严格具备 `title` + `full_narrative` 详版 + `standard_bullet` 标准版 + `compact_bullet` 简版三档，88 条碎片 `extra_versions` 已按逻辑全部无损消化进详版，`exp_fantaike` 5 条保持原样未动）。
- **交付与环境流向**：
  - 已更新 `master/main_timeline.yaml`（+84/-301 行），重建 `master/Master_Resume_Viewer.html` 并重启本地服务 `studio`（`http://127.0.0.1:8765/`）生效。
