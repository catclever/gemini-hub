---
id: stacking_morph_instance_decouple_and_depth_fix_086
title: Phase 6：叠穿 × 撩起/褪下全链路解耦、形变感知深度修复与物理联动（策略 A）
status: completed
priority: high
tags:
- wardrobe
- morphs
- shader
- xpbd
- bugfix
session: conversation://ffdf8c26-ef7a-4429-8cf3-ff69658ac786
---

# Phase 6：叠穿 × 撩起/褪下全链路解耦、形变感知深度修复与物理联动（策略 A）

## 任务目标与背景
彻底根治「叠穿 × 撩起/褪下/敞开」3 路并行调研查出的全部 5 大类根因（3 模块一体化落地，含策略 A 物理联动）：

### 模块 1：`instanceId` 全链路状态与拾取解耦
1. 将 `morphs`、`hemLiftDirection`、`undressDirection`、`sideState` 收口到 `WornItemInstance`（`instanceId`）为唯一真源：`setLiveMorphWeight` / `setLiveHemLiftDirection` / `setLiveUndressDirection` / `setLayerSideState` 均优先按 `instanceId` 独立读写（保留旧 `layerId` 签名向后兼容主件）；脱衣时干净清理状态，根除滑条劫持、换序瞬移、永久冻死与成对件双脱失效。
2. 版型能力探测与 Plan B 策略按单件 `partId + affordance` 解析（避免安全裤误出撩裙滑条、吊带误用抹胸标签）。
3. `pickLayerAtStageUv` 透传 `stackNormalOffsetM`、`stackDepthBias`、`xpbdInstanceId` 并返回精确 `instanceId` / `wornItem` / `variantId`，修通舞台直拖、点选聚焦、战损与涂鸦的同槽叠穿精确命中；修复同 `partId` 叠穿在 `skipXpbdStep` 下共享 `gp.xpbdPosBuf` 的缓冲覆写。
4. `#067` `_updateLiveSkinIndentPack`、`#065` `_computeLiveActiveGarmentContext`（移除非主件向 `liveMorphOverrides.get(layerId)` 的错误回落，消除幽灵脚踝硬停与误放步幅约束）以及 `computeXiaoanExposureFromWornItems` 全改为按 `wornItems[]` 每件 `instanceId` 独立结算。

### 模块 2：Pass 0 / Pass 1 形变感知深度与翻折防穿模
1. Pass 0 片元着色器将 `v_stackDepthBias` 严格限定为 `isFrontFacing ? v_stackDepthBias : 0.0`，根除翻折/敞开后背面里衬穿出人体/手臂/长发与幽灵接触阴影。
2. Pass 0 顶点着色器按局部形变幅度 `v_morphDispNorm` 平滑衰减 `u_stackNormalOffsetM` 与 `v_stackDepthBias`（避免翻折褶皱相向穿爆与脚踝堆褶压穿 `12mm` 地板）。
3. Class B XPBD 绘制时禁止负向 `u_stackNormalOffsetM < 0` 内收（防止无碰撞体保护把内层裙推进皮肤）。
4. `computeMorphAoBlendFactors` 排除 `state_compressed`，不再将自动压伏袖子误涂半褪折痕黑影。
5. 激活 Pass 1 动态 `u_layerDepthBias`（不再被 `reel_engine.js` 的旧静态 `layer.depthBias` 屏蔽，按实际 `drawIdx` 保持正确层级 Z 序）。

### 模块 3：叠穿 × 撩起/褪下动态物理联动（策略 A）与双 XPBD 清隙
1. `evaluateGeometricStackFit` 按单件当前 `state` 与 `morphs` 计算分区有效覆盖权重：外层撩起/半褪/敞开时实时释放紧绷徽章、`u_stackNormalOffsetM`、`v_stackDepthBias`、内层 `autoCompressed`（泡泡袖自动蓬回）、`#067` `tensionScale` 与 `#065` `elasticityTightenFactor`。
2. **策略 A（物理联动）**：拖动内层 `hem_lift` / `back_hem_lift` 时，若上方重叠外层仍盖住且支持撩起，自动同步顺带掀起外层至 `>= 内层幅度`；若外层不可撩起（如紧身抹胸罩在吊带外），则温柔限制内层上翻幅度并给出轻量提示（「外层『xxx』罩住，可先褪下或脱掉外层」）。
3. 多件 Class B XPBD 叠穿时按 `stackRank` 递增动态清隙基线（外层比内层高 `+4~6mm`）并适度同步阻尼，抑制连衣裙+半身裙走动穿插。

### 红线守恒
- 严守 Pass 0 `15/16` 属性 / `1` 采样器、Pass 1 `<= 8` 采样器、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`、0 启动预加载、100% `<label for>`、0 重复 ID、0 正 `tabindex`、`46 / 34 / 11 / 8` 冻结 API。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **合并后 7 套件全量回归（33/33 OK）**：
  - `uv run python -m unittest Tests/test_stacking_morph_decouple_and_depth_086.py Tests/test_glb_cavity_and_tightness_083.py Tests/test_spatial_icon_grid_and_compact_closet_084.py Tests/test_closet_recycle_bin_085.py Tests/test_bidirectional_linkage_077.py Tests/test_wardrobe_stacking_engine_081.py Tests/test_unified_closet_two_view_082.py -v`（并同步对齐 `test_wardrobe_stacking_engine_081.py` 的正面门控 `effStackDepthBias` 断言及 `test_bidirectional_linkage_077.py` 的双脱实时卸下断言）：**33/33 OK**（`#086` 6/6、`#083` 4/4、`#084` 4/4、`#085` 4/4、`#077` 4/4、`#081` 6/6、`#082` 5/5）。
  - 核心验证项全部通过：
    1. 同槽叠穿每件按 `instanceId` 独立读写形变与方向（拖里层不再劫持外层、无幽灵继承冻死、换序不瞬移、双脱实时隐藏、按单件版型准确出滑条）；
    2. `pickLayerAtStageUv` 透传叠穿偏移/深度/XPBD 实例键并返回精确 `instanceId`，修复共享 `gp.xpbdPosBuf` 覆写与战损/涂鸦画布隔离；
    3. Pass 0 反面零深度偏置（`isFrontFacing ? v_stackDepthBias : 0.0`）、顶点形变平滑衰减 `stackMorphFade`、后置 `y >= 0.012` 地板约束、XPBD 禁负内收、`computeMorphAoBlendFactors` 排除 `compressed`、Pass 1 动态 `-0.00045 * layerIdx` 生效；
    4. 外层撩起/褪下/敞开实时释放紧绷、`autoCompressed`、`#067` 压肉倍率与 `#065` 束缚；策略 A 物理联动（可掀外层自动同步掀起，紧身不可掀外层温和限幅并提示）；双 XPBD 分级清隙 `stackClearanceExtraM`；
    5. 红线全守（Pass 0 `15/16` 属性 / `1` 采样器、Pass 1 `<= 8` 采样器、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`、0 启动预加载、冻结 API `46 / 34 / 11 / 8`）。

### 2. 交付追踪（Delivery Trace）
- 新增文件：`Tests/test_stacking_morph_decouple_and_depth_086.py`。
- 合并落盘：`web/wardrobe_stack_engine.js`、`web/live_gbuffer.js`、`web/damage_stamps.js`、`web/live_cloth_xpbd.js`、`web/live_cloth_restraint.js`、`web/live_stage_controller.js`、`web/wardrobe_controller.js`、`web/ui_bindings.js`、`web/damage_controller.js` 及 2 份契约测试对齐（原件备份于 `/tmp/zoetrope_bak_086/`，草稿已清）。
- 状态：`in_review`（与 `#081`–`#085` 一并待公主强刷实机终验）。
