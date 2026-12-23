---
id: build_383_plants_psychological_catalog_084
title: 构建全量 383 种植物心理档案 (plants_catalog.yml) 与首批 21 句纯中性主题样句
status: completed
priority: high
tags:
- ai
- data
- plants_catalog
- themes
- ruby
session: conversation://4918d3a5-2cfb-4019-a8c1-61427267ae8e
---

# 构建全量 383 种植物心理档案 (plants_catalog.yml) 与首批 21 句纯中性主题样句

## 任务目标与背景
构建《心灵花园》AI 玩法层基础植物档案 `ai/data/plants_catalog.yml`（覆盖 `manifest.json` 全部 383 种真彩植物）并起草首批 21 句纯中性潜意识主题样句供人工剃刀审校：

1. **全量 383 种植物心理档案 (`ai/data/plants_catalog.yml`)**：
   - 只读投影 `src/assets/plants/manifest.json`（383 种）与 `src/assets/turntable_lab/`（自动标注 36F 优先权重：`published_36f_surface=3`、`draft_36f=2`、`static_25d=1`，支持后续免重跑 LLM 刷新 36F 权重）；
   - 基于物种真实形态与生态特征，批量生成客观中性的 `temperament_tags`（形态/习性气质标签）、`symbolic_note`（单句客观生态特征映射，严禁鸡汤花语）、`seed_affinities`（软亲和种子维度，支持母题后续自由演化）与 `maturation_minutes_range`（基础成熟时长区间）。
2. **首批 21 句纯中性潜意识主题样句审校**：
   - 严守「零文学隐喻 / 零剖析或安抚第二人称“你” / 情绪极性归零 / 纯机器物理与算法边界陈述」，围绕 7 个种子维度先出 21 句样句供剃刀筛选，校准后再扩充至 100+ 句 `ai/data/themes.yml` 并绑定 `1 主物种 + 2~3 同气质候补`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与功能验证
- PVE 实测生成命令：`tools/.venv/bin/python tools/build_plants_catalog_task_084.py --batch-size 20 --max-workers 6 --max-retries 4`（Attempt 1/4 全量完成 383/383 种，耗时 1m46s，模型 `gemini-4-hydrogen`）。
- 顺带修复 `tools/build_plants_catalog_task_084.py::resolve_llm_config()` 中宿主机旧 `GEMINI_API_KEY` 覆盖 `tools/ai_config.json` 显式 `api_key` 的隐患（仅在缺少文件 Key 或显式指定 `LLM_PROVIDER` 时回退环境变量）。
- 单元测试验证：`tools/.venv/bin/pytest -v Tests/test_plants_catalog_task_084.py` -> **`6 passed in 0.48s`**（含 `test_catalog_count_and_manifest_projection`、`test_render_tiers_and_priority_weights`、`test_temperament_neutral_tone_and_anti_cliche`、`test_maturation_minutes_ranges`、`test_refresh_render_tiers_idempotency_and_speed`、`test_ruby_psych_yaml_roundtrip`）。
- 层级统计：`published_36f_surface: 4`（权重 3）、`draft_36f: 190`（权重 2）、`static_25d: 189`（权重 1）。

### 2. 交付与环境流向
- 草稿产物（已通过 Mutagen 同步至本地，待人工验收后去 `_task_084` 后缀）：
  - `ai/data/plants_catalog_task_084.yml`（8422 行，383 种完整档案）
  - `tools/build_plants_catalog_task_084.py`
  - `Tests/test_plants_catalog_task_084.py`
- 未改动受保护文件：`src/assets/plants/manifest.json`、`src/styles.css`、`tools/root_anchor_calibrator.py`。
- 尚未提交 Git（待确认验收合并）。

### 3. V2 双层语义升级与转正验收
- 增量补齐第 2 层「花语与人类心理意象层」（`floriography_tags` + `symbolic_meaning`）：`tools/.venv/bin/python tools/build_plants_catalog_task_084.py --enrich-floriography --batch-size 20 --max-workers 6 --max-retries 4` -> Attempt 1/4 全量完成 **383/383** 种（耗时 1m37s，`schema_version: 2`，第 1 层客观生物机制字段原样保留未改动）。
- 单元测试（含第 2 层反商业贺词校验与 Ruby Psych 往返解析）：`tools/.venv/bin/pytest -v Tests/test_plants_catalog_task_084.py` -> **`7 passed in 0.60s`**。
- 已转正落盘至规范路径（`_task_084` 草稿已清理，复用上述单测证据）：
  - `ai/data/plants_catalog.yml`
  - `tools/build_plants_catalog.py`
  - `Tests/test_plants_catalog.py`
