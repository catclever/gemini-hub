---
id: ambient_rhythm_prebrew_initial_stage_209
title: 实现初始卡片呼吸节律（重开+4小时阈值）、后台预酿活水回响与首屏配方
status: completed
priority: high
tags:
- feature
- backend
- frontend
- ambient
- lifecycle
session: conversation://d594a928-dd5c-4138-af8b-7ba9463e18c1
---

# 实现初始卡片呼吸节律（重开+4小时阈值）、后台预酿活水回响与首屏配方

## 任务目标与背景
实现初始卡片呼吸节律（仅重开且间隔>=4小时换幕，软件常驻期间保持稳定不变）、后台静默预酿活水回响（写入 .finnegan/ambient_stage.json，0ms 上台且与原生收集/展开原评无缝兼容）、以及首屏配方（种子母卡 + 近期锚点 + 历史漫游，少卡中心聚拢与断更相对前景托底）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **Quality Verification**:
  - `GOCACHE=/tmp/gocache go test -v ./core/ambient/...`: **6/6 PASS**（耗时 `0.438s`，覆盖 4h 冷却期内保活、满 4h 切幕与 0ms 消耗 `NextBrew`、新写卡前置/删卡清理/已收集不复活、0 卡与单卡边界、后台静默预酿截留与用户手动命令抢占让位、零耦合模块发现轮转、`ambient:` 显式 `false`/`0` 配置解析）。
  - `GOCACHE=/tmp/gocache go test ./core/config/... ./core/module/... .`: **PASS**（主包 `Finnegan` `3.264s` 全通过）。
  - `GOCACHE=/tmp/gocache go list -f '{{.Deps}}' ./core/ambient | grep "Finnegan/modules"`: **ZERO_MODULE_COUPLING**（0 反向模块依赖）。
  - `cd frontend && node --test src/lib/*.test.ts`: **324/324 pass, 0 fail**（90 个 suite，含新增 `ambientStage.test.ts` 4 项用例：同 `epochId` 坐标 100% 确定性复原、少卡 `<= 4` 中心聚拢、断更相对前景托底及切屏聚焦锁定、`echoOf` 已收集子卡层叠不占独立卡位）。
  - `cd frontend && ./node_modules/.bin/svelte-check --tsconfig ./tsconfig.json --output machine`: 新增/修改的 `App.svelte`、`stageCoords.ts`、`types/card.ts`、`ambientStage.test.ts` **0 新增错误/警告**（`ambientStage.ts`/`cardCapture.ts`/`gravityFallback.ts` 仅含 `node --test` 所需的既定 `.ts` 后缀导入提示）。
- **Delivery Trace**:
  - 新增 `core/ambient/{types,store,engine,manager}.go`、`core/ambient/ambient_test.go`、`app_ambient.go`、`frontend/src/lib/ambientStage.ts`、`frontend/src/lib/ambientStage.test.ts`；
  - 更新 `app.go`、`app_events.go`、`app_search_cmd.go`、`finnegan.example.yml`、`frontend/wailsjs/go/main/App.{js,d.ts}`、`frontend/src/types/card.ts`、`frontend/src/lib/{stageCoords,gravityFallback,cardCapture}.ts`、`frontend/src/App.svelte`（通过 Mutagen 自动同步至 PVE；按 `IRON_RULES.md` 未在 Mac 本地执行 `wails build`）。
