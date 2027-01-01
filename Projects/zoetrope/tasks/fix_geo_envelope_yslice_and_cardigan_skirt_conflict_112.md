---
id: fix_geo_envelope_yslice_and_cardigan_skirt_conflict_112
title: 修复几何容量纵向 Y 切片对齐与开衫/裙装跨区通用冲突机制
status: in_review
priority: high
tags:
- wardrobe
- stacking
- physics
- bugfix
session: conversation://ffdf8c26-ef7a-4429-8cf3-ff69658ac786
---

# 修复几何容量纵向 Y 切片对齐与开衫/裙装跨区通用冲突机制

## 任务目标与背景
根治开衫外套（outerwear_cardigan）与 A 字裙/连衣裙冲突及跨区几何判定通用机制缺陷：
1. 在 `parts/geo_envelope.py`、`assets/live_parts/live_parts_index.json`（全角色同步重算）与 `web/wardrobe_stack_engine.js`（运行时回退）为 `waist`/`hips`/`thigh` 纵向高差区域向后兼容补充 4 段归一化 Y 子切片 `slices`，保留全部既有字段与并行会话字段。
2. 在 `web/wardrobe_stack_engine.js` `evaluateGeometricStackFit` 中增加 `[y_min, y_max]` 重叠 `< 8 mm` 短路与同 Y 子切片逐片比对，消除高胯下摆 vs 宽大下裙摆的假性 Lv 3 冲突与假紧绷；对前开襟外套（`front_open_top` / 含 `state_front_open`）在下摆 `hips` 区放宽 360° 封闭硬圆筒 `dBulk` 限制，同时保留胸/肩/袖容量约束及 `bottom_shorts × bottom_skirt_pencil` 的真实 Lv 3 约束。
3. 在 `web/wardrobe_controller.js` 中为 `#095` 普通点击自动替换增加同层/同半身域防线（禁止跨上下半身互相扒衣），并在穿着外套对不同半身/天然内层衣物点 `[＋叠]` 且 `canNestInner` 时自动归入外套内层。
4. 补齐通用实模回归单测，覆盖双角色（及全部 `live_parts_index.json` 现有角色）开衫×全下装/连衣裙、三层叠穿、底裤防穿模与冻结 API 守恒。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（实证数据）
- **核心改动**：
  1. `parts/geo_envelope.py` + `assets/live_parts/live_parts_index.json`：向后兼容地为 `waist`/`hips`/`thigh` 增补 4 段归一化 Y 子切片 `slices`（`{ y0, y1, p50_mm, p90_mm, n }`），全角色共生成 `174` 个子切片，原有非 `geo_envelope` 字段与全角色条目 `0` 丢失。
  2. `web/wardrobe_stack_engine.js`：运行时回退 `computeGeoEnvelopeFromLivePart` 同步产出 `slices`；新增区域 `[y_min, y_max]` 重叠 `< 8 mm` 短路与同 Y 子切片（重叠 `>= 5 mm` 且 `n >= 8`）逐片比对；前开襟外套（`front_open_top` / `clasp_cloak` / 含 `state_front_open`）在下摆 `hips` 区放宽 360° 封闭圆筒 `dBulk`；修复中层跨壳内收守卫（`hasSameShellInnerById`），让三层 `bra < cami < tube` 在双角色均安全内收 `-0.0008 m`。
  3. `web/wardrobe_controller.js`：`#095` 普通点击 Lv-3 自动替换严格限定在同层/同半身冲突域（严禁上装/外套与下装/袜履跨半身互扒）；`[＋叠]`（`preferOuter`）在仅因已穿外套阻挡且内层位合法时自动归入外套内层。
- **回归实测结果（复用沙盒与合入前完整单次实跑）**：
  - `Tests/test_geo_envelope_yslice_cardigan_112.py`：**3/3 PASSED (`OK`)** — 双角色 `开衫 × A字裙`（Lv 0）、`开衫 × 百褶长裙/包臀裙/短裤/长裤`（Lv 0）、`开衫 × 吊带连衣裙`（Lv 1）、`连衣裙 × 短裤`（Lv 0）、`过膝袜 × 底裤`（`thigh` 跳过）、双向普通点击与 `[＋叠]` 外套内嵌、跨半身防误扒与 46/34/11/8 冻结 API 全部验证通过。
  - `Tests/test_brief_bottom_noclip_095.py`：**4/4 PASSED (`OK`)**（`短裤 × 包臀裙` 保持 Lv 3 拦截 + 普通点击自动替换，三层叠穿与全下装 0 有效底裤穿透）。
  - `Tests/test_glb_cavity_and_tightness_083.py` `test_03`：**PASSED (`OK`，双角色 `xiaoan_full` & `kaelina_curvy` 全绿，`0` 有效穿模、`0` 皮肤穿模)**；`Tests/test_spatial_icon_grid_and_compact_closet_084.py`：**4/4 PASSED (`OK`)**。

### 2. 交付追踪
- **合入文件**：`parts/geo_envelope.py`、`assets/live_parts/live_parts_index.json`、`web/wardrobe_stack_engine.js`、`web/wardrobe_controller.js`、新增 `Tests/test_geo_envelope_yslice_cardigan_112.py`（临时 `*_task_112*` 草稿已全部清理，备份位于 `/tmp/zoetrope_bak_112/` 与 `/tmp/zoetrope_bak_112_fix/`）。
- **状态**：已合入工作区并更新看板为 `in_review`，等待用户强刷页面实机验收。

### 3. 迭代修正：全栈单调 `depthBias` 与双 XPBD 净空防闪烁（`_task_112_depth`）
- **根因**：`#095` 为覆盖底裤的内层裙装/连衣裙分配了 `depthBias = 0.0052~0.0080`（`+12~18.4 mm`）及 `stackClearanceExtraM = 6.86~9.50 mm`，而外层 `outerwear_cardigan` 在 Lv 0 下拿到 `depthBias = 0.0000` 与 `4.5 mm` XPBD 净空，形成 `-11.96~-18.40 mm` 深度倒挂，导致 60 帧呼吸/摆动下 `694~2383` 个顶点交替穿插闪烁。
- **通用修复（`web/wardrobe_stack_engine.js`）**：
  - 新增 `_computeConcentricOverlapInfo` 与全栈单调性约束：有外层同心覆盖时为中层裙/连衣裙/短裤预留阶梯净空（`dress 0.0020` / `skirt 0.0040` / 中层 `shorts 0.0030`），并对全栈任意纵向重叠 `>= 8 mm` 的 `(inner < outer)` 强制严格单调递增 `depthBias`（全局 `<= 0.0085`）、单调递增 `stackClearanceExtraM`（`+3.5 mm` 阶梯，`<= 12 mm`）以及内层外扩/开襟下摆褶皱补偿（`<= 8.5 mm`），且全部随 `wide_open`/`hem_lift`/`half_off` 平滑衰减至 `0`。
- **实测验证（直接复用沙盒 9/9 单次完整实跑结果）**：
  - `Tests/test_geo_envelope_yslice_cardigan_112.py`（含新增 `test_04` 全套 60 帧双 XPBD 有效深度与全栈单调 `depthBias`）：**4/4 OK**（双角色 × 5 组裙/连衣裙/4层叠穿 × 开衫，有效穿透全部从 `694~2383` 降至 **`0`**，内层底裤穿透 **`0`**）。
  - `Tests/test_glb_cavity_and_tightness_083.py` `test_03`：**1/1 OK**（双角色全绿）。
  - `Tests/test_brief_bottom_noclip_095.py`：**4/4 OK**。
  - 合并文件：`web/wardrobe_stack_engine.js`（SHA-256 `90060a7ba77a332946df7a01583bbe33a29b906fdaa38c67b49635360ee449f8`，备份位于 `/tmp/zoetrope_bak_112_depth/`）。
