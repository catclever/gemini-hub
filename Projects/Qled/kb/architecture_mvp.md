---
title: Qled MVP Architecture Specification
description: Qled (Quick Look Editor) is a macOS background agent (`LSUIElement =
  YES`) providing a 0ms-wakeup floating HUD editor for `.md` and `.json` files triggered
  via `qled://` links or explicit file-open events, with open-time dual-mode (`pinned`
  default / `transient`) and conservative close.
date: '2026-12-31'
---

# Qled MVP Architecture Specification

## 1. Overview
Qled (Quick Look Editor) is a macOS background agent (`LSUIElement = YES`) providing a 0ms-wakeup floating HUD editor for `.md` and `.json` files triggered via `qled://` links or explicit file-open events.

## 2. Core Modules

### Module A: Native HUD Shell & URL/File Router (Swift + AppKit)
- **Process Lifecycle**: Agent app (`LSUIElement = true`), no Dock icon, excluded from `Cmd+Tab`.
- **Window (`QledPanel: NSPanel`)**:
  - Style mask: `[.nonactivatingPanel, .titled, .fullSizeContentView, .closable, .resizable]`
  - Behavior: `collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary, .transient]`
  - Level: `.floating` / `.statusBar`
  - Key handling: Overrides `canBecomeKey { true }` so keyboard input works immediately without switching Spaces or stealing full-screen focus.
  - Presentation: Calls `orderFrontRegardless()` before `makeKeyAndOrderFront(nil)` and `NSApp.activate(ignoringOtherApps: true)` for reliable mounting over full-screen Spaces.
  - Visuals: `NSVisualEffectView` (`.hudWindow` / `.popover`, `.behindWindow`) with hidden titlebar buttons and rounded corners.
- **Trigger & Routing**:
  - Custom URL Scheme: `qled://open?path=/abs/path/to/file.md&line=10&mode=pinned|transient` (registered via `CFBundleURLTypes`). Also accepts `qled:///abs/path?mode=...` and `file:///abs/path?mode=...`.
  - CLI Flags: `--mode <pinned|transient>` / `--mode=<pinned|transient>` (unknown values warn and fall back to `pinned`).
  - Document Types: `.md`, `.markdown`, `.json` (registered via `CFBundleDocumentTypes` with role `Editor`, allowing `open -a Qled <file>` without hijacking Finder defaults unless user chooses).
- **Dual-Mode Window & Dismiss Lifecycle (Open-Time Only, No Runtime UI Toggle)**:
  - **Default Mode A (`QledWindowMode.pinned`)**: Stays visible across Space switches and focus loss. On `windowDidResignKey`, calls `requestSilentSave()` (zero-touch read-only guard: writes only when buffer is dirty or creating a new non-empty file). If `.json` syntax is invalid on blur, shows inline error banner and passive red border (`flashErrorBorder(stealFocus: false)`) without shaking or stealing focus back.
  - **Transient Mode B (`QledWindowMode.transient`)**: Original Quick Look HUD behavior; `windowDidResignKey` runs `requestSaveAndClose(reason: "blur")` and closes on valid content (blocks & refocuses on invalid JSON).
  - **Conservative Explicit Close**: No global Carbon `Esc` hotkey is registered (avoiding Vim/IDE/terminal interference). Explicit dismiss is handled by focused `Esc`, `Cmd+W`, or error-banner force-close button; `dismissPanel(restorePreviousApp:)` restores `previousApp` only when `NSApp.isActive` using `activate(options: [])`.
  - For valid content on explicit close: performs atomic file write (`Data.write(to:options:.atomic)`) only when dirty or creating a new non-empty file, and calls `panel.orderOut(nil)`.

### Module B: Pre-warmed WebView & Native-JS Bridge (`WKWebView`)
- **Pre-warming**: `WKWebView` is instantiated on app launch inside the hidden `NSPanel`, with `drawsBackground = false` (`_drawsBackground = false`) so the native vibrancy background is visible.
- **Bridge Protocol**:
  - **Swift -> JS**: `window.QledBridge.loadFile({ path, content, fileType, line })`, `window.QledBridge.requestSaveAndClose({ reason })`, and `window.QledBridge.saveSilent()`.
  - **JS -> Swift**: `webkit.messageHandlers.qled.postMessage({ action: "saveAndClose" | "saveOnly" | "validationFailed" | "forceClose" | "dirtyStateChanged" | "toggleCheck" | "openURL" | "copyText" | "revealInFinder", payload: ... })`.

### Module C: Dual-Mode Editor Core (CodeMirror 6 Bundle)
- **Single-File Pre-bundled HTML/JS**: Built via Vite/esbuild into a self-contained static asset loaded locally by `WKWebView` for `< 5ms` rendering.
- **Markdown Mode (`.md`) — Typora-style Cursor-Aware Live Preview**:
  - Underlying state is pure text (zero format conversion on save).
  - **Inactive Lines (Reading State)**: CodeMirror 6 `ViewPlugin` / `StateField` decorations hide raw Markdown syntax tokens (`# `, `**`, `*`, `` ` ``, `- [ ]`) and apply rich Typora-like typography classes (headings, bold/italic, inline code pills, blockquotes, horizontal rules, clickable checkboxes `- [ ]` / `- [x]`).
  - **Active Cursor Line (Editing State)**: Lines overlapping with the current cursor/selection reveal their raw Markdown markers immediately for seamless plain-text editing.
- **JSON Mode (`.json`) — Pretty Print & Guarded Save**:
  - Syntax highlighting + code folding (`foldGutter`) + JSON linter.
  - Optional one-key or automatic Pretty Print for minified JSON view, plus `JSON.parse` validation check before `Esc` / blur save.
