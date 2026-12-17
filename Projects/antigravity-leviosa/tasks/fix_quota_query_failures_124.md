---
id: fix_quota_query_failures_124
title: 修复账号列表与模型列表额度查询失效问题
status: completed
priority: high
tags:
- bugfix
- quota
- model-selector
- account-manager
session: conversation://8ed3fdc7-8a93-41ed-9e51-a288c19ec814
---

# 修复账号列表与模型列表额度查询失效问题

## 任务目标与背景
排查并修复账号列表与模型列表两处额度查询同时失效的问题：

## 根因定位（CDP 与实测确认）
1. **模型列表配额弹窗退化失效 (`web/model_search.js`)**：`fetchAndRenderQuota` 在调用 `cloudCodeService.retrieveUserQuotaSummary(true)` 之前同步调用了 `freshProvider.refreshModels()`，导致 Antigravity 取消并抛出 `ConnectError: [internal] internal: context canceled`。`rawResponse` 置空后静默退化为仅含 5h 兜底的 `buildFallbackQuotaGroups`（显示 `Quota XX% left`，丢失 Weekly limit / 5h limit 且手动刷新同样失效）。
2. **账号列表额度刷新超时静默失败 (`worker/account_manager.js`)**：`sendHttpRequest` 默认超时仅 `5000ms`，而当前代理/直连下 `oauth2.googleapis.com/token`（约 `5.0~5.4s`）与 `daily-cloudcode-pa.googleapis.com/v1internal:retrieveUserQuotaSummary`（约 `5.7s`）均超过 5 秒阈值，导致 `refresh_quota` 在 `Promise.allSettled` 中静默超时失败、账号文件 `quota.updated_at` 停滞在旧缓存（`2026-12-14`）。

## 修复方案
1. `web/model_search.js`：移除 `fetchAndRenderQuota` 前置调用 `freshProvider.refreshModels()`；若 `retrieveUserQuotaSummary(true)` 仍偶发抛错则降级重试一次 `retrieveUserQuotaSummary(false)`；若已有 `source === 'native'` 缓存且本次新响应未拿到有效原生分组，不覆盖成降级 `fallback` 数据。
2. `worker/account_manager.js`：将 `sendHttpRequest` 默认 `timeoutMs` 从 `5000` 提升至 `12000`（`fetchAccountQuota` 显式传 `timeoutMs: 12000`），并在 `refresh_quota` 响应中统计 `refreshed_count` / `error_count`（向后兼容现有字段）。

## 参考知识库
- `~/.gemini/Projects/antigravity-leviosa/kb/cdp_direct_debugging.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/in_memory_token_persistence_and_account_crosstalk.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（等待用户最终验收）
- **沙盒语法与单测（由 `dev` 单次执行复用）**：
  - `node --check` 校验 `web/model_search_task_fix_quota_query_failures_124.js` 与 `worker/account_manager_task_fix_quota_query_failures_124.js` 退出码 `0`。
  - `node --test .../scratch/fix_quota_query_failures_124.test.mjs`：**9/9 passed, 0 failed, 0 skipped**（87.91ms），覆盖 `fetchQuotaSummaryWithFallback`、`resolveQuotaSummaryUpdate`（原生 Weekly+5h 缓存保护）、`account_manager` `12000ms` 超时、非 200 响应保护既有缓存及 `refresh_quota` `refreshed_count`/`error_count` 统计。
- **线上 CDP 与 TaiChi 接口实测**：
  - **模型列表配额弹窗（CDP 热加载）**：打开弹窗（`afterOpen`）及点击手动刷新（`afterManualRefresh`）均稳定返回原生双分组：`Gemini Models`（`Weekly limit 47% left`, `5h limit 68% left`）与 `Claude and GPT models`（`Weekly limit 100% left`, `5h limit 100% left`），不再退化为 `"Quota XX% left"`；`Esc` 正常关闭。
  - **账号列表实时刷新（TaiChi HTTP `action=refresh_quota&nocache=1`）**：返回 `success: true`, `refreshed_count: 4`, `error_count: 0`, `errors: []`，4 个归档账号全部实时更新至 `2026-12-17T02:06:34Z`。
- **运行目录交付路径**：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.js`（已备份 `model_search.bak.js`）、`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/worker/account_manager.js`（已备份 `account_manager.bak.js`；待用户验收后同步推送至 Git 仓库）。

## 交付与同步流向记录
- **同步文件**：`web/model_search.js`（SHA-256 `95738ac40200f97d4d39b7768e2aff345d67151f8b6df1bffd04254a23ba0891`）、`worker/model_search_prefs_api.js`（SHA-256 `073fe875fa7f86c6315c9d44ecc0ac983166f397aa43d497cbaba6118d965046`）、`worker/account_manager.js`（SHA-256 `70e68bea243cffc0c1cefad389c5d0fd9c3936a2fa258735a40ecb9ed6945b0c`），仓库原有 3 个未提交修改文件（`web/file_editor.js`、`worker/antigravity_file_api.js`、`worker/antigravity_kitty_api.js`）原样保留未动。
- **Commit SHA**：**`731203d`**（`fix(quota,model-search): persist prefs on disk and fix model/account quota queries (#101, #124)`，`3 files changed, 467 insertions(+), 34 deletions(-)`）
- **推送目标**：`origin/main`（`https://github.com/catclever/antigravity-leviosa.git`，`1fcc74c..731203d main -> main`）
