---
id: refine_fantaike_manual_guidance_ratio_012
title: 精简泛钛客 AI 研发指标为人工指路前后比例
status: completed
priority: low
tags:
- content
- master-resume
session: conversation://93801d0e-d23d-488a-9cb5-e48f216c4fff
---

# 精简泛钛客 AI 研发指标为人工指路前后比例

## 变更概述
将泛钛客第一项（ftk_ai_dev_boundary）的实测指标简化聚焦为单一清晰的前后比例对比：移除“人工指路成本降 60%、首次范围命中率 85%+”，统一改为“需研发人工指路的比例由约 75% 降至 20% 以下”（同步覆盖 title、metrics 及详/标/简三版表述），并重编 master/Master_Resume_Viewer.html。

## 验证结论
- 质量验证：`python3 scripts/build_master_viewer.py` 编译通过（零电话泄漏）；`grep` 确认 `master/main_timeline.yaml` 中旧表述（`人工指路成本`、`首次.*命中`、`85%`）已清零，新口径命中 5 处（标题 + metrics + 详/标/简三版）。
- 交付轨迹：已更新 `master/main_timeline.yaml` 与静态视图 `master/Master_Resume_Viewer.html`（Studio 服务实时读取 YAML，刷新即生效）。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 数值校准
- 按公主反馈，将“需人工指路比例由约 75% 降至 20% 以下”收敛校准为更扎实克制的“由约 75% 降至约 30%”（5 处同步更新），并重编 `master/Master_Resume_Viewer.html`。
