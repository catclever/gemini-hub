---
id: host_freeze_backend_meta_capture_reload_173
title: 'Host Freeze v1.0 Backend: Card.Meta Pass-Through, CaptureModuleCard & Plugin
  Hot-Reload'
status: completed
priority: high
tags:
- architecture
- plugin
- backend
session: conversation://f02d8867-c211-4b1b-9cc3-b201d0775800
---

# Host Freeze v1.0 Backend: Card.Meta Pass-Through, CaptureModuleCard & Plugin Hot-Reload

## 任务目标与背景
Implement Host Freeze v1.0 Go backend extensions so Finnegan.app can host arbitrary future card-creating plugins without recompiling Core:
1. Card.Meta Lossless Pass-Through (cards.go, storage.go, core/models/babel.go):
   - Add `Meta map[string]interface{} `json:"meta,omitempty" yaml:",inline"`` to `Card` and `BabelCard`.
   - Update `ParseCardFile` in `storage.go` and `PromoteToLocal` in `cards.go` to losslessly parse and serialize arbitrary unknown YAML frontmatter keys into `Card.Meta` while maintaining 100% backward compatibility with existing fields (`brand`, `platform`, `price`, `intent`, `availability`, `snapshotPath`, `screenshotPath`, `location`, `weather` — populate both legacy struct fields if present AND mirror/expose custom keys via `Meta`).
2. Extend `CardTypeSpec` & Add `CaptureProvider` Contract (core/module/manifest.go, core/module/external_bridge.go):
   - Extend `CardTypeSpec` with `Name`, `Description`, `Icon`, `Prefix` (e.g. `:curio`), `SubmitLabel` (e.g. `标本入库`), `BadgeColor`, `Selectable bool`, and `ShellStyle map[string]string`.
   - Define `CaptureRequest`, `CaptureResult`, and `CaptureProvider` (`CaptureCard(ctx context.Context, req CaptureRequest) (*CaptureResult, error)`) in `core/module/manifest.go`.
   - Implement `CaptureProvider` on `ExternalModule` in `core/module/external_bridge.go` invoking subprocess with `"method": "capture_card"`, injecting `FINNEGAN_HOME` and `FINNEGAN_PLUGIN_DATA_DIR` (`<home>/.finnegan/data/<plugin_name>`) environment variables into every plugin subprocess (`invokeSubprocess`, `--finnegan-manifest`, `--finnegan-ui`).
3. Generic `CaptureModuleCard` & Plugin Hot-Reload (`app_capture.go`, `app_search_cmd.go`, `app.go`):
   - Add Wails binding `CaptureModuleCard(cardType string, text string, images []ImagePayload, extraMeta map[string]interface{}) (string, error)` on `*App`: finds the module owning `cardType` (via `ManifestProvider`), invokes `CaptureCard`, writes the resulting Markdown card (including standard frontmatter + `Meta` YAML fields) into `<home>/Scattering/<timestamp>-<slug>.<cardType>.md` via `watcher.GetWatcher().WriteFile` (unless plugin already persisted the file and returned `FilePath`), and publishes `bus.EventThoughtCaptured`.
   - Add `module.ClearExternalPlugins()` + `App.ReloadExternalPlugins() ([]module.ModuleManifest, error)` Wails binding + built-in `/reload` system command (or `plugins:reload`) + debounced `fsnotify` watcher on `<home>/.finnegan/plugins/` emitting `"modules:reloaded"` Wails runtime event.
Reference KB: ~/.gemini/Projects/Finnegan/kb/architecture_modules.md, ~/.gemini/Projects/Finnegan/kb/module_development_guide.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (Task #173)
- **质量验证**：PVE 端已完成 `Card.Meta` YAML 无损透传（`storage.go` / `cards.go` / `core/models/babel.go`）、`CaptureProvider` 与子进程 `FINNEGAN_HOME`/`FINNEGAN_PLUGIN_DATA_DIR` 环境变量注入（`core/module/manifest.go` / `external_bridge.go`）、`App.CaptureModuleCard` 与 `App.ReloadExternalPlugins` + `/reload` 命令及 `fsnotify` 插件目录监听（`app_capture.go` / `app_search_cmd.go` / `app_events.go`），`go test ./...` 全量通过。
- **交付与同步**：已通过 `mutagen sync flush Finnegan` 同步回本地工作区。
