## [Global]
**Environment**: **PVE-Native** (PVE runs tests/dev workloads via Mutagen sync). All heavy development tasks may be delegated to PVE remote agents using the `pve-dispatch` skill.
**Git Topology**: Mac is the **single authoritative Git source** for sub-projects synced with `Ignore VCS mode: Ignore` (including `amber`, `llm_json`, `ruby_llm`, etc. — do NOT initialize `.git` on PVE for these sub-projects). Do NOT force initialize `git init` at the root `ruby_lab` container level.
**Multi-Repo Architecture**: The root `ruby_lab` directory is a container. Each sub-project (like `amber`, `ruby_llm`, etc.) MUST remain an independent git repository. Do NOT initialize a git repo in the root folder. Maintain this logic for all future sub-projects.

## [Main Agent]
- After local verification, you must trigger ops to sync.

## [Dev Agent]
- Only write code to the local folder.

## [Ops Agent]
- Use appropriate PVE commands.
