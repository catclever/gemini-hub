---
id: curio_standalone_plugin_migration_175
title: Migrate Curio out of Core into Standalone plugins/curio (curio.plugin) & Verify
  Closed Loop
status: completed
priority: high
tags:
- plugin
- curio
- verification
session: conversation://f02d8867-c211-4b1b-9cc3-b201d0775800
---

# Migrate Curio out of Core into Standalone plugins/curio (curio.plugin) & Verify Closed Loop

## 任务目标与背景
Migrate Curio completely out of Finnegan Core into the first standalone single-file external plugin (`plugins/curio/` -> `~/.finnegan/plugins/curio.plugin`) and verify the full Host Freeze v1.0 closed loop:
1. Build Standalone `plugins/curio/` (`package main` with `//go:embed ui.js`):
   - Implement `--finnegan-manifest` (declaring `name: "curio"`, `cardTypes: [{ type: "curio", name: "奇物标本", icon: "🏺", prefix: ":curio", submitLabel: "标本入库", selectable: true, uiEntry: "/api/plugins/curio/ui.js" }]`), `--finnegan-ui`, and stdin/stdout JSON/NDJSON handler for `capture_card` (Gemini Vision screenshot metadata extraction + hero/snapshot saving into `FINNEGAN_HOME/assets/curio` & `FINNEGAN_HOME/archives` + text-only fallback) and `execute_command` / `execute_action`.
   - Author framework-agnostic `plugins/curio/ui.js` (implementing `mount(el, props, host) / update(props) / destroy()`) reproducing 100% of `CurioCardBody` 200x190 scattering carousel + badges and 420x420 focused specimen view + snapshot/screenshot/link buttons reading from `card.meta` (with fallback to legacy top-level fields).
   - Provide `scripts/build_plugin_curio.sh` (or Makefile target) to compile `curio.plugin` into `<home>/.finnegan/plugins/curio.plugin`.
2. Purge Built-in Curio Coupling from Core:
   - Remove `_ "Finnegan/modules/curio"` from `app.go`, remove `"Finnegan/modules/curio"` and hardcoded `:curio` branch from `app_capture.go`, remove `modules/curio/` package, remove hardcoded `CurioCardBody.svelte` registration from `cardRegistry.ts` and `manifest.go` curio switch case.
   - Verify `go list -f '{{.Deps}}' .` contains zero `curio` packages.
3. End-to-End Closed-Loop Verification:
   - Verify unit & integration tests covering: (a) absent `curio.plugin` graceful fallback to `ThoughtCardBody`; (b) loading `curio.plugin` via `LoadExternalPlugins` / `ReloadExternalPlugins`; (c) `:curio` capture (text + image) via `CaptureModuleCard` writing `.curio.md` and round-tripping `Card.Meta` (`brand`, `price`, `platform`, `intent`, `availability`, `snapshotPath`, `screenshotPath`); (d) Wails build verification on PVE.
Reference KB: ~/.gemini/Projects/Finnegan/kb/architecture_modules.md, ~/.gemini/Projects/Finnegan/kb/module_development_guide.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (Task #175 · Stage 2 闭环验证)
- **质量验证**：
  1. **零反向耦合验证**：PVE 执行 `go list -f "{{.Deps}}" . | grep -i curio` 输出 `ZERO_CURIO_DEPS_VERIFIED`（已彻底移除 `modules/curio/` 与 `CurioCardBody.svelte`）。
  2. **独立单文件插件**：`plugins/curio/` 编译为自包含单文件 `curio.plugin`（含 `//go:embed ui.js`、`--finnegan-manifest`、`--finnegan-ui`、`capture_card` 多模态/纯文本双路由），`go test ./...`、`go test ./plugins/curio/...`、`node --test frontend/src/lib/*.test.ts`、`npm run build` 与 `wails build -tags webkit2_41` 全量通过。
  3. **macOS 原生实装**：已在 PVE 交叉编译 `darwin/arm64` 二进制并部署至 `/Users/kael/Documents/Finnegan/.finnegan/plugins/curio.plugin`。
- **交付与同步**：
  - Git Commit SHA：`d114146`（已推送至 `origin/main` 并通过 `mutagen sync flush Finnegan` 同步回本地）。
