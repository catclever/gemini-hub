---
id: diary_irregular_organic_patina_no_linear_shadows_202
title: Replace linear parchment curl shadows with irregular per-card organic patina
  clouds
status: completed
priority: medium
tags:
- frontend
- ui
- diary
session: c1672485-6e37-4151-b40f-453866902a63
---

# Replace linear parchment curl shadows with irregular per-card organic patina clouds

## 变更概述
Remove rotated linear .curl-shadow divs, linear .curl-lip highlight/shadow bars, and regular 4-corner CSS radial-gradient ovals on DiaryCardBody; replace with per-card deterministic irregular organic oxidation clouds (6-7 asymmetric PatinaPatch polygons rendered through feTurbulence + feDisplacementMap + feGaussianBlur in SVG with mix-blend-mode: multiply) and soft silhouette-hugging drop-shadow on .sheet-stage-wrap.

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **Quality Verification**:
  - Ran `cd frontend && node --test src/lib/parchmentDeckle.test.ts src/lib/diaryScroll.test.ts src/lib/diaryGeo.test.ts` -> **25/25 pass, 0 fail** (4 suites, including determinism of `patinaPatches` and `noiseSeed`, 6-7 non-uniform organic oxidation patches per card, gentle top mid-edge, `[5..95, 5..95]` reading zone safety, and 2 single-path tapered hairline tears).
  - Ran `cd frontend && npm run check 2>&1 | grep -E "^src/lib/parchmentDeckle\.ts|^src/components/cards/DiaryCardBody\.svelte|Error:.*(parchmentDeckle\.ts|DiaryCardBody\.svelte)" || echo "ZERO diagnostics"` -> **ZERO diagnostics**.
- **Delivery Trace**:
  - Updated `frontend/src/lib/parchmentDeckle.ts`, `frontend/src/lib/parchmentDeckle.test.ts`, and `frontend/src/components/cards/DiaryCardBody.svelte` locally (synced to PVE workspace via Mutagen; `diary-parchment.jpg` preserved intact).
