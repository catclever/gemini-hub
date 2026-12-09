---
id: diary_location_ux_refinements_and_wind_tiers_188
title: Refine location dropdown scope icons, list cap, minimalist edit popover, and
  5-tier wind scale
status: completed
priority: high
tags:
- diary
- geo
- ux
- weather
session: c1672485-6e37-4151-b40f-453866902a63
---

## 改动摘要
1. **双图标搜索作用域切换与初始/重定位同时呈现附近据点+定位信息**：
   - `modules/geo/module.go` (`resolve_context`)：新增 `probeOnly` 模式用于初始化后台无感探测当前定位与周边地标（不覆盖默认选中的上次据点），并在无精确地标时由粗粒度定位名称/区县自动补充 `landmarks` 候选；离线时优雅保留 `lastUsed` 附近据点列表。
   - `frontend/src/lib/diaryGeo.ts` (`resolveDiaryGeoContext`)：新增 `probeOnly` 参数透传。
   - `frontend/src/components/omnibar/DiarySpatiotemporalBar.svelte`：顶部搜索栏右侧拆分为两个纯图标作用域按钮（「搜索已有据点」书签图标与「搜索新位置」放大镜图标），在据点模式下有匹配据点时不展示外部结果、无匹配时自动回退外部搜索，同时支持随时点击新位置图标强制检索新地点；初始化与左下角「重新获取当前定位」图标按钮后均可同时查看附近据点与当前定位位置。
2. **精简列表滚动上限与图标区分（无多余引导文案 & 可不命名回退）**：
   - 取消列表内分段标题与「搜索结果 · 点击切换并命名」提示文字，统一为单列表（`max-height: 196px`，最多约显示 5 项，超出可滚轮顺滑上下滚动且 `overscroll-behavior: contain`）。
   - 用前置书签图标区分已有据点（左键直接选中），用定位针图标区分定位位置（点击立即应用定位，弹出可跳过命名框：点「不命名」/ `Esc` / 外部点击即直接以原始定位生效，不强制建据点）。
3. **极简据点编辑弹窗**：
   - 取消 `✏️ 编辑据点 (...)` 标题栏与 `原始位置：` 前缀，仅保留第一行可编辑据点名称输入框、第二行原始位置文本及右侧两个纯图标按钮（「搜索新位置」放大镜与「用当前位置」准星）以及底部删除/取消/保存操作区。
4. **降低风速阈值并细分 5 档风力表现**：
   - `modules/geo/weather.go` & `frontend/src/lib/diaryGeo.ts` & `frontend/src/components/cards/TimeWeatherEmblem.svelte`：晴/多云晴空风速分级下探为 5 档（`>=12 km/h` 微风、`>=19` 清风、`>=27` 劲风、`>=36` 大风、`>=48` 狂风），`TimeWeatherEmblem` 根据 `windTier` 绘制 1~3 条递进风带纹样并从 `10 km/h` 起在 tooltip 展示风速。

## 验证结论
- `GOCACHE=/tmp/finnegan-gocache go vet ./modules/geo/... ./modules/diary/...`: Exit 0。
- `GOCACHE=/tmp/finnegan-gocache go test -count=1 -v ./modules/geo/... ./modules/diary/...`: `Finnegan/modules/geo` 13/13 PASS（含 `TestMapWMOCodeToCondition_WindPriority` 7 组 5 档风速用例），`Finnegan/modules/diary` 4/4 PASS。
- `cd frontend && node --test src/lib/diaryGeo.test.ts src/lib/diaryScroll.test.ts src/lib/stageDecay.test.ts`: 23/23 PASS（含 5 档风速测试）。
- `cd frontend && npm run check`: 修改文件 `DiarySpatiotemporalBar.svelte`、`TimeWeatherEmblem.svelte`、`diaryGeo.ts` 均 0 errors、0 warnings、0 hints。
