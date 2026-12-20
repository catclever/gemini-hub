---
id: quota_panel_cache_30s_137
title: model_search 额度浮层打开改走 30s 缓存
status: completed
priority: low
tags:
- risk-control
- cache
- model-search
session: conversation://0a7d62d0-1113-4047-aef5-4d60568a3dbd
---

# model_search 额度浮层打开改走 30s 缓存

## 变更概述
调整 model_search.js 配额浮层缓存策略：将 QUOTA_CACHE_TTL_MS 从 15000ms 提高到 30000ms，并将 openQuotaPanel 打开浮层时的 fetchAndRenderQuota 参数从 { forceRefresh: true } 改为 { forceRefresh: false }（手动刷新按钮与错误重试按钮仍保留 forceRefresh: true）。其余模块按用户要求保持不动。

## 验证结论
### 1. 质量验证
- 双端源码（antigravity-leviosa 与 taichi/apps/com.google.antigravity）均仅修改 2 处：`QUOTA_CACHE_TTL_MS = 30000`、`openQuotaPanel` 中 `fetchAndRenderQuota({ forceRefresh: false })`。
- `git diff web/model_search.js` 确认仅 2 行变更，手动刷新（`quotaRefreshBtnEl`）和重试按钮（`retryBtn`）均保持 `forceRefresh: true`。
- 双端 `node --check web/model_search.js` 均 exit 0，且 `cmp` 确认双端文件完全一致（`parity ok`）。

### 2. 交付痕迹
- 状态：双工作区本地已同步修改，未 commit/push（存在先前其他未提交改动）。

## 验证结论
- [x] 核心逻辑已实现并通过验证
