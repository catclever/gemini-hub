---
title: 'PVE Antiverse: agy -i never exits after DONE (session leak)'
description: agy -i stays resident in its TUI after writing the DONE signal; runner-level
  warm/sleep logic never runs unless antiverse-run gets --signal-file (sentinel reaper).
  Any dispatcher must pass it.
date: '2026-11-17'
---

# agy -i never exits after DONE

## Symptom (2026-11-17)
PVE load 271, swap 511/512Mi, 27 `who` users. 10 Zellij task sessions alive 8-10h after their `/tmp/<task>.signal` said DONE; each held a resident `agy` (~80MB).

## Root cause
`agy -i` (interactive) finishes the prompt, writes DONE, and then **waits for the next user input forever**. The runner's `script -c ...` never returns, so the 2h warm-period / EXITED sleep code after it is unreachable. Mac watchdogs polling via SSH every 15s also add long-lived SSH connections while tasks run.

## Fix (task #032)
- `antiverse-run --signal-file <path> [--reap-grace 60]` launches `antiverse-sentinel watch` in the runner. On DONE*/FAILED* (IN_PROGRESS ignored) it waits the grace, defers while a Zellij client is attached, writes `/tmp/antiverse_<safe>.reaped`, TERM->KILL the agy subtree. Runner sees the marker, skips Level-1 `agy -c` auto-revive, enters the lightweight warm loop, then `save-session` + `kill-session` -> `(EXITED - attach to resurrect)`.
- Backup layer: `antiverse reap '<session>' [--force]` (pid file `/tmp/antiverse_<safe>.pid`), fired detached by `pve_watchdog.sh` and `remote_watchdog.sh` (EXIT trap) after DONE.

## Rules
- Any new dispatcher that runs agy through `antiverse-run` MUST pass `--signal-file`.
- `--as-tab` warm loop only exits its own tab; never kill the shared session.
- Emergency cleanup: for each DONE session `zellij --session S action save-session; zellij kill-session S` (stays resurrectable). Orphan agy without a session -> `kill <pid>`.
- `zellij action dump-screen` needs `-p terminal_0` for detached sessions.
