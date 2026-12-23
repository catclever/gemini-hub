---
title: Amber Framework & Environment
description: Amber 1.0 rule engine architecture (guarded lazy deps, priority-tiered
  short-circuiting, error audit/strict mode), PVE Ruby 3.3 runtime, and Mac single-source
  Git topology.
date: '2026-12-23'
---

## 1. Overview
Amber is a concurrent backward-chaining rule engine based on static graph analysis, located at `/Users/kael/workbench/ruby_lab/amber`.
It allows defining business rules with implicit dependencies and resolves them concurrently using backward-chaining, guarded lazy dependencies, priority-tiered short-circuiting, and strategy error auditing.

> [!NOTE]
> The experimental "Amber 2.0 (Reactive State Machine)" draft previously stored in PVE's `archive/amber-2.0-draft` branch was discarded on 2026-12-23 together with PVE's redundant `/root/Projects/ruby_lab/amber/.git`. Mac is now the single authoritative Git source (`origin` → `https://github.com/catclever/amber.git`, branch `main`).

## 2. Environment Specifications
- **Ruby Runtime**: Ruby 3.3.0 managed via `mise` on PVE (`/root/Projects/ruby_lab/amber`).
- **Dependencies**: `concurrent-ruby` (`~> 1.2`, locked at `1.3.6`); zero-dependency pure-Ruby test runner at `test/run_tests.rb` (`bundle exec ruby test/run_tests.rb`).
- **Isolation & Git Topology**: Independent git repository on Mac (`main`), synced to PVE via Mutagen (`Ignore VCS mode: Ignore`). Do not initialize `.git` on PVE for `amber`.

## 3. Core Architecture Map (Amber 1.0)
- `Amber` (`lib/amber.rb`):
  - Error hierarchy: `Amber::Error`, `Amber::MissingDataError`, `Amber::AmbiguityError`, `Amber::CycleError`.
  - Global configuration: `Amber::Configuration`, `Amber.config`, `Amber.configure`, `Amber.reset_config!` (`strict`, `debug`, `logger`).
- `Amber::Rules` (`lib/amber/rules.rb`):
  - Stores rule strategies with `{ deps, guard_deps, eager_deps, lazy_deps, priority, declared_priority, guard, block }`.
  - `register(name, priority: nil, guard: nil, lazy_deps: [], &block)` preserves backwards compatibility with `register(name, &block)`.
  - `Amber::DependencySpy` separates `eager_deps` (outer/condition check) from `lazy_deps` (inside `condition` block) and captures static `emit` priorities (only inferred as static when dry-run succeeds, priority is numeric, and AST has no branching around `emit`).
  - `Amber::Rules.clear!` resets registered definitions (for tests).
  - `Amber::DependencyAnalysis` retains full visibility of eager, guard, and lazy dependencies in `check_cycles!`, `to_graph_json`, and `to_dot` (lazy/guarded body edges rendered dotted).
- `Amber::Engine` (`lib/amber/engine.rb`):
  - Single-flight `Mutex`-protected `@memo` and fact fast-path.
  - Priority-tiered short-circuiting: executes dynamic-priority strategies first, then static-priority tiers descending, breaking immediately once a valid outcome strictly beats the next tier's static priority (preventing expensive lower-tier deps such as LLM calls from pre-firing).
  - `ExecutionContext#method_missing` checks `resolvable?(name)` and propagates real runtime exceptions without masking them.
  - Thread-safe, deduplicated (`e.object_id`) error audit logging into `@audit_log` (`type: :error` with `error_class`, `error_message`, `exception`, `backtrace`, `strategy_index`, and legacy `failure`); `error_log` / `rejection_log` helpers; clean business skips are not logged.
  - Configurable `strict` (re-raise strategy exceptions) and `debug` (warn via `logger` or `Kernel.warn`) modes.
- `Amber::Result` (`lib/amber/result.rb`) & `Amber::Failure` (`lib/amber/failure.rb`): Encapsulate outcomes, priority, and explicit rule rejections.
