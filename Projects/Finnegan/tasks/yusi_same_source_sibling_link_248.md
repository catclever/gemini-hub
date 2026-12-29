---
id: yusi_same_source_sibling_link_248
title: 实现同源语丝自动关联（聚焦态互跳与舞台细银虚线姊妹连线）
status: completed
priority: low
tags:
- yusi
- frontend
- cosmic-ray
- ux
session: conversation://e86df2fd-e7e9-4b33-a667-141ea918422f
---

# 实现同源语丝自动关联（聚焦态互跳与舞台细银虚线姊妹连线）

## 变更概述
实现同篇母卡虚拟语丝的轻量化同源自动关联（零后端改动、零额外语法）：
1. frontend/src/lib/lineCard.ts 新增 getSiblingVirtualLines，筛选同 meta.sourceCardId 的其他虚拟语丝（去重、排除自身与淡出卡）。
2. frontend/src/lib/cosmicRayEngine.ts 与 CosmicRayNetwork.svelte 新增 line_sibling 类型：悬停虚拟语丝时，自动向舞台上同源的其他语丝拉出细银色虚线「同源」连线（与连向母卡的实线溯源区分）。
3. frontend/src/components/cards/LineCardBody.svelte 在 420×420 聚焦态新增「同源语丝 · N」轻列表，点击直接复用 backtrackSource 召唤并聚焦同源另一句语丝（全程不泄漏母卡私密正文）。
4. CosmicStage.svelte 为 line 卡片透传 allKnownCards，确保同源语丝即便在归档/内存池中也能相互发现。
5. lineCard.test.ts 补充 getSiblingVirtualLines 与 line_sibling 射线单元测试。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- 质量与功能验证：`cd frontend && npm run build && npm test` 退出码 `0`（Vite 生产构建 141 modules / 41 Svelte files 通过；`node --test src/lib/*.test.ts` `408 / 408 passed, 111 suites, 0 failed`，含 `getSiblingVirtualLines` 与 `line_sibling` 射线用例；顺手修复了初次编辑时 `cosmicRayEngine.ts` 的一处作用域误插入）。
- 交付范围：`lineCard.ts`、`cosmicRayEngine.ts`、`CosmicRayNetwork.svelte`、`LineCardBody.svelte`、`CosmicStage.svelte`、`lineCard.test.ts`。
