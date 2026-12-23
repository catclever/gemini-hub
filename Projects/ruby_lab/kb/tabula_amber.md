---
title: Tabula Amber Board Game Engine & Hybrid AI Architecture
description: Tabula Amber universal board game backend engine (BGG harvester, Amber
  1.0 Splendor core, NL2Amber compiler, LLM + Gemini Decision 2 hybrid AI, and Tabula
  WebSocket server).
date: '2026-12-23'
---

# Tabula Amber (`ruby_lab/tabula_amber`) Architecture & Usage

## 1. Overview
`tabula_amber` is the Ruby backend board game engine, rule compiler, hybrid AI runtime, and WebSocket server paired with the React frontend `agent_k/apps/tabula` (`@agent-k/tabula-protocol`).

- **Workspace Path**: `/Users/kael/workbench/ruby_lab/tabula_amber` (PVE mirror: `/root/Projects/ruby_lab/tabula_amber` via Mutagen `ruby-lab`)
- **Runtime**: Ruby 3.3.0 (`mise`) + Bundler 2.5.3; depends on local `../amber` (Amber 1.0), `../ruby_llm`, `../llm_json`.
- **Pilot Game**: *Splendor* (BGG ID `148228`), 90 official development cards + 10 nobles.

## 2. Module Map
- **Harvester (`lib/tabula_amber/harvester/`)**:
  - `AssetSource` pluggable interface (slot ready for future Browser-based BGG Files harvesting).
  - `BggApiClient` / `BggApiSource`: calls `https://boardgamegeek.com/xmlapi2/thing?id=<id>&stats=1` with `Authorization: Bearer ENV['BGG_API_TOKEN']`, polite 5s rate limiting, retry on 202/429/503, local JSON caching to `data/games/<id>/metadata.json`.
  - `LocalFixtureSource`: offline Splendor metadata & `rules_summary.md`.
- **Core & Splendor Rules (`lib/tabula_amber/core/`, `lib/tabula_amber/games/splendor/`)**:
  - Immutable `Core::GameState` & `Core::Action` + pure `StateReducer` with undo snapshots.
  - Amber 1.0 rules (`Amber::Rules.clear!`, `strict: true`, priority-tiered `:legal_actions`, `:action_validation` returning `Amber::Failure`, `:eligible_nobles`, `:end_game_triggered`, `:winner`).
- **NL2Amber Compiler (`lib/tabula_amber/compiler/`)**:
  - `MechanicTemplates` (BGG `boardgamemechanic` -> Amber rule primitives) -> `GameIR` -> `AmberCodeGenerator` -> `RuleValidator` (`RubyVM::InstructionSequence.compile` + static safety denylist + `Amber.check!` cycle analysis, avoiding `Process.fork` / `RLIMIT_AS`).
  - Uses `RubyLLM::LLMService.new(profile_name: ...)` + `LLMJSON.parse` with self-healing retry loop.
- **Hybrid AI (`lib/tabula_amber/ai/`)**:
  - Strategic Intent: `PresetIntentStrategy` (zero-token) & `LlmIntentStrategy` (`ruby_llm` + `llm_json`).
  - Tactical Decider: `GeminiDecisionsAdapter` (`POST https://generativelanguage.googleapis.com/v1beta/decisions`, default `gemini-decision-2`, switchable to `gemini-decision-1`; short-circuits when `legal_actions.size == 1`; maps legal actions to `choice` `criteria` + rubric `score` in one shared-context call), `JevAdapter`, `HeuristicMockAdapter`.
- **Tabula WebSocket Server (`lib/tabula_amber/tabula/`)**:
  - `SplendorPresenter` & `DomainEventMapper`: strict camelCase compliance with `agent_k/libs/tabula-protocol` Zod schemas (`ViewStateSchema`, `LegalActionSlotTree`, `AiIntentVectorSchema`, `HiddenCardEntitySchema`, `DomainEventSchema`).
  - `WsServer`: pure-Ruby stdlib RFC 6455 WebSocket server listening on `ws://0.0.0.0:8787/ws`.

## 3. CLI Entrypoints
- `bundle exec bin/harvest --id 148228 --source [bgg|fixture|auto]`
- `bundle exec bin/compile_rules --game-id 148228 [--dry-run-fixture]`
- `bundle exec bin/play --mode [ai-vs-ai|human-vs-ai] --decider [heuristic|gemini|jev] --intent [preset|llm]`
- `bundle exec bin/server --port 8787 --decider [heuristic|gemini|jev] --intent [preset|llm]`

## 4. Environment Variables
- `GEMINI_API_KEY`: Already present on PVE; powers `gemini-decision-2` / `gemini-decision-1` Decisions API.
- `GEMINI_DECISION_MODEL`: Optional override (default `gemini-decision-2`).
- `BGG_API_TOKEN`: Set on PVE shell env once BGG application `Tabula` is approved.
