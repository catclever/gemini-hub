---
id: host_freeze_frontend_ui_sandbox_and_omnibar_174
title: 'Host Freeze v1.0 Frontend: ExternalCardHost Sandbox, Dynamic :Prefix OmniBar
  & Hot-Reload Hydration'
status: completed
priority: high
tags:
- architecture
- plugin
- frontend
session: conversation://f02d8867-c211-4b1b-9cc3-b201d0775800
---

# Host Freeze v1.0 Frontend: ExternalCardHost Sandbox, Dynamic :Prefix OmniBar & Hot-Reload Hydration

## 任务目标与背景
Implement Host Freeze v1.0 Frontend extensions for framework-agnostic external plugin UI and zero-hardcode OmniBar :prefix card capture:
1. Canonical Types & Wails Bindings (`frontend/src/types/card.ts`, `frontend/wailsjs/go/main/App.js`, `App.d.ts`):
   - Add `meta?: Record<string, any>` to `CosmicCard`.
   - Extend `CardTypeSpec` and `CardTypeDefinition` with `name`, `description`, `icon`, `prefix`, `submitLabel`, `badgeColor`, `selectable`, `shellStyle`, `moduleName`.
   - Expose `CaptureModuleCard` and `ReloadExternalPlugins` in Wails JS/TS bindings.
2. Framework-Agnostic `ExternalCardHost.svelte` & Dynamic Card Registry (`frontend/src/components/cards/ExternalCardHost.svelte`, `cardRegistry.ts`, `UICard.svelte`):
   - Create `ExternalCardHost.svelte` supporting both `{ mount(container, props, host), update(props), destroy() }` ESM plugin bundles and Custom Elements (`customElementTag`), passing standard `host` helpers (`openURL`, `emitTagClick`, `executeAction`, `resolveAssetUrl`).
   - Update `loadExternalPluginCardComponents` in `cardRegistry.ts` to support cache-busted reload (`?t=<ts>`), wrap external ESM bundles with `ExternalCardHost`, and sync `CardTypeDefinition` metadata (`prefix`, `icon`, `name`, `submitLabel`, `selectable`) directly from `ModuleManifest.cardTypes`.
   - Support optional `shellStyle` from `CardTypeDefinition` on `UICard.svelte`.
3. Generic `:prefix` Routing in OmniBar & Live Reload (`OmniBar.svelte`, `TopActionBanner.svelte`, `App.svelte`):
   - Generalize hardcoded `isCurioFormat` / `curio-badge` into dynamic lookup against registered module `CardTypeDefinition`s (`activeModuleCardType`), rendering its `icon`, `name`, `submitLabel`, and `badgeColor` in `TopActionBanner.svelte` and routing `Cmd+Enter` submission to `CaptureModuleCard(type, content, images, {})`.
   - Listen to `"modules:reloaded"` Wails event in `App.svelte` to re-fetch `GetModuleManifests()`, re-fetch `GetRegisteredCommands()`, re-hydrate `promotionRegistry`, and hot-reload external card UI components without restarting Finnegan.app.
Reference KB: ~/.gemini/Projects/Finnegan/kb/architecture_modules.md, ~/.gemini/Projects/Finnegan/kb/frontend_architecture_and_extensions.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (Task #174)
- **质量验证**：PVE 端已完成 `ExternalCardHost.svelte` 跨框架挂载沙箱（支持 `{ mount, update, destroy }` 与 Web Components 并注入 `host` 助手）、`cardRegistry.ts` 动态注册与缓存破除热卸载回退、`cardType.ts` / `OmniBar.svelte` / `TopActionBanner.svelte` 的零硬编码 `:前缀` 动态录入路由，以及 `App.svelte` 对 `modules:reloaded` 的无感热刷新，`node --test` 与 `npm run build` 及 `go test ./...` 全量通过。
- **交付与同步**：已通过 `mutagen sync flush Finnegan` 同步回本地工作区。
