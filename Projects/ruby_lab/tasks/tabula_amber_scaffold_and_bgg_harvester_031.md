---
id: tabula_amber_scaffold_and_bgg_harvester_031
title: 搭建 tabula_amber 脚手架与 BGG XML API2 采集器
status: completed
priority: high
tags:
- tabula_amber
- amber
- bgg
- boardgame
session: conversation://d3fda150-e949-408b-82c9-fda29bb7e70a
---

# 搭建 tabula_amber 脚手架与 BGG XML API2 采集器

## 任务目标与背景
为 Tabula 桌游后端引擎在 `/Users/kael/workbench/ruby_lab/tabula_amber` 搭建独立 Ruby 3.3 + Bundler 项目骨架（引用本地 `../amber`、`../ruby_llm`、`../llm_json`），并实现 BGG XML API2 采集器与可扩展资产源抽象：
- `TabulaAmber::Harvester::AssetSource` 统一接口（`fetch_metadata`, `fetch_rulebook`, `fetch_components`），为后续方案 3（浏览器登录态抓取 BGG Files / Player Aid PDF）预留插槽。
- `TabulaAmber::Harvester::BggApiClient` & `BggApiSource`：对接 `https://boardgamegeek.com/xmlapi2/thing?id=<id>&stats=1`（Header `Authorization: Bearer ENV['BGG_API_TOKEN']`，内置礼貌限速与重试），解析名称、人数、描述、机制标签 (`boardgamemechanic`)、分类等并缓存落盘至 `data/games/<bgg_id>/metadata.json`。
- `TabulaAmber::Harvester::LocalFixtureSource`：内置《璀璨宝石 Splendor》(BGG ID `148228`) 完整离线元数据与标准机制夹具，确保无 Token 环境下单测与后续引擎开发 100% 畅通。
- 配套 `bin/harvest` CLI 与全套 Minitest 单元测试（含 WebMock/注入式 HTTP Stub，不依赖外网）。
- 参考知识库：`kb/amber_framework.md`（Ruby 3.3 via `mise`，Amber 1.0）。遵循 `IRON_RULES.md`：严禁在 PVE 端初始化 `.git`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**（复用 PVE 远程 `dev` 代理实测结果）：
  - `cd /root/Projects/ruby_lab/tabula_amber && mise exec -- bundle install && mise exec -- bundle exec ruby test/run_tests.rb` → **15 runs, 85 assertions, 0 failures, 0 errors, 0 skips** (exit code 0)。
  - `bin/harvest --id 148228 --source fixture` 执行成功并输出 Splendor 标准化元数据 JSON。
  - 验证本地 `amber` / `ruby_llm` / `llm_json` 依赖正常加载，且未在 PVE 端创建 `.git`。
- **交付与同步**：Mutagen (`ruby-lab`) 已双向同步全部 18 个新建文件至 Mac 本地 `/Users/kael/workbench/ruby_lab/tabula_amber`。
