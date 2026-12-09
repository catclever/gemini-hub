---
id: disable_and_regenerate_66_grounded_plants_035
title: 批量停用 66 株折枝标本并基于 V3 白底整株规范重生成切片入库
status: completed
priority: high
tags:
- botanist
- image-generation
- asset-pipeline
- manifest
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 批量停用 66 株折枝标本并基于 V3 白底整株规范重生成切片入库

## 任务目标与背景
沉淀 V3 纯白底落地整株植物生图规范至 kb/ 并更新 botanist 技能；将全库审计检出的 66 株 A 类折枝标本旧变体设为 enabled: false，通过 image-generator 分波次重生成落地整株原图，自动切片入库为新变体（02/03）继承 AI 生态数据并更新 manifest.json 与 Godot Web 资源包。参考规范: kb/v3_grounded_plant_asset_generation_spec.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量验收 (Quality Gate)**:
  - 规范与技能同步: 通过 `knowledge-manager` 写入 `kb/v3_grounded_plant_asset_generation_spec.md`，并同步更新 `.agents/skills/botanist/SKILL.md` 为 V3 纯白底接地全株绘图规范。
  - A 类全数重绘与入库: 基于 `tools/category_a_66_species.json` 使用内建 `image-generator` 串行重绘全部 **66** 种 A 类（34 严重 + 32 中度）为 `1024x1024` 纯白 `#FFFFFF` 接地全株原图（全数通过 Swift 角落白底质量门禁），并通过 `tools/recalibrate_and_ingest_grounded.py --ingest-regen-dir` 在 PVE 执行切片入库：`ingested: 66`, `failed: 0`, `variants_disabled: 67`（含 `plant_0071` 同时停用 `01`/`02` 并新建 `03` 变体，其余 65 株新建 `02` 变体），完整继承 `display_name` 与 `ai_analysis`，并将 66 份原图归档至 `tools/candidates/processed/*_grounded.jpg`。
  - 二次视觉微调与复检: 全检图页 (`post_fix_a_01..03.png`) 复核中发现 `plant_0145`（下部花冠触发木质判定）与 `plant_0176`（右侧枯叶尖端低垂）2 株可继续优化后，串行重绘并更新 `02` 变体（`plant_0145` `[0.47, 0.992] rw=104`，`plant_0176` `[0.4923, 0.996] rw=186`），重生成 `manifest.json` (`total_species: 383`) 与 `src/godot_web/index.pck`，再染复检确认 66/66 全数精准接地。
  - 联调验证: PVE 合并后 5 套测试 **27/27 passed**，Godot 打包与 PVE `18087`/`18088` 五个核心端点全数 HTTP `200`。
- **交付轨迹 (Delivery Trace)**:
  - PVE 引擎 (`/root/Projects/psy_garden`) 分支 `ai-botanist-integration` 提交 SHA: `8a30292`（尚未推远端 `origin`）；Mutagen 同步完成。
