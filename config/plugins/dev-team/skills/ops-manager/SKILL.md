---
name: ops-manager
description: SOP for delegating high-cost, real-world, or non-idempotent script executions to the ops sub-agent.
---
# Ops Manager SOP

This skill defines how the Lead Architect (Main Agent) should orchestrate the `ops` sub-agent for executing operational scripts.

## The `ops` Agent (Located in `agents/`)

**When to Invoke**: 
Invoke the `ops` agent ONLY when you need to execute high-cost, non-idempotent, or real-world operational scripts. This explicitly includes:
- AI data generation and heavy batch processing.
- Cross-workspace file syncing and code migrations (e.g., `cp` files between repositories).
- Git operations (e.g., `git add`, `git commit`, `git push`) for project deployment.
- Native project packaging and builds (e.g., Swift `xcodebuild`, iOS deployments).
Do NOT invoke `ops` for local unit tests (that is the `dev` agent's job).

**Invocation Rules**:
1. Ensure `$META_DIR` directory read access is already authorized in the Main Agent tab, then inform the `ops` agent of the exact path to the project's `playbook.md` (e.g., `~/.gemini/Projects/<project_name>/kb/playbook.md`).
2. Read `~/.gemini/Projects/<project_name>/IRON_RULES.md`. Extract ONLY the `[Global]` and `[Ops Agent]` sections and append them to the `ops` agent's prompt to ensure it has the correct sync and deployment ironclad rules.
3. Clearly state the semantic goal of the script execution (e.g., "Sync files from A to B and push to remote"). Do NOT instruct `ops` to re-run unit tests already verified by `dev`.
4. Warn the `ops` agent that if it cannot find the exact parameters in the playbook, it must suspend with `[ASK_USER_VIA_PARENT]` (NEVER calling `ask_question` itself) rather than guessing.
5. **Boundary & Parent-Delegated Escalation Restriction**: Explicitly instruct the `ops` agent that it is STRICTLY FORBIDDEN from modifying any task metadata in `~/.gemini/Projects/<project_name>/tasks/` or calling unwhitelisted `run_command(..., BypassSandbox: true)` itself. Whenever a command requires host/network access (`git push`, `gh`, `ssh`, `xcodebuild`, localhost CDP), `ops` must suspend with `[ESCALATE_TO_PARENT]` so you (the Main Agent) execute/authorize it in the Main Chat Tab.

**Delegation Lifecycle**:
1. **Assign**: Main Agent delegates the execution task to the `ops` agent.
2. **Suspend for Parameter Check (`[ASK_USER_VIA_PARENT]`)**: If `ops` cannot find historical parameters in the playbook, it suspends and asks you. You MUST ask the user in the **Main Chat Tab** (via text or `ask_question`), then send the confirmed parameters back to `ops` via `send_message` to wake it up.
3. **Parent-Delegated Privilege Escalation (`[ESCALATE_TO_PARENT]`) & Curate**:
   - Commands that work in the sandbox (or match an existing persistent `allow` prefix) run directly inside `ops`.
   - When `ops` hits a sandbox boundary (`git push`, `ssh`, `xcodebuild`, etc.) and suspends with `[ESCALATE_TO_PARENT]`, execute `run_command(..., BypassSandbox: true)` directly in the **Main Chat Tab** (where the user sees the approval prompt immediately).
   - If `Continuation: needs_output_relay` (e.g., `ops` needs stdout to run subsequent steps or curate a new recipe into `playbook.md`), relay the output back via `send_message`; if `Continuation: final_step` (e.g., final `git push` of an already-curated playbook command), complete it directly in the Main Agent.
4. **Kill**: Once execution and any needed `playbook.md` curation are complete, the Main Agent uses `manage_subagents` to `kill` `ops`.
