---
title: Thought Card Image/Screenshot Timestamp Anchoring
description: 灵感卡（CardTypeThought）按附带截图/图片三层提取时间（EXIF > 文件名 > lastModified）锚定 frontmatter
  created 时间、多图混合取最新规则、文件名保留录入时间及 OmniBar 轻提示一键切回此刻架构规范
date: '2026-12-04'
---

# Thought Card Image/Screenshot Timestamp Anchoring

**Implemented In**: `core/imgutil/timestamp.go`, `app.go`, `app_capture.go`, `frontend/src/lib/imageInput.ts`, `frontend/src/lib/imageTimestamp.ts`, `frontend/src/components/omnibar/AttachmentTray.svelte`, `frontend/src/components/OmniBar.svelte`, `frontend/src/App.svelte`  
**Task**: `thought_image_timestamp_213`

## 1. Core Rules
1. **Scope**: Applies strictly to regular Inspiration Cards (`CardTypeThought` / `type: thought`). Does NOT alter `note`, `chat_log`, `diary`, `book`, or external plugin capture modes.
2. **Three-Tier Extraction Priority (`core/imgutil/timestamp.go`)**:
   - **Tier 1 (`exif`)**: Zero-dependency binary parser for JPEG APP1 Exif TIFF IFD (`DateTimeOriginal` > `DateTimeDigitized` > `DateTime`, honoring `OffsetTime*`), PNG (`eXIf`, `tEXt`/`zTXt`/`iTXt` Creation Time & XMP), WebP RIFF `EXIF`/`XMP `, and HEIC/HEIF embedded Exif blocks. HEIC timestamps are extracted from original raw bytes before `sips`/converter preview normalization.
   - **Tier 2 (`filename`)**: Parses macOS Chinese/English screenshot names (including `\u202f` narrow no-break space before `AM`/`PM`) and common Android/WeChat/Snipaste `YYYY-MM-DD...` & `YYYYMMDD_HHMMSS` patterns in local time.
   - **Tier 3 (`file_mtime`)**: Falls back to `File.lastModified` (`ImagePayload.LastModified`).
   - **Sanity Guard**: Rejects timestamps `< 2000-01-01 UTC` or `> now + 5m`.
3. **Multi-Image Mixed Clipboard Rule**:
   - All attached images participate in `max()` comparison (`ResolveLatestImageTimestamp` / `computeEffectiveImageTime`).
   - Images without extractable metadata (e.g., fresh clipboard bitmap paste) participate as `now`, so `old screenshot + fresh clipboard paste` resolves to current time, while multiple old screenshots resolve to the latest screenshot's timestamp.
4. **Disk Filename vs Frontmatter Contract**:
   - Disk filename (`Scattering/YYYYMMDD-HHMM-<slug>.epiphany.md`) and frontmatter `updated:` ALWAYS retain actual capture time (`now`).
   - Frontmatter `created:` (local RFC3339) and `bus.EventThoughtCapturedData.CapturedAt` use the resolved image timestamp (or `now` if overridden via `useCurrentTime = true`).

## 2. OmniBar UX & Wails API
- **Wails Bindings**:
  - `ExtractImageTimestamp(img ImagePayload) ImageTimestampResult`
  - `CaptureThoughtWithOptions(text, images, sourceURL, createdAt, useCurrentTime)` (existing `CaptureThought*` bindings remain backward-compatible and auto-resolve image timestamps when `useCurrentTime == false`).
- **OmniBar Pill (`AttachmentTray.svelte`)**:
  - Shown only in regular Thought mode when `effectiveTimestampMs` is backdated by `> 60s`.
  - Displays formatted detected time with a one-click toggle (`用当前时间` / `恢复 <时间>`). Recomputes reactively on image add/remove and resets on clear/submit.
