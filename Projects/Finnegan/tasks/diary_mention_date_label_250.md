---
id: diary_mention_date_label_250
title: '@ 引用日记卡片改为展示日期（YYYY-MM-DD）而非第一句话'
status: completed
priority: low
tags:
- diary
- mention
- ux
session: conversation://b5d475e3-3884-4f4f-b140-5476a50a4c25
---

# @ 引用日记卡片改为展示日期（YYYY-MM-DD）而非第一句话

## 任务目标与背景
将 `@` 引用日记卡片时插入的正文标签与 `threads[].title` 由“第一句话”改为日期 `YYYY-MM-DD`（候选搜索下拉框仍保留事件片段与类型图标便于按内容查找）：
- `frontend/src/lib/cardTitle.ts`：新增 `getCardMentionLabel(c)`（`diary` 优先返回本地日历日 `YYYY-MM-DD`，其余卡片保持 `getCardDisplayTitle`）；补齐 `cardTitle.test.ts` 单测；
- `frontend/src/components/OmniBar.svelte`：`selectAtCard` 使用 `getCardMentionLabel(candidate)`；
- `app_capture.go`：`ExtractThreadRefs` 的 `@token` 兜底匹配支持 `diary` 的本地日期 `YYYY-MM-DD`，确保普通灵感卡等未传 `meta.threads` 的场景也能正确解析 `@2026-12-12`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与功能验证（PVE 远端实测）**：
  - `go test -v -count=1 -run "TestMergeExplicitThreads_CaptureDiaryAndDedupe|TestCaptureDiary" .`：**7 / 7 passed**（1.425s）。
  - `cd /root/Projects/Finnegan/frontend && npm test`：**412 / 412 passed, 0 failed**（113 suites，含新增 `getCardMentionLabel` 单测）。
  - `cd /root/Projects/Finnegan/frontend && npm run build`（`vite build`）：构建成功（144 modules transformed，`dist/assets/index.8b8275ba.js` / `dist/assets/index.6520a7d3.css`，耗时 2.15s）。
- **交付与环境流向**：
  - PVE `/root/Projects/Finnegan` 与 Mac `/Users/kael/Projects/Finnegan` 已双向同步（尚未重新打包 `/Applications/Finnegan.app`）。

- **macOS 本地打包与安装**：
  - 执行 `./scripts/build_finnegan.sh --all --install`（耗时 15s，退出码 0）：主程序 `Finnegan.app`（20M）与 `curio.plugin` / `agora.plugin` 已通过 `"Finnegan Self-Signed"` 签名校验并安装至 `/Applications/Finnegan.app`。

- **历史引用数据更新**：已将唯一引用旧日记的卡片 `20261217-0735-01MB0F6FHT7F6S1NFEA33JM9HQ.diary.md`（目标 `01MB0EPAVP0SAH4HCYCBNEHJS1`）中的 `threads[].title` 与正文 `@早上出门的时候` 同步更新为 `2026-10-09` / `@2026-10-09`。
