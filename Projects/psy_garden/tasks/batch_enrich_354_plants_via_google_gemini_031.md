---
id: batch_enrich_354_plants_via_google_gemini_031
title: 基于 Google Gemini 原生接口批量补全 354 种植物生态株高与分类数据
status: completed
priority: high
tags:
- gemini
- ai-enrichment
- manifest
- security
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 基于 Google Gemini 原生接口批量补全 354 种植物生态株高与分类数据

## 任务目标与背景
适配 tools/ai_config.json 中 api_key/default_model 字段别名并将真实密钥文件加入 .gitignore 防泄漏，使用 Google Gemini 原生接口对新入库的 354 种植物全量生成生态株高区间、2.5D 像素高度映射、分类、拉丁学名与形态简介，并刷新 manifest.json。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：执行 `python3 tools/test_ai_botanist.py`（5/5 通过）及 `python3 tools/batch_generate_footprint_and_ai.py --batch-size 24 --workers 3`（加 1 次超时补漏），全量 **394/394 种植物（400 个变体）** 100% 达成 `ai_analysis.status == "success"`（分布：🌸花卉 146、🌿灌木 117、🌱地被 68、🌳乔木 63，高度跨度 `35px ~ 220px`）；实测 `curl http://127.0.0.1:18088/assets/plants/manifest.json` 校验 394 条 `status: success` 全部就绪。
2. **交付与环境流向**：已将含真实密钥的 `tools/ai_config.json` 移出 Git 追踪（`git rm --cached` + `.gitignore`）并保留双端磁盘文件，补充脱敏模板 `tools/ai_config.example.json`；PVE 分支 `ai-botanist-integration` 提交 `9806df0`，完成 Mutagen 双向同步与服务热重载。
