---
id: diary_organic_upward_curl_with_irregular_patina_203
title: Add non-linear organic upward-curl 3D physics atop irregular parchment patina
status: completed
priority: medium
tags:
- frontend
- ui
- diary
session: c1672485-6e37-4151-b40f-453866902a63
---

# Add non-linear organic upward-curl 3D physics atop irregular parchment patina

## 变更概述
Add non-linear organic 3D upward-curl physics to diary parchment cards while preserving the approved irregular mottled patina (patinaPatches) and calm ivory texture (diary-parchment.jpg): asymmetric 4-corner perspective foreshortening (zero center bowtie), curved SVG cubic-Bezier desk peel shadows (.curl-peel-shadow-svg, zero linear CSS boxes), curved concave bend shading & subtle roll-memory hinge creases (.vellum-wear-svg), and curved sunlit rim catchlights (.vellum-highlight-svg).

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **Quality Verification**:
  - Ran `cd frontend && node --test src/lib/parchmentDeckle.test.ts src/lib/diaryScroll.test.ts src/lib/diaryGeo.test.ts` -> **26/26 pass, 0 fail** (4 suites, verifying asymmetric `cornerCurl` weights, 4 cubic-Bezier curved desk peel shadows, 3 lifted-corner curved concave shade/highlight/rim-glint arcs leaving the grounded corner un-curled, 2 subtle curved roll-memory hinge creases, zero bowtie mid-dip, `[5..95, 5..95]` text area protection, and unchanged irregular `patinaPatches`).
  - Ran `cd frontend && npm run check 2>&1 | grep -E "^src/lib/parchmentDeckle\.ts|^src/components/cards/DiaryCardBody\.svelte|Error:.*(parchmentDeckle\.ts|DiaryCardBody\.svelte)" || echo "ZERO diagnostics"` -> **ZERO diagnostics**.
  - Verified concrete generated SVG geometry coordinates for card `01M7Q9J257DQRT2EHFN528HTYX` via `node -e` inspection (`cornerCurl: { tl: 0.73, tr: 0.14, bl: 0.47, br: 0.99 }`, smooth non-overlapping nested highlight -> crease -> concave shade crescents and tightly tucked flat-corner shadow).
- **Delivery Trace**:
  - Updated `frontend/src/lib/parchmentDeckle.ts`, `frontend/src/lib/parchmentDeckle.test.ts`, and `frontend/src/components/cards/DiaryCardBody.svelte` locally (synced to PVE workspace via Mutagen; `diary-parchment.jpg` and irregular `patinaPatches` preserved intact).
