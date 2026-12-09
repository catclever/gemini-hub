---
id: fix_gemini_api_keysettingsjson_oauth_hijack_subdirectory_trust_and_effort_in_watchdogs_031
title: Fix GEMINI_API_KEY/settings.json OAuth hijack, subdirectory trust, and --effort
  in watchdogs
status: completed
priority: medium
tags: []
session: conversation://fa684b40-bf50-4ed6-b2bd-ca3411782925
---

# Fix GEMINI_API_KEY/settings.json OAuth hijack, subdirectory trust, and --effort in watchdogs

## 任务目标与背景
Fix OAuth hijacking by `settings.json` (`modelProvider: gemini`) + `GEMINI_API_KEY`, subdirectory `trustedWorkspaces` prompt in `-i` mode, and `agy 1.5.9` `--effort` / model ID compatibility in `remote_watchdog.sh` and `pve_watchdog.sh`:
1. `unset GEMINI_API_KEY` / `env -u GEMINI_API_KEY` for both `agy models` and `exec agy`.
2. Pass session-level `--settings '{"modelProvider":"","trustedWorkspaces":["<cwd>"]}'` to `agy models` and `exec agy` (preventing AI Studio key hijacking and subdirectory trust prompts without mutating global `settings.json`).
3. Use exact `agy 1.5.9` model IDs (`gemini-4-hydrogen-high`, `gemini-3.8-flash-medium`, `gemini-4-carbon-high`, with fallback chain `gemini-3.8-flash-high` / `gemini-4-argon-high` / `gemini-3.1-pro-high`) and omit `--effort` when model ID already encodes effort or is `3.8-flash`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
