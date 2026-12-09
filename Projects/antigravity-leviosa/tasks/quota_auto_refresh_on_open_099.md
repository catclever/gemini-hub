---
id: quota_auto_refresh_on_open_099
title: 打开配额面板时自动触发一次实时刷新
status: completed
priority: low
tags:
- ui
- model-selector
- quota
session: conversation://8ed3fdc7-8a93-41ed-9e51-a288c19ec814
---

# 打开配额面板时自动触发一次实时刷新

## 变更概述
修改 `openQuotaPanel(triggerEl)`（`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.js` L3297-3301），在打开模型配额弹窗时采用 stale-while-revalidate 策略：若已有缓存则先秒渲染并对齐位置，同时始终自动触发一次 `fetchAndRenderQuota({ forceRefresh: true })` 拉取最新配额。

## 验证结论
- **语法检查**：`node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.js` 退出码 `0`。
- **线上 CDP 无刷热加载实测**：首次打开 `firstOpenLoadingImmediate: "true"` → `firstOpenDoneLoading: "false"`（`4` 行）；关闭后 1 秒内再次打开，`secondOpenCachedRowsImmediate: 4`（先秒显缓存无闪烁）同时 `secondOpenLoadingImmediate: "true"` → `secondOpenDoneLoading: "false"`（自动强制刷新），`Esc` 正常关闭。
- **交付路径**：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.js`（待用户确认是否同步推送至 `/Users/kael/Projects/antigravity-leviosa`）。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 交付与同步流向记录
- **同步文件**：仅同步 `/Users/kael/Projects/antigravity-leviosa/web/model_search.js`（SHA-256 `f090a475199a8c4be467a38fc1c3e01fda732b75224d6801303511b54df0640d`，与 TaiChi 运行目录一致），原有 4 个未提交改动文件保持未动。
- **Commit SHA**：**`c6a78eb`**（`feat(model-search): auto-refresh quota when opening quota panel (#099)`，`1 file changed, 3 insertions(+), 3 deletions(-)`）
- **推送目标**：`origin/main`（`https://github.com/catclever/antigravity-leviosa.git`，`3e4ee13..c6a78eb main -> main`）
