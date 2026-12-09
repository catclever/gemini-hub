---
id: asset_soft_disable_toggle_and_hide_legacy_plants_032
title: 植物资产软停用/启用开关支持及屏蔽 11 款早期异构测试植物
status: completed
priority: high
tags:
- studio
- manifest
- asset-toggle
- curation
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 植物资产软停用/启用开关支持及屏蔽 11 款早期异构测试植物

## 任务目标与背景
为植物资产增加软启用/停用开关 (metadata.json enabled: true/false)：generate_plant_manifest.py 自动过滤已停用资产使其不进入花园 manifest.json；Botanist Studio 新增 /api/set_assets_enabled 接口、资产卡片已停用视觉态/筛选及详情弹窗与多选工具栏的一键启用/停用按钮；并将 11 款早期异构资产（6 款初代 Demo + 5 款黑底荧光测试竹）设为 enabled: false，使花园呈现纯正统一的 383 款博物手绘植物。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：执行 `tools/.venv/bin/python -m unittest Tests/test_asset_soft_disable_032.py`（`Ran 3 tests in 0.541s — OK`），验证了 `enabled: false` 资产从 `manifest.json` 自动剔除、Studio `/api/set_assets_enabled` 启停切换及幂等批处理；执行 `tools/set_legacy_plants_disabled.py` 将 11 款早期异构物种（共 16 个变体）标记为 `enabled: false`，`manifest.json` 净化为 **383 种** 统一博物手绘真彩植物。
2. **交付与环境流向**：PVE 分支 `ai-botanist-integration` 提交 `8a1cbd6`。
