---
id: remove_theme_session_storage_cache_112
title: 移除 fetchThemeColor 中的 sessionStorage 跨刷新缓存
status: completed
priority: medium
tags:
- bugfix
- theme-sync
- cache
session: conversation://7aa67282-3009-4c74-aacc-0823a93cf029
---

## 改动背景
`web/api.js` 原先在 `fetchThemeColor()` 中使用 `sessionStorage['leviosa_theme_color_cache_v1']` 做跨页面刷新持久化缓存（命中 30 分钟 / miss 5 分钟），导致重启 9216（TaiChi）并执行 `Cmd+R` 刷新 Antigravity 页面后仍短路返回旧值。

## 实现内容
- 从 `/Users/kael/Projects/antigravity-leviosa/web/api.js` 与 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/api.js` 移除 `THEME_SESSION_CACHE_KEY`、`SESSION_HIT_TTL_MS`、`SESSION_MISS_TTL_MS`、`readSessionThemeCache`、`writeSessionThemeEntry` 及 `fetchThemeColor()` 中的 `sessionStorage` 读写逻辑。
- 保留 `L2_CACHE`（1 小时内存缓存）与 `IN_FLIGHT_THEME`（并发请求去重），使页面运行期内零重复请求且 `Cmd+R` 刷新即可重新向 9216 拉取最新主题色。

## 验证结论
1. **质量验证**：
   - `diff -u /Users/kael/Projects/antigravity-leviosa/web/api.js /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/api.js` 返回 0（两份副本一致）。
   - `node --check` 校验两个工作区的 `web/api.js` 均无语法错误。
   - `node --input-type=module` 冒烟测试（mock `sessionStorage` 与 `fetch`）：并发两次 + 串行一次调用 `fetchThemeColor('zoetrope')` 均返回 `#9e381e`，`calls: 1`、`sessionReads: 0`、`sessionWrites: 0`。
2. **交付状态**：
   - 已同步更新 Git 仓库工作区与 TaiChi 运行目录 `web/api.js`（本地未提交 Git，待后续统一发布）。

- Git Commit & Push: `e6552a8` (`fix(theme): remove sessionStorage cache to reload theme colors on refresh (#112)`), pushed to `origin main` (`167a4fe..e6552a8`).
