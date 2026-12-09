---
id: diary_clock_sync_and_proxy_proof_geo_181
title: 修复日记时空栏时钟滞后与代理节点污染定位（駱克道/香港天气）
status: completed
priority: high
tags:
- diary
- geo
- proxy
- clock
- bugfix
session: c1672485-6e37-4151-b40f-453866902a63
---

## 变更摘要
1. **防代理污染定位链 (`modules/geo/locate.go`, `locate_darwin.go`, `module.go`)**:
   - `locate_darwin.go` 在 `kCLAuthorizationStatusNotDetermined` 时给予 12s 系统定位弹窗等待窗，已授权/已拒绝仍快速收敛。
   - `locate.go` 新增绕过代理环境变量的 `directHTTPClient` (`Transport{Proxy: nil}`)，先经由 `.cn` / 国内直连探针（`4.ipw.cn` → `whois.pconline.com.cn` → `r.inews.qq.com/api/ip2city`）提取真实物理公网 IPv4，再优先调用美团区县级定位接口 `apimobile.meituan.com/locate/v2/ip/loc?rgeo=true`（自动做 `GCJ-02 → WGS-84` 纠偏），以及将真实 IP 显式拼入 URL 路径的 GeoIP 兜底，杜绝查到香港/海外代理节点。
   - `module.go` 拆分 `buildResolvedLocation` 并传递 `isPrecise` 标志：仅精准坐标才执行 `zoom=18` 街道逆地理编码；粗粒度 IP 坐标直接保留“城市·区县”名称并清空随机街道地标，防止城市几何中心被硬套成“駱克道”等随机路名。
2. **时钟实时同步与前端重新定位 (`DiarySpatiotemporalBar.svelte`, `OmniBar.svelte`)**:
   - 进入 `:diary` 模式、组件 `onMount` 以及封存手账后均重置 `diaryTime = new Date()`，并在未手动调时期间每 5 秒同步系统当前分钟/小时；使用 `‹/›` 翻页或时空穿梭后自动锁定所选时刻，时空穿梭面板新增「此刻」一键恢复实时时钟。
   - `onMount` 自动检测并清理残留 `geoip_*` 代理脏定位缓存，位置下拉面板新增「🔄 重新获取当前位置」按钮。

## 验证结论
- `GOCACHE=/tmp/finnegan-gocache go vet . ./modules/geo/... ./modules/diary/...` → 退出码 0，无警告。
- `GOCACHE=/tmp/finnegan-gocache go test -count=1 -v ./modules/geo/... ./modules/diary/...` → `Finnegan/modules/geo` 8/8 PASS（含新增 `TestFormatDistrictCityName`、`TestExtractPConlineIP`、`TestCoarseIPSkipsRandomStreetFabrication`），`Finnegan/modules/diary` 4/4 PASS。
- `cd /Users/kael/Projects/Finnegan/frontend && node --test src/lib/diaryGeo.test.ts src/lib/diaryScroll.test.ts` → 14/14 PASS，0 fail，0 skipped。
- `cd /Users/kael/Projects/Finnegan/frontend && npm run check` → `DiarySpatiotemporalBar.svelte`、`TimeWeatherEmblem.svelte`、`diaryGeo.ts` 零报错零警告；`OmniBar.svelte` 零报错。
- 遵守 IRON_RULES PVE-Native 规范，未在 Mac 本地执行 `wails build` 或启动 `wails dev`。
