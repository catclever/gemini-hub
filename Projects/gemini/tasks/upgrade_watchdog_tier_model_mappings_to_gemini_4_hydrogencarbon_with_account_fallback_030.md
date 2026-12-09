---
id: upgrade_watchdog_tier_model_mappings_to_gemini_4_hydrogencarbon_with_account_fallback_030
title: Upgrade watchdog --tier model mappings to Gemini 4 Hydrogen/Carbon with account
  fallback
status: completed
priority: medium
tags: []
session: conversation://fa684b40-bf50-4ed6-b2bd-ca3411782925
---

# Upgrade watchdog --tier model mappings to Gemini 4 Hydrogen/Carbon with account fallback

## 任务目标与背景
Upgrade `--tier` model mappings in `remote_watchdog.sh` and `pve_watchdog.sh`:
- `dev` (default): `gemini-4-hydrogen-high` (`effort: high`), auto-fallback to `gemini-3.8-flash` / `gemini-3.8-flash-high` (`effort: high`) when the active account does not support it.
- `ops`: keep `gemini-3.8-flash` (`effort: medium`).
- `pro`: `gemini-4-carbon-high` (`effort: high`), auto-fallback to `gemini-3.1-pro` (`effort: high`) when the active account does not support it.
Include `agy models` capability check (post-account-switch on PVE for `remote_watchdog.sh`, and on PVE via SSH for `pve_watchdog.sh`), syntax/dry-run verification, and sync to PVE.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
