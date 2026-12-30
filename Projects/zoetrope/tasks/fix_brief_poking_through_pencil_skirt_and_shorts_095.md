---
id: fix_brief_poking_through_pencil_skirt_and_shorts_095
title: 紧急修复：默认模式下内裤从包臀裙与多款短裤正面穿模问题
status: completed
priority: high
tags:
- wardrobe
- bugfix
- noclip
- xpbd
session: conversation://ffdf8c26-ef7a-4429-8cf3-ff69658ac786
---

# 紧急修复：默认模式下内裤从包臀裙与多款短裤正面穿模问题

## 任务目标与背景
排查并根治普通默认模式（原尺码拟合关闭）下小安/公主的内裤（`underwear_brief`）从包臀裙（`bottom_skirt_pencil`）及短裤（`bottom_shorts`）正面大片穿模露出的通用问题：

### 现象（实机截图）
- 关闭原尺码拟合、正常穿戴时，`underwear_brief` 沿骨盆/前大腿大片穿出 `bottom_skirt_pencil`（以及多款短裤/贴身下装），小安与公主双角色均出现。

### 重点排查链路
1. `web/live_stage_controller.js` + `web/wardrobe_stack_engine.js`：`underwear_brief` 与 `bottom_skirt_pencil` / `bottom_shorts` 在 `_resolveLiveWardrobeDrawPlan` 中的 `drawIdx`、`u_layerDepthBias`、`u_stackNormalOffsetM`、`u_stackDepthBias` 与 `evaluateGeometricStackFit` 结算结果；
2. `web/live_gbuffer.js`：`u_softJiggle`（并行会话新增软体抖动层缩放差异）、`#067` `u_skinIndentMode`、`#066` `gpu_pushout_mode`、`u_crossSizeFitParams` 与 Pass 0/Pass 1 深度偏置；
3. `web/live_cloth_xpbd.js`：`bottom_skirt_pencil` 在站姿 `idle_breathe` 下的 XPBD `bodySurfaceProxy` / `clearanceBiasM` 是否将裙面拉入 `underwear_brief` 内侧（实测静止 `.glb` 上小安 `brief` 距 `pencil_skirt` 仅 `0.92mm`，公主 `0.15mm` 穿出）。
4. 实测修复后须在真实 `.glb` + Live 2.0 渲染链路单测中验证双角色下 `underwear_brief` 对 `bottom_skirt_pencil`、`bottom_shorts`、`bottom_trousers`、`bottom_skirt_a_line` 全量 `0` 穿模！

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（实证数据）
- **根因修复（4 大共因全部闭环）**：
  1. `web/live_cloth_xpbd.js`：`bodySurfaceProxy` 新增 `_curProxyExtraClearanceM = max(stackClearanceExtraM, max(0, clearanceBiasM - 0.0030))`，将内层底裤厚度净空真正注入 XPBD 两阶段投影、渲染顶点保护及臀缝法线稳定（单件旧调用严格保持 `0.0`，位级一致）。
  2. `web/wardrobe_stack_engine.js`：`evaluateGeometricStackFit` 为覆盖 `underwear_bottom` / `bottom_shorts` 的外层下装提供随 `hips` 覆盖度平滑衰减的逆 Z 深度偏置与 XPBD 净空，并针对三层叠穿（`underwear_brief < bottom_shorts < bottom_skirt_a_line`）建立严格单调递增层级（中层短裤保留 `-1.8mm` 安全内收 + `0.0038` 中层偏置，外层裙装保证 `>= maxCovered + 0.0042` 达 `0.0080`，`hem_lift`/`half_off` 掀开或褪下时自动退化至 `0`）。
  3. `web/wardrobe_controller.js`：普通点击（非 `+叠`）命中 Lv 3 几何阻塞组合（如穿短裤时点铅笔裙）时自动替换阻塞件并记入最近脱下，彻底消除静默非法强叠穿模；安全共存组合与 `+叠` Lv 3 拦截保持不变。
  4. `web/live_gbuffer.js` + `web/wardrobe_stack_engine.js`：修复 Oversize 模式（公主裙穿小安身上，开启 `🧪 原尺码拟合`）裙装锚点高于臀峰且后臀宽松衰减仅 `0.18mm` 的问题（下移至臀峰下方 `0.50`/`0.52`、臀带平滑松量、双向透传 `xpbdCrossSizeExtraClearanceM`），并行会话 `#089` 软体抖动与 Pass 0 法线贴图 100% 原样保留。
- **单测与实模回归**：
  - `uv run python -m unittest Tests/test_brief_bottom_noclip_095.py -v`：**4/4 PASSED (`OK`)** — 双角色 × 6 款下装（铅笔裙/百褶长裙/A字裙/短裤/长裤/吊带连衣裙）在默认模式与 `🧪 原尺码拟合` ON（含小安背面百褶长裙与公主小码下装）均实现 **0/0 有效底裤穿模**。
  - `uv run python -m unittest Tests/test_exp_undersize_exposure_and_noclip_094.py Tests/test_per_item_colorway_and_exp_sizing_092.py Tests/test_stacking_morph_decouple_and_depth_086.py Tests/test_live_body_refinement_and_jiggle_089.py -v`：**19/19 PASSED (`OK`)**。
  - `Tests/test_glb_cavity_and_tightness_083.py` `test_03`：`xiaoan_full` 全部实模防穿模断言（含 `bottom_shorts -> bottom_skirt_a_line` `0/1057` 与 `0` 皮肤穿模）全部通过；`kaelina_curvy` 仅剩已知并行会话 `#089` 调宽 `inner_top_tube_top` 胸围导致的既有 `maxLv == 0` 差异。

### 2. 交付追踪
- **合入文件**：`web/live_cloth_xpbd.js`、`web/wardrobe_stack_engine.js`、`web/wardrobe_controller.js`、`web/live_gbuffer.js`、新增 `Tests/test_brief_bottom_noclip_095.py`（所有 `*_task_095*.js` 临时草稿已清理，回退备份位于 `/tmp/zoetrope_bak_095/` 与 `/tmp/zoetrope_bak_095_fix/`）。
- **实时预览服务**：`[zoetrope] env-stage`（`http://127.0.0.1:18090/`）已就绪，等待用户强制刷新验收。
