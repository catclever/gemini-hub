---
id: ruby_amber_experiment_cabin_086
title: 搭建 Ruby + Amber 心灵花园独立实验舱（状态机 / 规则与并发结算大脑 / 单轮发声体 / 剧本回放）
status: completed
priority: high
tags:
- ai
- ruby
- amber
- mechanics
- experiment_cabin
session: conversation://4918d3a5-2cfb-4019-a8c1-61427267ae8e
---

# 搭建 Ruby + Amber 心灵花园独立实验舱（状态机 / 规则与并发结算大脑 / 单轮发声体 / 剧本回放）

## 任务目标与背景
在 `ai/` 目录下搭建《心灵花园 (Psy Garden)》Ruby 独立实验舱骨架（方案 A：外层纯 Ruby 轻状态机 + 内层 `ruby_lab/amber` 规则与并发结算大脑），先在独立实验舱内打磨 AI 潜意识机制、手感与结算契约，与 Python `tools/` 零耦合：

### 核心交付
1. **可调参数表 (`ai/config/mechanics.yml`)**：5 句潜意识抽样、连续 3 次拒答放下执念重抽、回复/拒答差异化静默时长、燃香能量衰减与过载加速 (`shake_level`)、同主题 3 连击心流态减速、Idle 超时与冷却、羁绊积分权重（含拒答后坚持命中的韧性加分）与流局阈值。
2. **外层极简纯 Ruby 状态机 (`SessionState` + `ThemeManager`)**：
   - 注入可控 `Clock` 根治原 `ai_session.rb:40-44` 的 `@is_silent` 死锁 Bug（按 `silent_until` 自动解封，静默期内直接拦截并返回 `ignored_during_silence`，零 LLM 误触）；
   - `ThemeManager` 向下兼容现有 10 句纯字符串 `ai/data/themes.yml` 及未来 100+ 句结构化主题库（含 `primary_plant_id` / `fallback_plant_ids`）。
3. **内层 `ruby_lab/amber` 规则与并发结算大脑 (`ai/lib/soul_garden/rules/garden_rules.rb` + `Settler`)**：
   - 接入本地 `amber` gem（`Gemfile` 兼容 PVE `/root/Projects/ruby_lab/amber` 与 Mac `~/workbench/ruby_lab/amber`），使用 `Amber.check!` 自检并支持导出 `Amber.graph` DOT 脑图；
   - 规避 Amber 1.0 预触发陷阱：流局(`void`) vs 结种(`plant`) 先由纯数学/状态规则裁决，达标后由 Amber `Concurrent::Promise` 并发执行 `:selected_plant`（结合 `ai/data/plants_catalog.yml` 双层语义：客观生物机制 + 花语心理意象 + 36F `priority_weight`）与 `:golden_sentence`（用户原话金句提炼），输出对齐 `window.PsyGardenBridge.spawnPlant` 契约的 JSON（预留 `emotion_palette: null` 给 `#082`）。
4. **严格单轮 AI 职责拆分 (`Judge` + 可插拔 `Voice` + `LLMClient`)**：
   - `Judge` 仅输出严格 JSON 判定 `reply`/`silence` 与命中主题；
   - `Voice` 严格 Single-Shot（绝不喂入多轮聊天历史）：默认 `LLMNeutralVoice` + 预留 `InvokerHttpVoice` 适配器（对齐 `invoker #051` 契约）；
   - `LLMClient` 复用 `ruby_llm`，当 `ai/.env` 为占位符时自动回退读取 `../tools/ai_config.json` 已充值的 Gemini Key，并内置 `MockLLM`。
5. **双模式实验台与验证**：
   - 交互式 CLI (`ai/dev/lab_cli.rb`) + 3 套标准剧本回放器 (`ai/dev/replay.rb` + `ai/dev/scenarios/*.yml`) + 完整 Minitest 单元测试 + 1 轮 `--live` 真 LLM 冒烟测试。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与功能验证（复用 PVE dev 单次实测证据）
- **Amber 1.0 依赖图自检**：`SoulGarden::GardenRules.check! => true`（0 环路），`nodes: 10, edges: 31, dot_bytes: 8589`。
- **离线 Minitest 单元测试**：
  - 命令：`PATH="/root/.local/share/mise/installs/ruby/3.3.0/bin:$PATH" BUNDLE_GEMFILE=/root/Projects/psy_garden/ai/Gemfile_task_086 bundle exec ruby /root/Projects/psy_garden/ai/test/test_experiment_cabin_task_086.rb`
  - 实测结果：**`11 runs, 125 assertions, 0 failures, 0 errors, 0 skips`**（`0.74s`），覆盖 `Amber.check!` / DOT 导出、静默自动解封与零 LLM 误触守卫、3 次拒答执念重置、燃香过载晃动/心流减速/Idle 关停与冷却、韧性羁绊加分、流局 vs 并发结种、`Catalog` 加载 383 种双层档案、`InvokerHttpVoice` 契约及 3 套剧本回放。
- **真实 Gemini (`gemini-4-hydrogen`) 端到端 `--live` 冒烟测试**：
  - 命令：`BUNDLE_GEMFILE=/root/Projects/psy_garden/ai/Gemfile_task_086 bundle exec ruby /root/Projects/psy_garden/ai/dev/replay_task_086.rb /root/Projects/psy_garden/ai/dev/scenarios/resonance_flow_task_086.yml --live`
  - 实测结果：退出码 `0`（56s），3 轮单次共鸣成功触发心流 (`flow_achieved: true`, `bonding_score: 85`)，Amber 并发结算命中 `plant_0108`（彩虹菊，`draft_36f`，`maturation_minutes: 23`）并提炼 `golden_sentence`，输出完全对齐 `PsyGardenBridge.spawnPlant` 契约（`tint_hex / slot_palette / emotion_palette` 预留 `null`）。

### 2. 交付与环境流向
- 全部 17 个 `_task_086` 草稿文件位于 `ai/` 目录，已通过 Mutagen 同步至本地，待人工验收后转正合并（`src/assets/plants/manifest.json`、`src/styles.css`、`tools/root_anchor_calibrator.py` 均零改动）。

### 3. 静默期参数调优（按需求对调）
- 已将静默期调整为 `silence_after_reply_sec: 24`、`silence_after_reject_sec: 8`（同步更新 `mechanics_task_086.yml`、`session_state_task_086.rb` 默认值、回放剧本与单测），PVE Minitest 验证通过。

### 4. 无发送按钮连续书写适配、`design.md` 同步与转正验收
- **规则落地**：
  1. `Judge` 与 `Voice` 均改为评估屏幕上未被风吹散的整段累积独白（`monologue_buffer`）；
  2. 新增无新字守卫（`:no_new_input`）：静默期结束后若无新增字符则不触发 LLM、不消耗执念拒答次数；
  3. 单次拒答保留 `flow_streak` 与 `flow_state`，仅在连续 3 次拒答放下执念换主题或切换主题时重置连击。
- **设计文档同步**：同步更新根文档 `design.md`（无发送按钮输入流、`24s/8s` 差异静默、单次拒答保连击、严格单轮发声体、双层植物档案、Godot 4.3 `PsyGardenBridge` / Oklab Surface Map 及 Ruby + Amber 1.0 混合架构）。
- **规范转正与最终单测**：已将全部 18 个 `_task_086` 草稿转正至 `ai/` 规范路径并清理所有 `_task_086` 残留，Mutagen 同步至 PVE 后执行规范套件：
  - `cd /root/Projects/psy_garden/ai && bundle exec ruby test/test_experiment_cabin.rb` → **`12 runs, 141 assertions, 0 failures, 0 errors, 0 skips` (0.77s)**。
- **受保护文件核验**：`git status --short src/assets/plants/manifest.json src/styles.css tools/root_anchor_calibrator.py` 输出为空（零改动）。
