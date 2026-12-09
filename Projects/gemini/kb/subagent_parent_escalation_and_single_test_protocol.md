---
title: Sub-Agent Parent-Delegated Escalation & Single-Run Unit Test Protocol
description: Soft protocol routing all sub-agent privilege escalations ([ESCALATE_TO_PARENT])
  and user prompts ([ASK_USER_VIA_PARENT]) to the Main Agent tab, plus single-run
  unit test reuse across local and Descartes workflows.
date: '2026-11-11'
---

# Sub-Agent Parent-Delegated Escalation & Single-Run Unit Test Protocol

## 1. Background & Core Problem
1. **Swallowed Sub-Agent Popups (60s Timeout)**: Interactive UI prompts triggered inside local Mac sub-agents (`run_command` with unwhitelisted `BypassSandbox: true`, `ask_question`, or ungranted non-workspace file `ASK` dialogs) attach to the sub-agent's hidden background pane rather than the user's active Main Chat Tab, silently timing out after 60 seconds. Meanwhile, lacking explicit escalation instructions caused sub-agents to either spin inside futile sandbox workarounds (`Operation not permitted`, blocked network/DNS/localhost/SSH) or self-trigger `BypassSandbox: true`.
2. **Redundant Unit Test Execution**: Although `merger` never ran tests, Main Agents frequently re-ran the full unit test suite post-merge to populate Kanban Dual-Track Verification (`## 验证结论`), and `descartes-dispatch` manual acceptance instructed a 3rd test run after `descartes_watchdog.sh --verify` had already verified the exact commit.

## 2. Parent-Delegated Escalation & Interaction Soft Protocol
Implemented across `GEMINI.md`, `config/plugins/dev-team/agents/{dev,merger,ops}.yaml`, `dev-manager/SKILL.md`, and `ops-manager/SKILL.md`:

- **Zero Sub-Agent Popups**: Sub-agents are strictly forbidden from calling `ask_question` or calling `run_command(..., BypassSandbox: true)` (unless the Main Agent explicitly confirms the command prefix is already in persistent `allow` grants).
- **No Sandbox Workaround Loops**: Upon hitting macOS Seatbelt restrictions (`Operation not permitted`, `~/.gemini/config/` write blocks, network/DNS blocks like `git push`/`gh`/`uv` package fetch, localhost CDP sockets, Keychain/SSH/`xcodebuild`), sub-agents must immediately stop and end their turn (entering suspended/idle state).
- **Structured Suspension Tags**:
  - `[ESCALATE_TO_PARENT]`: Includes (1) exact `CommandLine` (or file mapping for `merger`), (2) `WorkingDirectory`, (3) `Reason`, and (4) `Continuation: needs_output_relay | final_step`.
  - `[ASK_USER_VIA_PARENT]`: Used whenever user preference or missing `playbook.md` parameters require confirmation.
- **Main-Tab Relay Loop**:
  1. **Pre-Dispatch**: Main Agent proactively ensures `$META_DIR` read access is authorized before spawning sub-agents that read `kb/` or `playbook.md`.
  2. **Execution & Relay**: Upon receiving `[ESCALATE_TO_PARENT]` or `[ASK_USER_VIA_PARENT]`, the Main Agent executes `run_command(..., BypassSandbox: true)` or `ask_question` directly in the **Main Chat Tab** (100% visible to the user; clicking *Always Allow* also persists prefix grants for future sub-agents).
  3. **Wakeup vs. Direct Close**: If `Continuation: needs_output_relay`, Main Agent sends stdout/user choice back via `send_message` to wake the sub-agent; if `Continuation: final_step` (e.g., final `git push` or protected file overwrite), Main Agent completes the step directly and kills the sub-agent.

## 3. Single-Run Unit Test & Evidence Reuse Standard
- **Local `dev -> merger -> acceptance` Flow**: Unit tests run **only ONCE**.
  - Normal case: `dev` runs unit tests once in its sandbox and reports the exact command + pass/fail metrics; after `merger` swaps files, the Main Agent **directly reuses `dev`'s reported metrics** in Kanban `## 验证结论` and is forbidden from re-running the test suite.
  - Draft suffix exception (`[POST_MERGE_TEST_REQUIRED: <cmd>]`): When `_task_<id>` draft filenames prevent existing project test suites from importing the modified module without duplicating the repo, `dev` performs lightweight syntax checks only and emits `[POST_MERGE_TEST_REQUIRED: <cmd>]`, deferring the single full unit test run to post-merge.
- **Descartes Watchdog Flow**: Manual acceptance (`descartes-dispatch/SKILL.md`) reuses the `--verify` gate result from `/tmp/descartes_<Task_ID>.log` without re-running project tests unless `--verify` was omitted or post-watchdog edits occurred.
