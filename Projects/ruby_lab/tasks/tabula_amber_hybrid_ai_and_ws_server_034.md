---
id: tabula_amber_hybrid_ai_and_ws_server_034
title: 实现混合 AI 决策层 (LLM+Gemini Decision 2) 与 Tabula WS 服务端
status: completed
priority: high
tags:
- tabula_amber
- gemini-decision
- tabula
- websocket
- ai
session: conversation://d3fda150-e949-408b-82c9-fda29bb7e70a
---

# 实现混合 AI 决策层 (LLM+Gemini Decision 2) 与 Tabula WS 服务端

## 任务目标与背景
在 `ruby_lab/tabula_amber` 中构建混合 AI 决策层（LLM 战略意图 + `gemini-decision-2` / `Jev` 可插拔战术层）、`Tabula` WebSocket 协议服务端与 CLI 对战台：
- 战术决策层：`DecisionClient` 统一接口，实现 `GeminiDecisionsAdapter`（直连 `POST https://generativelanguage.googleapis.com/v1beta/decisions`，默认 `gemini-decision-2`，支持切 `gemini-decision-1`；将 Amber `:legal_actions` 映射为 `choice` 题型 `criteria`，同次共享上下文请求附带 `score` 胜率评估），以及 `JevAdapter` 预留与 `HeuristicMockAdapter` 离线测试适配器。
- 战略意图层：支持 `LlmIntentStrategy`（基于 `RubyLLM::LLMService` + `LLMJSON.parse`，按回合低频生成结构化意图权重）与 `PresetAmberIntentStrategy`（零 Token 预设规则意图），利用 Amber 1.0 优先级分层短路避免冗余调用。
- `Tabula` 前端协议直连 (`TabulaWsServer`)：监听 `ws://0.0.0.0:8787/ws`，严格遵循 `agent_k/libs/tabula-protocol`（`ViewStateSchema`, `LegalActionSlotTree`, `AiIntentVectorSchema`, `DomainEvent`, `state_sync` / `event_batch` / `action_rejected` / `pong` 与 `submit_action` / `request_sync` / `ping`），将 Splendor 盘面、合法动作槽位树、Amber 拒绝原因与 AI 意图/概率排行实时推送至 `apps/tabula`。
- 交互式 `bin/play` CLI 与 `bin/server` WS 服务端启动入口 + 完整单测与真实 `GEMINI_API_KEY` 端到端冒烟验证。
- 依赖前置任务：`tabula_amber_splendor_rules_core`。参考知识库：`kb/amber_framework.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**（复用 PVE 远程 `dev` 代理实测结果）：
  - **全量 Minitest 套件**：`cd /root/Projects/ruby_lab/tabula_amber && mise exec -- bundle exec ruby test/run_tests.rb` → **54 runs, 189,406 assertions, 0 failures, 0 errors, 0 skips** (exit code 0)，覆盖 Harvester、NL2Amber 编译器、Splendor Amber 规则核、50 局仿真、混合 AI 及真实 TCP RFC 6455 WebSocket 服务端联调。
  - **Tabula Zod 协议校验**：`SplendorPresenter` 产出的 `ViewState` / `DomainEvent` / `AiIntentVector` 通过 `@agent-k/tabula-protocol` Zod Schema 校验。
  - **CLI 冒烟**：`mise exec -- bundle exec bin/play --mode ai-vs-ai --decider heuristic --intent preset --seed 42 --max-turns 10` 及 `bin/server --help` 均 exit 0。
  - **真实 Gemini Decisions API 1 回合实测**（使用 PVE 现有 `ENV['GEMINI_API_KEY']`）：
    - `gemini-decision-2`：HTTP 200 OK，`chosen=take_3:black_blue_green`（Top-3: `take_3:black_blue_green=0.152`, `take_3:blue_green_white=0.120`, `take_3:black_blue_white=0.104`），`outlook=0.5355`，`latency_ms=647.6ms`，`total_tokens=1628`（0 output tokens）。
    - `gemini-decision-1`：HTTP 200 OK，`chosen=reserve_board:l1_17`，`outlook=0.5040`，`latency_ms=724.7ms`，`total_tokens=1594`。
- **交付与同步**：Mutagen (`ruby-lab`) 已双向同步全部代码与 CLI 至 Mac 本地 `/Users/kael/workbench/ruby_lab/tabula_amber`；PVE 端无 `.git` 目录，完全遵守多仓库 Git 拓扑规范。
