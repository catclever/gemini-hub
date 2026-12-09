---
name: dev-manager
description: "SOP for delegating tasks to LOCAL sub-agents (and direct Mac-to-Cloud Remote Agent dispatch). Use this for standard Mac projects. Do NOT use for PVE-Native projects."
---
# Dev Manager SOP

This skill defines how the Lead Architect (Main Agent) should orchestrate its sub-agents for coding tasks on local Mac projects.

## Host Boundary & Invocation Standard
> [!CRITICAL]
> - **Local Subagents (`invoke_subagent` Only)**: When delegating tasks to local `dev` or `merger` subagents on Mac (inside the Antigravity client), you MUST exclusively use the native `invoke_subagent` tool to spawn subagents directly in the IDE conversation tree. You are **STRICTLY FORBIDDEN** from running raw `agy` for local workspace execution.
> - **Cloud Remote Agent Dispatch from Main Conversation (No PVE Hop Needed)**: When the user asks in a local Mac project conversation to offload a task to a Google Cloud Remote Agent (`agy --remote-agent`) using the current Mac account, run `remote_watchdog.sh` directly on Mac without SSHing into PVE:
>   ```bash
>   nohup bash ~/.gemini/config/scripts/remote_watchdog.sh \
>     -t "<Task_ID>" \
>     -r "catclever/<project>" \
>     -d "$PWD" \
>     -b "main" \
>     --tier "dev" \
>     --autonomous \
>     --auto-merge \
>     -p "<Distilled Prompt + Acceptance Criteria>" \
>     > /dev/null 2>&1 &
>   ```
>   *(If `-a <account>` multi-account switching or overnight lid-close queue execution is requested, route through the `pve-dispatch` skill Mode B2 via `ssh Antigravity` instead.)*

## Available Sub-Agents (Located in `agents/`)

### 1. The `dev` Agent
- **Role**: Writes code, fixes bugs, and performs sandboxed verification.
- **Completion Condition**: The `dev` agent is ONLY considered completed AFTER the user has manually tested and explicitly accepted the code changes. Until then, it stays suspended (idle), waiting for you to relay user feedback for further fixes.
- **Invocation Rules**:
  - Pass the `Task ID` in the invocation prompt.
  - Read `~/.gemini/Projects/<project_name>/IRON_RULES.md`. Extract ONLY the `[Global]` and `[Dev Agent]` sections and append them to the `dev` agent's prompt to prevent context pollution.
  - **Knowledge Synthesis & Reading Guidance**: Search `~/.gemini/Projects/<project_name>/kb/knowledge.md` for relevant conventions, schemas, or gotchas. Synthesize them into customized, concrete task requirements (NEVER blindly paste raw markdown documents into the prompt). Explicitly provide the specific paths to the relevant `kb/` documents that the `dev` agent can read for deep context.
  - Inform the `dev` agent of the files it needs to read. Remind it of the suffix rule (`_task_name`) for draft files.
  - **Boundary & Escalation Restriction**: Explicitly instruct the `dev` agent that it is STRICTLY FORBIDDEN from modifying any task files in `~/.gemini/Projects/<project_name>/tasks/`, calling `ask_question`, or calling unwhitelisted `run_command(..., BypassSandbox: true)`. Any host permission escalation or user question MUST be returned via `[ESCALATE_TO_PARENT]` / `[ASK_USER_VIA_PARENT]` for you (the Main Agent) to handle in the Main Chat Tab.

### 2. The `merger` Agent
- **Role**: Replaces original source files with the development drafts (STRICTLY FORBIDDEN from running unit tests).
- **Completion Condition**: The `merger` agent is considered completed the moment it successfully finishes backing up and replacing the files. It requires no user verification.
- **Invocation Rules**:
  - Invoke ONLY after the `dev` agent has successfully reported its draft files.
  - Pass the exact mapping of draft files to original files (e.g., "Replace `api.py` with `api_task_001.py`").
  - Instruct the `merger` agent to backup the original files (e.g., `api.bak.py`) before overwriting, prefer native file tools (`read_file` + `write_file`) over shell `mv` on protected paths, and immediately suspend with `[ESCALATE_TO_PARENT]` (never `BypassSandbox: true`) if a protected directory blocks replacement.

## Delegation Lifecycle

0. **Prerequisite & Pre-Dispatch GC [节点 A]**:
   - You MUST NOT invoke a `dev` agent unless you have already executed the `task-breakdown` skill and created the task in Kanban via MCP.
   - **Proactive Metadata Authorization**: Ensure `$META_DIR` directory access is already authorized in the Main Agent tab before dispatching sub-agents that read `kb/` documents.
   - **Silent GC Before Dispatch**: Prior to invoking a new sub-agent, silently check the session tree (`manage_subagents`) and background tasks (`manage_task`). Silently kill any previously closed/completed sub-agents and purge finished zombie tasks to keep the context clean.
1. **Assign**: Main Agent reads the task and invokes the `dev` agent, passing the `Task ID`.
2. **Suspend, Escalation Relay & Review**:
   - If `dev` suspends with `[ESCALATE_TO_PARENT]` or `[ASK_USER_VIA_PARENT]`, execute `run_command(..., BypassSandbox: true)` or `ask_question` directly in the **Main Chat Tab**, then send the result back via `send_message` to wake `dev`.
   - Once `dev` finishes drafting and reports its sandbox test metrics, review the results.
3. **Merge (Draft) & Single-Run Unit Test Reuse**:
   - Invoke the `merger` agent to apply the drafts (if `merger` escalates a protected-path write via `[ESCALATE_TO_PARENT]`, complete the overwrite directly in the Main Agent). Once merged, immediately **kill** the `merger` agent.
   - **Single-Run Unit Test Policy (严禁重复跑单测)**: Directly reuse `dev`'s reported unit test command and pass/fail metrics for Kanban `## 验证结论`—do **NOT** re-run the unit test suite post-merge! Only run unit tests once post-merge if `dev` explicitly emitted `[POST_MERGE_TEST_REQUIRED: <cmd>]` because `_task_xxx` draft filenames prevented existing test suites from importing the module.
4. **User Verification & Post-Acceptance Silent GC [节点 B]**: The Main Agent asks the user to manually verify the changes. 
   - *If rework is needed*: Wake up the suspended `dev` agent by sending it a message with the feedback. Repeat from step 2.
   - *If verified*: The task is complete. Mark the Kanban task status as `completed` via MCP, and **immediately and silently kill** the `dev` agent. If multiple agents ran or local scratch files piled up, optionally trigger `python3 ~/.gemini/config/scripts/clean_subagents.py --session <current_conversation_id> --min-age-hours 24 --quiet` silently.
