---
id: volumetric_hoop_tension_skin_compression_067
title: 基于截面体积守恒与环向张力的实时弹力压肉微凹机制（模块 3）
status: completed
priority: high
tags:
- skin-compression
- hoop-tension
- volume-conservation
- live2.0
- shader
session: conversation://d76635df-e61f-4222-b979-ff258b1a838b
---

# 基于截面体积守恒与环向张力的实时弹力压肉微凹机制（模块 3）

## 任务目标与背景
实现模块 3：基于现成 body_base.glb 真实截面体积/围度与环向张力（Hoop Tension）的实时弹力压肉微凹与体积守恒鼓肉机制（零重烘焙、零新增采样器、零每帧 GC）：
1. 角色软肉档案（CharacterSoftTissueProfile，写入 mannequins/body_presets.json 并同步至 live_parts_index.json）：去双乘直配各部位最终软度（default 仅兜底）与体积守恒溢出比 bulge_ratio（小安偏软、公主紧致、骨感部位低软度保护）；
2. 服装三层继承覆写（parts/part_spec.py -> export_live_assets.py -> live_parts_index.json）：分类默认 -> 单品独立配置（自然未拉伸围度 C_0、弹力劲度 k、带宽 w、区域与滑落追踪）-> 变体张力倍率扩展；首批配置过膝袜、内裤、文胸、抹胸、露指手套、包臀裙/短裤腰头、项圈，宽松衣物为空；
3. 运行时 body_base.glb 截面围度/面积与骨芯软肉厚度自动采样器 + O(1) 零 GC 环向张力与体积守恒求解器（web/live_cloth_xpbd.js），支持左右腿独立通道、滑落时袜口跟随下移至小腿围 <= C_0 自动松弛归零、以及多带软饱和合并（<= 3.5 mm）；
4. web/live_gbuffer.js Pass 0（DQS 蒙皮前）同步执行素体压凹鼓肉 + 触发衣物束口向内入槽（零空气缝）+ 解析法线偏转与轻微接触凹槽 AO 暗化，主渲染与 pickLayerAtStageUv 1:1 同步，并完成自动化单测与 Chrome 正面/45°/坐姿/单边滑落特写 A/B 对比审图。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（物理实测、自动化单测与 Chrome 近景 A/B 审图）
- **角色软肉档案与服装三层覆写**：
  - `mannequins/body_presets.json` 新增去双乘的 `soft_tissue` 分区软度与 `bulge_ratio`（`xiaoan_full`: `thigh=1.15, bulge_ratio=0.42`；`kaelina_curvy`: `thigh=0.55, bulge_ratio=0.26`；`default` 仅兜底）；
  - `parts/part_spec.py` 新增三层覆写体系（`LAYER_DEFAULT_ELASTIC_BANDS` → `PART_ELASTIC_INDENT_BANDS` → `variant_tension_mult`），11 件宽松/挺括衣物显式为空 `()`；`garments/export_live_assets.py` 纯 Python 同步至 `assets/live_parts/live_parts_index.json`（零 `bpy`，完整保留 `anime_head_3d` / `anime_head_scale=1.09` / `fit_profile`）。
- **截面体积采样与环向张力求解（`web/live_cloth_xpbd.js` + `web/live_gbuffer.js` + `web/live_stage_controller.js`）**：
  - 加载时单遍扫描 `body_base.glb`（`WeakMap` 缓存 ~3.7 ms），构建 80 层躯干/左右腿高度截面与 32 层斜向前臂轴向截面，零 GC 求解环向应变 $\varepsilon = \max(0, (C_{\text{body}}(y_{\text{cuff}}) - C_0)/C_0)$、受骨芯保护的压凹深度（硬上限 `<= 3.5 mm`）与局部体积守恒鼓肉（`<= 1.4 mm`）；
  - Pass 0 顶点着色器在刚性 DQS 蒙皮前执行 64 骨区域掩码压凹鼓肉 + 触发衣物束口 `0.85×` 同步入槽（零空气缝）+ 解析法线偏转 + 轻微接触凹槽 AO 暗化（`v_skinIndentAo ∈ [0.89, 1.0]`），零新增采样器，`pickLayerAtStageUv` 1:1 对齐，并挂载 `window.ZoetropeSkinCompression.{setEnabled,setScale,getStats}`（不修改冻结的 `web/player.js`）。
- **实测双角色物理数值**：
  - 过膝袜站姿（`y_norm=0.398`, $C_0=32.5\text{ cm}$）：小安 $C=46.0\text{ cm}$ → **压凹 `2.62 mm` / 鼓肉 `1.08 mm` / 袜口入槽 `2.23 mm`**；公主 $C=43.1\text{ cm}$ → **压凹 `0.99 mm` / 鼓肉 `0.26 mm` / 袜口入槽 `0.84 mm`**；
  - 单腿滑落 `state_slouch_one=1.0`：左腿保持不变，右腿滑至小腿（$C=31.0\text{–}31.1\text{ cm} < 32.5\text{ cm}$）**自动归零 `0.000 mm`**；双腿滑落/堆踝全量归零；
  - 内裤/文胸/抹胸/露指手套/包臀裙/短裤/项圈均按各自实测 GLB 高度与围度生效并在半褪/松解时自动归零。
- **自动化单测（复用 dev 沙盒单次运行证据）**：
  - `py_compile` + `node --check` 全部通过；
  - 9 套件回归（`test_volumetric_skin_compression_067`、`test_garment_fit_and_tapered_capsule_066`、`test_xiaoan_head_scale_047`、`test_live_zoetrope_032`、`test_live_xpbd_cloth_037`、`test_cloth_pose_restraint_065`、`test_arm_dqs_and_weights_045`、`test_mannequins`、`test_live_assets_exporter`）**62/62 PASS**（`12.949s`）。
- **无头 Chrome WebGL2 近景 A/B 视觉审图（主代理逐张目视通过）**：
  - `console_errors=[]`、`failed_requests=[]`；近景 A/B 像素差 `xiaoan=2.366`、`kaelina=1.176`、`xiaoan_midbody=2.13`。
  - 目视审阅 `sheet_067_thigh_cuff_zoom.jpg` 与 `sheet_067_skin_compression_ab.jpg`：小安大腿袜口上方呈现自然柔和的圆润软肉微鼓与微暗接触凹槽阴影、蕾丝袜口无缝入槽零悬空；公主呈克制紧致的微勒线条；小安 `slouch_one` 单腿滑落后右腿完全松弛平滑、左腿勒痕独立保留；坐姿弯膝与抹胸/内裤均 0 穿模。

### 2. 交付痕迹
- 已由 `merger` 校验 SHA-256 原子合入全部 8 个文件（`mannequins/body_presets.json`、`parts/part_spec.py`、`garments/export_live_assets.py`、`assets/live_parts/live_parts_index.json`、`web/live_cloth_xpbd.js`、`web/live_gbuffer.js`、`web/live_stage_controller.js`、`Tests/test_volumetric_skin_compression_067.py`），零模型重烘焙；待公主在 `http://127.0.0.1:18090/` 验收后结单。
