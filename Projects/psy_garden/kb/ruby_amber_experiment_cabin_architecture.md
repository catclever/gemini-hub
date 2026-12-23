---
title: Ruby + Amber 心灵花园独立实验舱与双层植物档案架构规范
description: 记录《心灵花园》双层 383 种植物档案、Ruby 轻状态机 + Amber 1.0 并发结算混合架构、无发送按钮连续书写规则（24s/8s
  静默与单次拒答保连击）及 InvokerHttpVoice / PsyGardenBridge 契约。
date: '2026-12-23'
---

# Ruby + Amber 心灵花园独立实验舱与双层植物档案架构规范

- **生效日期**: 2026-12-23
- **适用范围**: `ai/`, `tools/build_plants_catalog.py`, `design.md`

## 1. 双层 383 种植物档案 (`ai/data/plants_catalog.yml`, `schema_version: 2`)
- 只读投影自 `src/assets/plants/manifest.json`（严禁反写受保护文件）并自动同步 `src/assets/turntable_lab/` 36F 层级与优先权重（`published_36f_surface=3`、`draft_36f=2`、`static_25d=1`）。
- 刷新工具：`tools/build_plants_catalog.py` 支持 `--refresh-render-tiers`（<60ms 免 LLM 刷新 36F 权重）与 `--enrich-floriography`（增量补齐第 2 层不触碰第 1 层）。
- **双通道语义字段（互不污染）**：
  1. **客观生物机制层**：`temperament_tags` + `structural_trait`（纯客观形态/生态/生理机制陈述，零鸡汤）。
  2. **花语与人类心理意象层**：`floriography_tags` + `symbolic_meaning`（传统花语与人类常见心理处境映射，屏蔽廉价商业贺词）。
  3. 附加字段：`seed_affinities`（软关联种子维度，不锁死母题演化）、`maturation_minutes`（按株型与株高计算的成熟分钟区间）。

## 2. Ruby + Amber 1.0 混合架构 (`ai/`)
- **外层纯 Ruby 轻状态机 (`ai/lib/soul_garden/session_state.rb` + `theme_manager.rb`)**：
  - 持有可注入时钟 `Clock`、燃香能量、静默时间戳 `silent_until`（回复后 `24s`、拒答后 `8s`，静默期零 LLM 误触）、无新字守卫（`:no_new_input` 不调 LLM 不扣拒答次数）、连续 3 次拒答执念重置（`obsession_fail_limit: 3`）。
  - **无发送按钮连续书写适配**：`Judge` 与 `Voice` 始终评估屏幕上未被风吹散的整段累积独白 `monologue_buffer`；单次拒答**不清零** `flow_streak` / `flow_state`，仅在连续 3 次拒答放下执念换主题或主动切换主题时重置。
  - 可调参数集中于 `ai/config/mechanics.yml`。
- **内层 `ruby_lab/amber` 1.0 规则与并发结算大脑 (`ai/lib/soul_garden/garden_rules.rb` + `settler.rb`)**：
  - **严格规避 Amber 1.0 预触发陷阱**（跨项目已提卡 `ruby_lab #030`）：纯确定性规则图（过载晃动、心流、燃香耗速、流局/结种策略赛马 `:growth_decision`）与昂贵 LLM 并发结算图（`:settlement_payload` -> `Concurrent::Promise` 并发执行 `:selected_plant` + `:golden_sentence` + `:emotion_palette`）拆成两次独立求值，流局时零 LLM 调用。
  - 结算输出直接对齐 `window.PsyGardenBridge.spawnPlant` JSON 契约（`tint_hex / slot_palette / emotion_palette` 预留 `nil` 待 `#082` 接入）。
- **严格单轮 AI 角色解耦 (`judge.rb` + `voice.rb` + `llm_client.rb`)**：
  - `Judge` 仅输出 JSON 判定 `reply`/`silence`；
  - `Voice` 严格 Single-Shot（绝不传入多轮聊天历史）：默认 `LLMNeutralVoice`，并预留 `InvokerHttpVoice` 适配器对接跨项目 `invoker #051` 契约 (`POST { matched_theme, user_monologue } -> { reply }`)；
  - `LLMClient` 优先读取 `SOUL_GARDEN_API_KEY` / 有效 `ai/.env`，自动忽略占位符并回退读取 `../tools/ai_config.json`。

## 3. 实验台与验证命令（PVE `mise` Ruby 3.3.0）
- 单元测试：`cd /root/Projects/psy_garden/ai && bundle exec ruby test/test_experiment_cabin.rb`
- 交互实验舱：`cd /root/Projects/psy_garden/ai && bundle exec ruby dev/lab_cli.rb --live`（或 `--mock`）
- 剧本回放：`cd /root/Projects/psy_garden/ai && bundle exec ruby dev/replay.rb dev/scenarios/resonance_flow.yml --mock`（或 `--live`）
