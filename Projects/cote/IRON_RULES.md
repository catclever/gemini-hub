# IRON RULES — Cote

## [Global]
- **Project-Environment**: `Local`
- **Workspace**: `/Users/kael/Projects/cote`
- **PVE-Test-Dir**: `None` (macOS native AppKit GUI app; builds and runs exclusively on local macOS)
- **Positioning**: macOS 原生多平台发帖与表单半自动投递工作台（“信鸽舍 / 放飞台”），与 **Glint**（瞬态预览 + 工具抽屉）、**Qled**（本地文档预览）、**Curio**（电商采选注入台）同为独立姊妹项目。
- **Tech Stack**: Swift 6, AppKit (`NSWindow` / `NSPanel`, `NSVisualEffectView`), WebKit (`WKWebView`, `WKWebsiteDataStore`, `WKUserScript`), target **macOS 14.0+** (Sonoma / Sequoia)
- **Build & Packaging System**: SwiftPM (`Package.swift`) + shell app-bundle packager (`scripts/build_app.sh` -> `build/Cote.app`), zero `.xcodeproj` / Electron dependencies
- **Bundle ID & Schemes**: `dev.local.cote`; custom URL scheme `cote://` (e.g. `cote://draft?file=...` / `cote://open?site=...`)
- **Runtime Config Path**: `~/.config/cote/config.json` (plus `~/.config/cote/adapters/` for pluggable site adapters)
- **Theme Color (Peacock)**: `#818CF8`（鸽羽靛 / Dove Indigo）
- **Safety Boundary (Human-in-the-Loop)**: **硬停在待发布预览态**，严禁自动点击最终 Publish/Submit 按钮，严禁绕过登录/验证码/风控校验，严禁使用无头爬虫或批量灌水。

## [Main Agent]
- All project metadata (`kb/`, `tasks/`, `docs/`, `design/`, `commands/`) MUST reside exclusively in `/Users/kael/.gemini/Projects/cote/`; NEVER create metadata folders inside `/Users/kael/Projects/cote`.
- Use `kanban-task-manager` MCP tools exclusively for `tasks/` and `knowledge-manager` MCP tools exclusively for `kb/`.
- Follow `task-breakdown` -> `dev-manager` for code changes and `ops-manager` for `/Applications` installation, LaunchServices (`lsregister`) registration, or Git release operations.
- Enforce the Single-Run Unit Test Policy: directly reuse `dev`'s sandbox `swift build` / `swift test` metrics after `merger` completes unless `[POST_MERGE_TEST_REQUIRED]` is explicitly flagged.

## [Dev Agent]
- Only create or edit source files inside `/Users/kael/Projects/cote`.
- Target **macOS 14.0+** with **Swift 6** strict concurrency compatibility (`@MainActor` isolation for AppKit/WebKit UI components).
- Reuse proven native patterns from sibling projects: Glint's strong-ref `NSApplicationDelegate`, `WKWebsiteDataStore(forIdentifier:)` multi-account isolation, local proxy detection & optional `rbw` autofill; Curio's `WKUserScript` DOM injection & `34px` bottom status HUD bar (avoiding macOS top `32pt` titlebar hit-test conflicts).
- Write draft files in `/Users/kael/Projects/cote` using the `_task_<num>` suffix rule and verify compilation/tests via `swift build` and `swift test` inside the sandbox.
- STRICTLY FORBIDDEN from modifying `/Users/kael/.gemini/Projects/cote/tasks/`, calling `ask_question`, or calling unwhitelisted `run_command(..., BypassSandbox: true)`. Escalate via `[ESCALATE_TO_PARENT]` or `[ASK_USER_VIA_PARENT]`.

## [Ops Agent]
- Consult `/Users/kael/.gemini/Projects/cote/kb/playbook.md` (once created) before running packaging, installation, or Git workflows.
- When syncing `Cote.app` to `/Applications/Cote.app` or invoking `lsregister` outside the workspace sandbox, suspend with `[ESCALATE_TO_PARENT]` so the Main Agent executes host-level operations in the Main Chat Tab.
- STRICTLY FORBIDDEN from modifying `/Users/kael/.gemini/Projects/cote/tasks/` or calling `ask_question` directly.
