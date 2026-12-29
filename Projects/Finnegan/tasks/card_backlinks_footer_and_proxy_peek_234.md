---
id: card_backlinks_footer_and_proxy_peek_234
title: 聚焦卡片反向提及注脚（Backlinks）与右上角附属卡溯源
status: completed
priority: low
tags:
- diary
- mention
- backlinks
- frontend
session: conversation://b5d475e3-3884-4f4f-b140-5476a50a4c25
---

# 聚焦卡片反向提及注脚（Backlinks）与右上角附属卡溯源

## 任务目标与背景
在 `card_mention_event_recall_and_proxy_preview` 落地后的反向溯源增强：当用户在聚焦态阅读某篇旧日记（或任意卡片）时，在底部展示极克制的反向提及注脚，点击后统一在右上角 `VirtualCardProxy` 呼出提及过它的卡片。

### 核心要点
1. **纯内存动态派生（不修改历史 Markdown 文件）**：
   - 新增纯工具函数（置于 `frontend/src/lib/`），基于已加载的全量卡片池（`allCards` + `localVaultPool` / `vaultCards`）反查 `threads` 中包含当前卡片 `id` 的卡片列表，按时间倒序去重。
2. **克制注脚呈现与统一附属卡交互**：
   - 在 [`DiaryCardBody.svelte`](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/DiaryCardBody.svelte) 的 `.diary-chapter` 底部（以及按需扩展至通用聚焦卡片）渲染轻量注脚（例如 `↳ 被提及：12.17 手记 · ...`）。
   - 点击任一反向提及条目，直接复用聚焦态 `mentionClick` 通道在右上角 [`VirtualCardProxy.svelte`](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/VirtualCardProxy.svelte) 呼出对应卡片（单击置顶 / 双击切换为主聚焦卡）。
3. **前置依赖**：依赖 `card_mention_event_recall_and_proxy_preview` 完成右上角 `VirtualCardProxy` 的全仓库 `activeMentionCardId` 通道。

参考 KB：`~/.gemini/Projects/Finnegan/kb/frontend_architecture_and_extensions.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与功能验证（PVE 远端实测）**：
  - `cd /root/Projects/Finnegan/frontend && npm test`：**410 / 410 passed, 0 failed**（112 suites，含新增 `cardBacklinks.test.ts`）。
  - `cd /root/Projects/Finnegan/frontend && npm run build`（`vite build`）：构建成功（144 modules transformed，`dist/assets/index.490c09d5.js` / `dist/assets/index.6520a7d3.css`，耗时 2.03s，本次新增及修改组件 0 warnings / 0 errors）。
- **macOS 本地打包与安装**：
  - 执行 `./scripts/build_finnegan.sh --all --install`（耗时 18s，退出码 0）：主程序 `Finnegan.app`（20M）与 `curio.plugin` / `agora.plugin` 已通过 `"Finnegan Self-Signed"` 签名校验并安装至 `/Applications/Finnegan.app`。
