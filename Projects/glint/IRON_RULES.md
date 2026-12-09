# IRON RULES — Glint

## [Global]
- **Project-Environment**: `Local`
- **Workspace**: `/Users/kael/Projects/glint`
- **PVE-Test-Dir**: `None` (macOS native AppKit GUI engine; builds and runs exclusively on local macOS)
- **Tech Stack**: Swift 6, AppKit (`NSPanel`, `NSVisualEffectView`), WebKit (`WKWebView`, `WKWebsiteDataStore`), target **macOS 14.0+** (Sonoma / Sequoia)
- **Build & Packaging System**: SwiftPM (`Package.swift`) + shell app-bundle packager (`scripts/build_app.sh` -> `build/Glint.app`), zero `.xcodeproj` / Electron dependencies
- **Bundle ID & Schemes**: `dev.local.glint`; registers `http`, `https` (Viewer role for Velja) and `glint` (`glint://peek?url=...`)
- **Runtime Config Path**: `~/.config/glint/config.json`

## [Main Agent]
- All project metadata (`kb/`, `tasks/`, `docs/`, `design/`, `commands/`) MUST reside exclusively in `/Users/kael/.gemini/Projects/glint/`; NEVER create metadata folders inside `/Users/kael/Projects/glint`.
- Use `kanban-task-manager` MCP tools exclusively for `tasks/` and `knowledge-manager` MCP tools exclusively for `kb/`.
- Follow `task-breakdown` -> `dev-manager` for code changes and `ops-manager` for `/Applications` installation, LaunchServices (`lsregister`) registration, or Git release operations.
- Enforce the Single-Run Unit Test Policy: directly reuse `dev`'s sandbox `swift build` / `swift test` metrics after `merger` completes unless `[POST_MERGE_TEST_REQUIRED]` is explicitly flagged.

## [Dev Agent]
- Only create or edit source files inside `/Users/kael/Projects/glint`.
- Target **macOS 14.0+** with **Swift 6** strict concurrency compatibility (`@MainActor` isolation for AppKit/WebKit UI components).
- Note on SwiftPM + Draft Suffix Rule: Write draft files in `/Users/kael/Projects/glint` using the `_task_<num>` suffix rule (e.g., `Package_task_002.swift`, `Sources/GlintCore/URLRouter_task_002.swift`), and verify `swift build` / `swift test` using canonical filenames inside your personal `brain/<id>/scratch/` directory (or emit `[POST_MERGE_TEST_REQUIRED: swift test]` if modifying an existing module where isolated scratch verification is impractical).
- Verify compilation and logic via `swift build` and `swift test` inside the sandbox.
- STRICTLY FORBIDDEN from modifying `/Users/kael/.gemini/Projects/glint/tasks/`, calling `ask_question`, or calling unwhitelisted `run_command(..., BypassSandbox: true)`. Escalate via `[ESCALATE_TO_PARENT]` or `[ASK_USER_VIA_PARENT]`.

## [Ops Agent]
- Consult `/Users/kael/.gemini/Projects/glint/kb/playbook.md` before running packaging, installation, or Git workflows.
- Assemble and ad-hoc sign `build/Glint.app` via `bash scripts/build_app.sh` (`codesign --force --deep -s - build/Glint.app`).
- When syncing `Glint.app` to `/Applications/Glint.app` or invoking `lsregister` outside the workspace sandbox, suspend with `[ESCALATE_TO_PARENT]` so the Main Agent executes host-level operations in the Main Chat Tab.
- STRICTLY FORBIDDEN from modifying `/Users/kael/.gemini/Projects/glint/tasks/` or calling `ask_question` directly.
