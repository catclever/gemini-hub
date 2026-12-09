---
id: diary_seal_solar_term_and_ui_integration_223
title: 实现节气首个独立样式包、日轴分派宿主与手动钤印选择器
status: in_review
priority: high
tags:
- diary
- seal
- solar-term
- phase1
- frontend
session: conversation://a0d7f401-26ec-4bf2-92db-79acc60f9b58
---

## 目标
基于一期底座（`diary_seal_registry_and_meta_capture`），实现**第一个独立样式包（节气 `solar_term`）**，并将组件级注册渲染接入 `DiaryCardBody` 与 `:diary` 录入态手动钤印选择器。

## 核心需求与设计约束
1. **首个独立样式包：节气 (`frontend/src/components/cards/diarySeals/solarTerm/`)**：
   - **完全自包含**：节气专属数据（24 节气按四时分组 + 七十二候）、CSS、SVG 朱砂印章与组件均内聚于 `diarySeals/solarTerm/`，禁止写入日记核心样式或枚举。
   - **`index.ts` 注册项**：向 `diarySealRegistry` 注册 `id: 'solar_term'`、`aliases: ['节气']`、`valueMode: 'enum'`、`options`（24 节气及三候副标题）、预留 `album` 组织规则（`axis: 'cycle'`、`allSlots` 24 节气桶与 `organize()` 分组）、预留 `detect` 钩子位（注释或占位函数，二期 `#220` 接入天文/历法判定）。
   - **`SolarTermScattered.svelte`（散落态）**：保留外层羊皮卷撕边/卷曲物理壳，内部呈现极淡冷暖纸色微调、日期戳与精致朱砂方印（不塞三候长题记），印章元素上预留 `on:click|stopPropagation={() => host.openAlbum?.(...)}` 钩子（`host.openAlbum` 未传入时不阻止常规展开）。
   - **`SolarTermChapter.svelte`（日轴单章）**：嵌入在当日流中作为单篇章节，保留 `host.openEditor`（双击外编）、`host.openPhotoPicker`（`+ 配图`）与图片/标签渲染，在该章内呈现朱砂印章、三候眉批与雅致笺框，且不修改卷首日期选择器、不影响同卷其他普通日记章节。
   - **集中引导入口 (`frontend/src/components/cards/diarySeals/index.ts`)**：统一导入内置独立样式包完成注册。
2. **日记容器分派 (`frontend/src/components/cards/DiaryCardBody.svelte`)**：
   - 导入 `diarySeals/index.ts`；散落态下若 `resolveCardSeal(card)` 命中 `ScatteredComponent`，在其内挂载自定义组件，否则保持默认羊皮卷渲染。
   - 聚焦态默认仍进入日轴（`getSameDayDiaryCards` 顺序不变）；逐章遍历 `sameDayCards` 时，若该篇命中 `ChapterComponent`，挂载其 `ChapterComponent` 并注入 `host` 能力包，否则渲染默认 `.diary-chapter`。
3. **录入态手动钤印胶囊 (`DiarySpatiotemporalBar.svelte` + `DiarySealPicker.svelte` + `OmniBar.svelte` + `App.svelte`)**：
   - 新建 `frontend/src/components/omnibar/DiarySealPicker.svelte` 承载印记选择胶囊与浮层（遵守 `IRON_RULES.md` 复合组件拆分准则）。
   - 将 `.diary-spatiotemporal-bar` 从 `hasGeoPermission` 的整条屏蔽中解放出来（即使无定位权限，时间调节与印记选择胶囊依然可用；仅定位按钮与自动天气依赖 `hasGeoPermission`）。
   - 支持「常规日记（无印）」与从 `diarySealRegistry.list()` 动态读取的所有已注册体例（如「节气」的 24 节气四时选择面板；兼容 `none`/`free-text` 形态）。
   - 选定后将 `seal`（如 `solar_term/大雪`）经 `OmniBar` (`captureCurrentDiary`) -> `App.svelte` (`handleCaptureDiary`) -> Go `CaptureDiary(..., meta)` 落盘。

## 前置依赖
- 强依赖 `diary_seal_registry_and_meta_capture`（底座类型、注册表与 `CaptureDiary` meta 透传）。

## 参考 KB
- `~/.gemini/Projects/Finnegan/kb/frontend_architecture_and_extensions.md`

## 验证结论
1. **质量与功能验证**：
   - PVE 前端单测：`cd frontend && npm test` 全量 100 套件 356 项用例全部通过（`356 passed, 0 failed`，含新增 `diarySolarTerm.test.ts` 4 项用例）。
   - PVE 类型检查与生产构建：`cd frontend && npm run check` 所有新增与修改文件 0 报错（保留 42 项既有的历史文件错误未变动）；`npm run build`（Vite）通过（`129 modules transformed`，`dist/` 干净产出）。
2. **交付与环境流向**：
   - 变更位于 PVE `/root/Projects/Finnegan` 并经 `mutagen sync flush Finnegan` 同步回本地 `/Users/kael/Projects/Finnegan`（待殿下/公主实机交互验收及后续打包）。

- **macOS 打包与安装**：已执行 `./scripts/build_finnegan.sh --all --install`（`darwin/arm64` production），构建 `Finnegan.app`（20M）及 `curio.plugin` / `agora.plugin`，通过 `"Finnegan Self-Signed"` 签名校验并安装至 `/Applications/Finnegan.app`。
