# Curio Ironclad Rules

## [Global]
- **Project-Environment**: `Local`
- **Workspace-Dir**: `/Users/kael/Projects/Curio`
- **Metadata-Dir**: `~/.gemini/Projects/Curio`
- **PVE-Test-Dir**: `None`
- **Target Platform & Stack**: macOS 14.0+ (Sonoma / Sequoia), Swift 6, AppKit (`NSWindow` / `WKWebView`), SwiftUI, SQLite (`GRDB.swift`), native `URLSession` WebDAV client.
- **Bundle ID & Distribution**: `dev.local.curio`, Non-App-Sandbox distribution (local direct install / Developer ID) so the app can directly read/write `~/.config/curio/config.json`.
- **Three-Tier Storage Boundary (Strict)**:
  - **Cold Vault (Source of Truth)**: 115 cloud drive via Alist WebDAV (`/dav/...`), immutable small JSON + image files (`CurioVault/`). **NEVER** depend on FUSE / rclone local mounts.
  - **Persistent Local State**: `~/Library/Application Support/dev.local.curio/` — MUST store `curio.sqlite` (including `sync_queue`) and unsynced `staging/`. **NEVER** place unsynced data or SQLite in `~/Library/Caches/`.
  - **Rebuildable Hot Cache**: `~/Library/Caches/dev.local.curio/` — ONLY stores `thumbs/<uuid>.jpg` and `lru_originals/` (default cap 500MB).
- **Credentials & Config**: Configuration lives in `~/.config/curio/config.json`; secrets (Alist WebDAV password `curio.alist.webdav`, LLM API key `curio.llm.apikey`) MUST live exclusively in macOS Keychain, never committed or written to plaintext JSON.
- **Canonical Entity Identifiers**:
  - `shops.id` MUST strictly follow `{platform}_{platform_shop_id}` (e.g., `1688_98213`, `taobao_44102`).
  - `items.id` is UUID v4; cloud folder bucketed by `items/YYYY-MM/<uuid>/`.
- **Thumbnail Format**: Use macOS native `ImageIO` hardware JPEG encoding (`thumb.jpg`, width 400px, quality 0.78) to avoid third-party C encoder dependencies and guarantee cross-platform previewability.
- **Alist 115 Rate-Limit Discipline**: Outbound WebDAV `sync_queue` MUST enforce `maxConcurrency = 1`, `600ms` base interval, exponential backoff (`5s -> 15s -> 60s -> 300s`) on `429/503`, `createdDirCache` for `MKCOL`, and require Alist `Native Proxy` (never 302 redirect).

## [Main Agent]
- All project metadata (`IRON_RULES.md`, `git_status.md`, `kb/`, `tasks/`, `docs/`, `design/`) MUST remain exclusively inside `~/.gemini/Projects/Curio/` — never write `.agent/`, `kb/`, or `tasks/` into `/Users/kael/Projects/Curio`.
- Use `knowledge-manager` MCP (`kb_search`, `kb_read`, `kb_record`, `kb_audit`) for all KB reads/writes and audit every architectural proposal via `kb_audit` before presenting it to the user.
- Use `kanban-task-manager` MCP (`list_tasks`, `create_task`, `update_task_status`, `update_task_content`) for all task tracking.
- Delegate coding/build/exploration via `dev-manager` and `ops-manager` (Local topology). When injecting `IRON_RULES.md` into sub-agents, slice ONLY `## [Global]` + the matching role section (`## [Dev Agent]` or `## [Ops Agent]`).

## [Dev Agent]
- Target Swift 6 strict concurrency; run capture, AI VLM, and WebDAV sync pipelines inside dedicated Swift `Actor`s to prevent data races.
- SQLite (`GRDB.swift`) MUST always execute `PRAGMA foreign_keys = ON;` and `PRAGMA journal_mode = WAL;` on database connection open.
- **Capture ↔ AI Decoupling**: Saving an item (`⌘S`) MUST immediately write local SQLite + thumbnail + initial `meta.json` and enqueue `item_bundle` into `sync_queue`. AI VLM enrichment runs asynchronously afterward and appends a lightweight `item_meta` sync job without blocking initial archival.
- **`WKWebView` Anti-Detection & Capture**:
  - Explicitly set macOS Safari `customUserAgent` (containing `Safari/605.1.15`).
  - Use a fixed UUID `WKWebsiteDataStore(forIdentifier:)` for persistent logins.
  - Implement `WKUIDelegate` to handle `target="_blank"` and 1688 image search tabs.
  - `.atDocumentStart` `WKUserScript` must passively intercept `fetch`, `XMLHttpRequest`, Alibaba `mtop` JSONP callbacks, and inline initial hydration state (`__INIT_DATA` / `__INITIAL_STATE__`) with zero extra network requests.
- `meta.json` v1 `priceHistory` entries MUST include `proofImageName` so cold rebuild preserves proof screenshot bindings.
- Write unit tests using mocked `URLProtocol` for WebDAV queue/backoff/MKCOL and temporary directories for SQLite & file staging; never hit live 115/Alist or real `~/.config/curio` in unit tests.

## [Ops Agent]
- Manage SwiftPM / Xcode builds (`swift build`, `swift test`, `xcodebuild`), local `.app` bundling, and Git operations inside `/Users/kael/Projects/Curio`.
- Verify `git status` before switching branches or tagging releases; never commit secrets, `.DS_Store`, `.build/`, `DerivedData/`, or local SQLite/cache files.
- Ensure build artifacts preserve Non-App-Sandbox entitlements (`com.apple.security.app-sandbox = false` or omitted) matching `dev.local.curio`.
