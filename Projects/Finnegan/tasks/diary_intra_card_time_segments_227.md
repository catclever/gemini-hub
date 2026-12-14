---
id: diary_intra_card_time_segments_227
title: 支持单篇日记卡内多时段记录与时空检索联动
status: in_review
priority: medium
tags:
- diary
- frontend
- backend
session: conversation://b5d475e3-3884-4f4f-b140-5476a50a4c25
---

# 支持单篇日记卡内多时段记录与时空检索联动

## 任务目标与背景
支持在单篇 `.diary.md` 日记卡片正文中记录多个时间段（模糊时段如“清晨/中午/傍晚/深夜”及精确时刻/区间如“14:30”、“18:00~19:30”，可附带地点/副标题备注），无需拆分为多篇日记，并同步支持 `:diary` 时空检索命中单卡内部时段。

核心模块与技术要点：
1. 共享正文语法约定（Go 与 TS 保持一致）：
   - 独立行方括号标记：`[中午]`、`[14:30]`、`[14:30 · 咖啡馆]`、`[18:00~19:30]`
   - 语义化二级标题：`## 中午`、`## 14:30`、`## 14:30 · 咖啡馆`（仅当 `## ` 后匹配已知时段词或时间格式时识别为时段，普通 `## 标题` 保持原样）
   - 模糊时段词映射基准小时与时间窗：凌晨(01:00-04:59, repr 03:00)、清晨/早晨/早上(05:00-08:59, repr 07:00)、上午(09:00-11:29, repr 10:00)、中午/正午(11:30-13:29, repr 12:00)、午后/下午(13:30-17:29, repr 15:00)、傍晚/黄昏(17:30-19:29, repr 18:00)、晚上/夜晚(19:30-22:29, repr 20:30)、深夜/半夜/午夜(22:30-00:59, repr 23:30)。
2. 后端 `modules/diary/`：
   - 新增卡内时段解析逻辑与模糊时段检索支持，更新 `ParseTemporalQuery` / `FilterDiaryCards`（支持 `今天 中午`、`昨天 14:30`、`2026-12-14 14:00` 等查询在主 `created_at` 未命中时，按卡片所属日历日结合卡内时段的时间窗进行匹配），并补充完整 `go test`。
3. 前端渲染与录入：
   - 新增 `frontend/src/lib/diarySegments.ts` 及单元测试 `diarySegments.test.ts`；
   - 更新 `frontend/src/components/cards/DiaryCardBody.svelte`（及遵循 IRON_RULES 抽离的轻量时段渲染/子组件）：聚焦态遇到含时段标记的日记时在 `.diary-chapter` 内呈现羊皮纸微时间轴节点（保留 `TimeWeatherEmblem` 昼夜氛围映射与 Markdown 正文）；散落态保持 204×194 紧凑预览；
   - 更新 `frontend/src/components/omnibar/WritingPaper.svelte`：在 `:diary` 模式下提供轻量化 `+ 时段` 快捷插入（此刻 `HH:MM` 及常用时段胶囊）。

参考 KB：`~/.gemini/Projects/Finnegan/kb/frontend_architecture_and_extensions.md`、`~/.gemini/Projects/Finnegan/kb/knowledge.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与功能验证（PVE 远端实测）**：
  - `go test -v ./modules/diary/...`：9 passed, 0 failed（覆盖 `[时段]`/`## 时段` 解析、`今天 中午` 模糊时段查询、卡内时段命中 `FilterDiaryCards`）。
  - `go test -v -count=1 ./... -skip TestCurioExternalPlugin_ClosedLoop`：270 passed（`core/*`、`modules/*`、`plugins/*` 全部通过；`TestCurioExternalPlugin_ClosedLoop` 因 PVE 沙盒访问 `proxy.golang.org` 502 跳过）。
  - `cd frontend && npm test`（`node --test src/lib/*.test.ts`）：365 passed, 0 failed（含 `src/lib/diarySegments.test.ts` 6/6）。
  - `cd frontend && npm run build`（`vite build`）：构建成功（132 modules transformed）；`./node_modules/.bin/svelte-check --tsconfig ./tsconfig.json` 修改及新增文件 0 errors / 0 warnings。
- **交付与环境流向**：
  - PVE `/root/Projects/Finnegan` 已落地并通过 Mutagen 双向同步至 Mac `/Users/kael/Projects/Finnegan`（未自动 `git commit` 或打包 `/Applications/Finnegan.app`，等待公主验收后按需打包提交）。

- **macOS 本地打包与安装**：
  - 执行 `./scripts/build_finnegan.sh --all --install`（耗时 48s，退出码 0）：
    - 主程序 `Finnegan.app`（`darwin/arm64` production，20M）与外部插件 `curio.plugin`、`agora.plugin`（输出至 `/Users/kael/Documents/Finnegan/.finnegan/plugins/`）全部编译通过。
    - 已使用 `"Finnegan Self-Signed"` 签名并通过 `codesign` 校验，已关闭旧进程并安装至 `/Applications/Finnegan.app`。
