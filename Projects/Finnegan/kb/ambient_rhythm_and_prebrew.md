---
title: 初始卡片呼吸节律、稳定性锁与后台预酿活水回响架构
description: 初始卡片呼吸节律（重开+4h阈值）、后台静默预酿活水回响(.finnegan/ambient_stage.json)、首屏配方与少卡/断更前景托底架构规范
date: '2026-11-26'
---

# 初始卡片呼吸节律、稳定性锁与后台预酿活水回响架构 (`core/ambient` & `ambientStage.ts`)

## 1. 核心双条件呼吸节律
1. **条件一：仅「重新打开 Finnegan」才触发评估**（前端 `onMount` 调用 `GetInitialStagePlan()`）：
   - 软件常驻打开期间**绝不换幕**：`ambientStageCap` 锁定未向下滚动时（`$scrollExpansion <= 0.05`）的舞台容量，防止 `metabolicInterval`（45s）自发补卡；`evaluateCardsOnWindowFocus` 对 `isAmbientEcho === true` 的活水回响免除自动退火蒸发，且对本地卡严格遵守 `ambientBaselineZ` 不因切屏而下沉。
2. **条件二：距离上次换幕超过时间阈值（`cooldown_hours`，默认 `4.0` 小时）才切入新幕**：
   - `< 4h` 重开：保持同一 `CurrentEpoch`（同一母卡、同一本地阵型、同一批未收集回响，前端通过 `epochId` 派生 Mulberry32 PRNG 确保坐标 100% 复原），同时自动过滤已删除/已收集/已移除卡片，并将新写入的本地卡片前置保留。
   - `>= 4h` 重开：若存在有效 `NextBrew` 缓存则 **0ms 即刻上台** 并注入 `CardManager`（支持原生收集转正与 `💬` 展开原评），按「1 张种子母卡 + `recent_anchor_count` 张近期锚点 + 历史加权漫游卡」编排单屏舒适阵型（总计不超过 6 张），并异步预约下一轮后台预酿。
   - **0 卡独立**：当无可用非 `note` 本地卡时直接返回空计划，不触碰零卡破冰引导逻辑。

## 2. 后台静默预酿与微内核解耦 (`core/ambient/manager.go` & `app_ambient.go`)
- **持久化隔离**：状态原子写入 `<home>/.finnegan/ambient_stage.json`（`CurrentEpoch`、`NextBrew`、`RecentSeedIDs`、`LastModuleUsed`），绝不写入 `Scattering/` 或 `Weaving/`。
- **零反向耦合发现**：`DiscoverEchoCommands` 仅通过 `module.BuildModuleManifest`（`BeaconType != "" && != "none"`）与 `module.CommandProvider`（含 `ParamTypeCard` 且校对 `RequireKeywords`）发现并轮换已启用模块（如 `agora` / `bugu` / `atproto` 及未来插件）。
- **静默拦截与手动让位**：`app_events.go` 的 `onBabelCardSpawned` 与 `handleSessionCompleted` 优先经过 `TryCaptureBrewCard` / `TryCaptureBrewComplete`，将预酿回响静默截留进 `NextBrew` 而**不向当前开启的前端发射弹窗/光束信号**；一旦用户在 `ExecuteModuleCommand` 手动触发同卡片命令，立即 `CancelBrewIfMatching` 让位。

## 3. 前端少卡居中与相对前景托底 (`frontend/src/lib/ambientStage.ts`)
- **少卡清晰聚拢**：当首屏初始卡总数 `<= 4` 时，`calculateSpatialPlacement` 启用 `compactCenter`（`x ∈ [-340, 340]`，`dist <= 380px`），避免少卡用户唯一的几张卡片落入外圈边缘模糊区。
- **断更相对前景托底**：`applyRelativeForegroundBuoyancy` 将种子母卡适度托至近景（`z ∈ [12, 20]`），且当最浅本地卡仍深于 `z = 28`（如隔周重开）时整体前移 `minZ - 14`，保留新旧卡片相对景深对比的同时避免满屏缩水蒙尘。
- **配置入口**：支持在 `<home>/.finnegan/config.yml` 或 `finnegan.yml` 中配置 `ambient:`（`enabled`, `cooldown_hours`, `stage_card_count`, `recent_anchor_count`, `max_echoes`, `prebrew_delay_seconds`, `preferred_modules`）。
