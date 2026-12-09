---
id: diary_location_dropdown_viewport_clamp_and_time_input_210
title: Fix diary location dropdown clipping search input and add direct time input
status: completed
priority: high
tags:
- frontend
- ui
- diary
- bugfix
session: c1672485-6e37-4151-b40f-453866902a63
---

# Fix diary location dropdown clipping search input and add direct time input

## 变更概述
Fix two DiarySpatiotemporalBar UX bugs: (1) Viewport-aware popover placement (opening downward over WritingPaper when spaceBelow >= 240 or >= spaceAbove, falling back upward near bottom edge) with clamped max-height and flex-shrink: 0 search bar + flex: 1 min-height: 0 scrollable list so long location results never push the search input off-screen; (2) Direct clickable time button opening a Date + flexible 24h HH:MM text input popover (auto-focused/selected, supporting standard/compact/Chinese-IME formats, ArrowUp/ArrowDown minute nudging, Enter/Escape stopPropagation, and exact present-time clamping).

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **Quality Verification**:
  - Ran `cd frontend && node --test src/lib/diaryGeo.test.ts src/lib/diaryScroll.test.ts src/lib/parchmentDeckle.test.ts` -> **29/29 pass, 0 fail** (5 suites, covering flexible 24h & Chinese IME time parsing, exact minute date+time clamping to present, and viewport-aware downward/upward popover placement & height clamping).
  - Ran `cd frontend && npm run check 2>&1 | grep -E "^src/lib/diaryGeo\.ts|^src/components/omnibar/DiarySpatiotemporalBar\.svelte|Error:.*(diaryGeo\.ts|DiarySpatiotemporalBar\.svelte)" || echo "ZERO diagnostics"` -> **ZERO diagnostics**.
- **Delivery Trace**:
  - Updated `frontend/src/lib/diaryGeo.ts`, `frontend/src/lib/diaryGeo.test.ts`, and `frontend/src/components/omnibar/DiarySpatiotemporalBar.svelte` locally (synced to PVE workspace via Mutagen).
