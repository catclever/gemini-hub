---
title: Curio 通用多品类淘货标准、二级人工标记与前端视觉注入规范
description: Curio 跨品类自动匹配淘货标准库（搜索优先+可选分组）、底部状态条、独立二级人工标记层（厂标→链接标）、双通道 1688 SKU 采集与
  0 位移染色注入及轻量化 115 同步规范。
date: '2026-12-03'
---

# Curio 通用多品类淘货标准、二级人工标记与前端视觉注入规范

## 1. 核心设计原则（跨品类泛化、零激活负担与零膨胀边界）
- **跨品类自动匹配（零手动切换大类）**：不将数据库或规则写死为精油专用；顶层 `sourcing_domains` 退居为**纯可选的查看分组**（如「精油」「乐高」），浏览任意电商页面时由 `SourcingEvaluator` 在内存跨全库所有分组自动匹配标的、客观标签词与已启用规则（`< 2ms` 纯内存计算，零网络/AI 开销）。每个命中的标的自动继承其所属分组的基准计价单位与偏贵倍率，且跨层店铺约束严格作用于对应分组标的，多标签页逛不同品类互不串扰。
- **客观标签词与主观规则解耦**：「香薰精油」「水溶性」「单方精油」「纯露」「乐高散件」等标签词仅客观表达“页面链接里装的是什么”，匹配时自动过滤中文否定前缀（如「不稀释」「无香精」「非水溶性」）并在悬停时展示精确命中词与来源；是否标警由对应规则决定。
- **排雷标记与买手馆私藏入库严格分离**：买手馆画廊（`items`）与私藏店铺街（`shops`）只承载用户主动收藏的好物与好厂；未入库的厂和网页链接通过独立的二级人工标记层（`shop_marks` → `offer_marks`）打标与排坑，完全不影响入库。
- **SKU 实时计算、绝不落重表与云端**：单品/SKU 级价格折算与规则判定完全在内存实时完成；浏览过的网页扫描快照仅存内存/短期本地 TTL 缓存（7 天自动淘汰，位于 `Caches/`），**绝不上传至 115 网盘**。云端 `CurioVault/` 仅同步极轻纯文本的规则库（`sourcing_rules.json`）与人工标记（`sourcing_marks.json`）。

## 2. SQLite 扩展 Schema（`curio.sqlite`，存于 `Application Support`）
- **规则与标准库（`v2_sourcing_standards_and_marks` + `v3_tighten_diluted_seed_alias`）**：
  - `sourcing_domains`（可选查看分组 + 默认计价单位如 `10ml` + 偏贵倍率 `1.3× / 2.0×`）
  - `sourcing_targets`（单品级标准：名称、别名、通用标签、`min_unit_price` / `max_unit_price`、可选覆写单位、`hit_keywords_json`、`warn_keywords_json`、`exclude_keywords_json`、`note`）
  - `sourcing_tag_words`（客观标签词典：名称、别名、分类、`is_search_keyword`、`exclude_from_pricing`）
  - `sourcing_rules`（自由原子规则：`price_floor` / `price_ceiling` / `tag_constraint` / `tag_word_alert`，支持按需启停；新建分组未配置价格规则时默认启用区间上下限核验）
- **独立二级人工标记层**：
  - 一级 `shop_marks`（`shop_key`、`platform`、`display_name`、`tags_json`、`flag`、`note`），与右侧标签面板厂分组头同构，并由 `SourcingShopKeyMatcher` 桥接 `shopGroupKey` / `canonicalShopID` / 规范店名。
  - 二级 `offer_marks`（`offer_key`、`platform`、`platform_item_id`、`shop_key`、`url`、`raw_title`、`manual_tags_json`、`flag`、`note`），与右侧标签面板网页行同构。

## 3. 实时评估、双通道 1688 SKU 采集与消歧规范
- **零爬虫双通道 SKU 提取**：`BrowserCaptureScript` 从 `window.__INIT_DATA` / `mtop` JSONP 精准摘出未截断的 `__CURIO_SKU_MODEL__`（`EcommerceExtractor` 深度递归查找），并辅以 `collectDOMSKUs()` 兜底提取现代 1688 1D 规格行（如 `10Ml ¥23.9 库存387瓶`）与 2D 按钮。
- **最长词优先 + 否定过滤消歧**：所有单品标的按名称/别名长度降序匹配（如 `红没药`/`甜没药` 自动优先于 `没药`）并尊重 `exclude_keywords`；标签词与警示词匹配自动忽略中文否定前缀与纯油使用说明语境。
- **等价单位换算与 5 档价格分级**：支持 `ml/毫升/g/克/kg/公斤/千克/斤/l/升`（`1g ≈ 1ml`）与件/盒/个等计数单位折算，输出透明算式；5 档配色为 `belowMin`（`#B85C5C`）、`inRange`（`#7E9A8B`）、`overpricedMild`（`#D4A857`）、`overpricedHigh`（`#D97A3E`）、`overpricedExtreme`（`#A84B7A`）。

## 4. 界面与轻量前端注入规范
- **工作台底部状态条**：位于 `BrowserWorkspaceView` 网页底部（`34px` 烟熏雾底，不遮挡页面按钮），无大类切换与规则开关噪音，仅展示当前页实时自动命中结果（厂标/`+ 厂标`、命中标的、客观标签词与溯源提示、命中/警示词、跨层约束与 5 档价格点）以及右侧 `淘货标准` 入口。
- **淘货标准子页面（搜索优先 + 可选分组）**：顶部全局搜索框跨 4 个分区实时检索；默认「全部」不分组平铺展示，提供轻量分组胶囊按需筛选查看。
- **前端默认视觉注入**：详情页采用 0 排版位移左侧彩条 + 细描边 + 淡底色 + 6px 角点 + 单例悬停折算气泡（保留清晰价格可读性，含现代 1688 1D 结构化行发现与 `MutationObserver`）；搜索/店铺列表页采用 `MutationObserver` 贴非破坏性角标并轻微降噪，绝不隐藏商品。
