---
id: per_item_colorway_and_exp_cross_char_sizing_092
title: Phase 8：单件独立换色迁入底部操作栏 + 实验性跨角色原尺码拟合开关
status: completed
priority: high
tags:
- wardrobe
- colorway
- experimental
- sizing
session: conversation://ffdf8c26-ef7a-4429-8cf3-ff69658ac786
---

# Phase 8：单件独立换色迁入底部操作栏 + 实验性跨角色原尺码拟合开关

## 任务目标与背景
承接 `#091` 合并完成后落地两项升级：

### 1. 换色逻辑搬进底部单件详情操作栏 + 升级为单件独立换色
- 将 Oklab 4 色点（翡翠 / 绀青 / 绯樱 / 曜金）从「身上」顶部移入底部单件操作栏 `#wardrobe-action-bar`（顶部彻底净空直出 4 行 `64×64` 大图标）；
- `WornItemInstance` 新增独立 `colorwayId` 字段，Pass 1 绘制每件衣物时读取 `item.colorwayId || this.activeOutfitColorway`（0 着色器改动、0 新增采样器、严守不染皮肤），支持单件自由混色（保留 `setOutfitColorway` 兼容接口）。

### 2. 实验性开关「🧪 跨角色原尺码拟合」（Route 1，置于 `⚙️ 布料物理` 面板，默认关闭）
- **通用衣（`universal` / 无明确归属）**：始终自动贴合穿戴者体型；
- **开关关闭（默认）**：跨角色单品维持现有自动合身行为；
- **开关开启（实验态）**：当带明确角色归属（`xiaoan` / `kaelina`）的衣物穿在另一角色身上时：
  - Pass 0 新增轻量 `vec4 u_crossSizeFitParams`（`lengthScale`, `radialLooseM`, `anchorYNorm`, `enabled`，在 DQS 前 rest-space 绕肩/腰锚点平滑变形，零重烘、零关节错位、零穿肉）；
  - **小安穿公主原码（大码）**：衣摆/袖口自然拉长 + 温和围度松弛外扩（`<= 4.5mm`）+ 放大有效 `geo_envelope` 内腔余量；
  - **公主穿小安原码（小码）**：衣摆/袖口自然上缩变短 + 以真实体型周长差驱动 `#083` Lv 2 紧绷、`#067` 勒肉放大（严守 `<= 3.5mm` / `<= 1.4mm` 安全上限）与 `#065` 弹力束缚；无弹力硬挺小码（`tailored_structured`）在超限时触发 Lv 3 穿不下提示。

### 依赖关系
- 依赖 `#091`（`exclude_fixed_hair_from_closet_and_fix_dual_hair_091`）合并完成后立即启动。

### 红线守恒
- Pass 0 `15/16` 属性 / `1` 采样器、Pass 1 `<= 8` 采样器、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`、100% `<label for>`、0 重复 ID、0 启动预加载、`46 / 34 / 11 / 8` 冻结 API。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **合并后 6 套件全量回归（25/25 OK）**：
  - `uv run python -m unittest Tests/test_per_item_colorway_and_exp_sizing_092.py Tests/test_hair_exclusion_and_dual_hair_091.py Tests/test_minimal_large_icons_and_unified_deck_090.py Tests/test_asset_manager_web_050.py Tests/test_stacking_morph_decouple_and_depth_086.py Tests/test_closet_recycle_bin_085.py -v`：**25/25 OK**（`13.618s`，0 失败，0 错误）。
  - 覆盖验证：
    1. 换色条移出「身上」顶部（0px 占位），底部单件操作栏新增单件独立 4 色点（`WornItemInstance.colorwayId` 跨 `recentRemovedItems[]` 持久化，上衣翡翠 + 下装绯樱互不污染，零新增着色器采样器、皮肤永不染色）；
    2. `⚙️ 布料物理` 新增实验开关 `#live-exp-cross-size-toggle-btn`（默认关闭）；开启后通用衣照常合身，公主衣穿小安触发大码松长（`lengthScale=1.07`、`radialLooseM=3.8mm`、内腔 `+4.0mm`），小安衣穿公主触发小码短摆（`lengthScale=0.91`）+ 弹力/针织款 Lv 2 紧绷联动 `#067` 压肉（`1.45×–1.75×`）与 `#065` 弹力收紧，硬挺无弹力小码触发 Lv 3 穿不下提示；
    3. 100% 保留并行会话的软体抖动与 `#089` 法线贴图代码，全红线守恒（Pass 0 `15/16` 属性、Pass 1 `<= 8` 采样器、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`、100% `<label for>`、0 重复 ID、0 启动预加载、`46 / 34 / 11 / 8` 冻结 API）。

### 2. 交付追踪（Delivery Trace）
- 新增文件：`Tests/test_per_item_colorway_and_exp_sizing_092.py`。
- 合并落盘：`web/index.html`、`web/wardrobe_stack_engine.js`、`web/live_gbuffer.js`、`web/wardrobe_controller.js`、`web/live_stage_controller.js`、`web/player.js`、`web/ui_bindings.js`、`web/styles.css`（原件备份于 `/tmp/zoetrope_bak_092/`，草稿已清）。
- 状态：`in_review`（与 `#081`–`#086`、`#090`–`#091` 一并待公主实机终验）。
