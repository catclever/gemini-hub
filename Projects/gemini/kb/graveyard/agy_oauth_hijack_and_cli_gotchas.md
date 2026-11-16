---
title: agy OAuth Hijack by GEMINI_API_KEY + settings.json & agy 1.5.9 CLI Gotchas
description: Prevent GEMINI_API_KEY + settings.json modelProvider from hijacking agy
  OAuth, bypass subdirectory trust prompts via session --settings, and omit --effort
  on effort-suffixed/3.8-flash models in agy 1.5.9.
date: '2026-11-17'
---

# `settings.json` (`modelProvider: gemini`) + `GEMINI_API_KEY` OAuth Hijack & `agy 1.5.9` CLI Gotchas

## Root Cause
1. **OAuth Login Hijacking**:
   - On PVE, `/root/.gemini/antigravity-cli/settings.json` sets `"modelProvider": "gemini"`, and `/etc/environment` + `/root/.bashrc` export `GEMINI_API_KEY`.
   - When `remote_watchdog.sh` or `pve_watchdog.sh` sources those environment files and runs `agy`, `agy` authenticates via AI Studio API Key (`ChainedAuth: authenticated via gemini_api_key, email=`), bypassing `/root/.gemini/antigravity-cli/antigravity-oauth-token` (set by `agy-account switch`) and failing with:
     `failed_precondition: cloud conversations are not enabled for this user`
   - Simply unsetting `GEMINI_API_KEY` without overriding `modelProvider` fails with `GEMINI_API_KEY environment variable is not set`.
2. **Subdirectory Trust Prompt in `-i` Mode**:
   - `settings.json` `trustedWorkspaces` only lists parent directories (e.g. `/root/Projects/ruby_lab`), causing interactive directory trust prompts on subdirectories (e.g. `/root/Projects/ruby_lab/Dalembert`).
3. **`--effort` Incompatibility in `agy 1.5.9`**:
   - `agy 1.5.9` encodes reasoning effort directly in model IDs (`gemini-4-hydrogen-high`, `gemini-3.8-flash-medium`, `gemini-4-carbon-high`, etc.) and rejects `--effort` on `gemini-3.8-flash` (`--effort is not supported for model "gemini-3.8-flash"`).

## Fix / Mandatory Pattern
- Always run `agy models` and `exec agy` with `env -u GEMINI_API_KEY` (and `unset GEMINI_API_KEY` after sourcing profiles).
- Always pass session-level `--settings '{"modelProvider":"","trustedWorkspaces":["<TARGET_CWD>"]}'` (or `{"modelProvider":""}` when no CWD is passed) so `modelProvider` and `trustedWorkspaces` are overridden per-session without modifying global `settings.json`.
- Use exact effort-suffixed model IDs (`gemini-4-hydrogen-high`, `gemini-3.8-flash-medium`, `gemini-4-carbon-high`) and omit `--effort` whenever the model ID already ends in `-(low|medium|high|xhigh|max)` or is `*3.8-flash*`.
