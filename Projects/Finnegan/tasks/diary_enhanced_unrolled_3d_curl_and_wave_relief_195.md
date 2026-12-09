---
id: diary_enhanced_unrolled_3d_curl_and_wave_relief_195
title: 强化羊皮卷无木轴展开态的三维卷曲起伏与纸背回卷层次
status: completed
priority: medium
tags:
- diary
- ui
- parchment
- 3d
session: c1672485-6e37-4151-b40f-453866902a63
---

# 强化羊皮卷无木轴展开态的三维卷曲起伏与纸背回卷层次

## 变更概述
强化无实体卷轴羊皮纸的「卷过又展开」三维纵深质感：在 parchmentDeckle.ts 中引入与实拍波谷相位锁合的左右透视波浪收腰、上下弧形卷边拱度及平滑拐角过渡；在 DiaryCardBody.svelte 中新增纯纸质回卷衬边（.paper-curl-under）、相位匹配的 multiply/soft-light 柱面波浪光影层（.sheet-wave-multiply / .sheet-wave-highlights）、加深翘边弧形高光带（.curl-lip）及不对称翘角投影。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证**：
  - `cd frontend && node --test src/lib/parchmentDeckle.test.ts src/lib/diaryScroll.test.ts src/lib/diaryGeo.test.ts`：4 个套件共 **25/25** PASS（验证 `textureFlip` 锁定水平镜像以对齐横向波谷、左右侧边在 `y≈37%/67%` 波谷与 `y≈52%` 波脊的显著三维透视起伏差 `>=0.5%`、上下卷边微拱收腰 `>=0.6%` 及全周安全边距 `[5..95, 5..95]`）。
  - `cd frontend && npm run check`：[parchmentDeckle.ts](file:///Users/kael/Projects/Finnegan/frontend/src/lib/parchmentDeckle.ts) 与 [DiaryCardBody.svelte](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/DiaryCardBody.svelte) 均 **0 错误、0 警告**（仅命中测试文件 `parchmentDeckle.test.ts` 既有的 `.ts` 导入后缀提示）。
- **交付状态**：仅修改前端几何算法、样式层与单元测试（未本地执行 `wails build` / 未推送远端）。
