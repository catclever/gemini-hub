---
id: sourcing_core_schema_evaluator_sync_009
title: 'Phase 1A: 实现通用淘货标准 SQLite v2、实时 SKU 等价评估引擎与轻量化 115 同步'
status: completed
priority: high
tags:
- sourcing
- core
- sqlite
- phase1
session: conversation://1e05ddcb-a5b8-43c1-9e44-1ade4adb6338
---

# Phase 1A: 实现通用淘货标准 SQLite v2、实时 SKU 等价评估引擎与轻量化 115 同步

## 任务目标与背景
落地 Phase 1 后端与核心引擎（CurioCore）：
1. SQLite v2 迁移（DatabaseManager）与模型（SourcingModels.swift）：新增 sourcing_domains、sourcing_targets（含 min/max_unit_price、10ml 等价基准、tags、hit/warn/exclude_keywords）、sourcing_tag_words、sourcing_rules（自由组合原子规则：price_floor / price_ceiling / tag_constraint / tag_word_alert）、以及独立于私藏入库的二级人工标记层 shop_marks → offer_marks。
2. 1688 全量 SKU 提取扩展（EcommerceExtractor + BrowserCaptureScript）：从 window.__INIT_DATA / mtop JSONP 提取完整 skuProps、skuInfoMap、priceRanges 及属性参数文本，保持零主动爬虫请求。
3. 实时评估引擎（SourcingEvaluator.swift）与短期本地缓存（EphemeralOfferScanCache.swift，7 天 TTL，位于 Caches/，不传云端）：实现等价单位换算（ml/g/kg/斤/L -> 目标基准如 10ml）、5 档价格分级（破下限/合理/略贵/偏贵/离谱）、最长词优先消歧（如甜没药/红没药 vs 没药）、大小写不敏感命中词与警示词扫描（如 Juniperus communis / 香薰精油）、以及跨层标签约束推理。
4. 精油开箱即用种子模板（含姜精油 8~25/10ml、杜松子精油 10~40/10ml + Juniperus communis、没药 vs 甜没药/红没药、薰衣草、常见标签词与原子规则）及 Alist WebDAV 轻量 JSON 同步扩展（sourcing_rules.json + sourcing_marks.json，不传 SKU 快照）。
参考知识库：kb/sourcing_standards_and_injection.md、kb/architecture_and_storage.md、kb/schema_and_browser_protocol.md、kb/playbook.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：`dev` 子代理于本地 SwiftPM 沙盒运行 `DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer" swift test --disable-sandbox ...`，实测 **52 / 52 tests passed**（6 suites，0.197s，0 failures），其中新增 `SourcingCoreTests` **8 / 8 passed**（覆盖 SQLite v2 迁移与隔离、精油种子幂等、1688 1D/2D 全量 SKU 提取、10ml 等价换算与 5 档价格分级、最长词消歧与拉丁名命中/串种警示、精油与乐高跨品类自由规则组合、7 天 TTL 缓存淘汰及 mocked WebDAV 轻量化同步），Swift 6 严格并发零新增警告。
- **交付与环境流向**：变更位于本地 `/Users/kael/Projects/Curio` 工作区（`Sources/CurioCore/`、`Tests/CurioCoreTests/`），待 Phase 1B (`#010`) 与 `.app` 打包联调后统一验收。

- **最终交付提交**：已合入 `main` 分支，Commit SHA `465de06`（`feat(sourcing): implement cross-domain sourcing standards, 1688 SKU DOM injection, and bottom status bar`），用户确认收尾。
