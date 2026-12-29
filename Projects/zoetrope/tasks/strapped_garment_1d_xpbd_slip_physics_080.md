---
id: strapped_garment_1d_xpbd_slip_physics_080
title: 细肩带实时 1D XPBD 绕肩滑落与挂臂悬垂物理（全肩带装统一纳管）
status: backlog
priority: high
tags:
- cloth-physics
- xpbd
- straps
- shoulder-slip
- live-2.0
session: null
---

# 细肩带实时 1D XPBD 绕肩滑落与挂臂悬垂物理（全肩带装统一纳管）

## 任务目标与背景（诊断根因）
在 `#051` 真实 Gemini 生成并试穿 `underwear_bralette` 等肩带装时发现，现有肩带褪下表现僵硬扭曲。源码排查确认 4 个结构性根因：
1. `garments/cloth_sim.py:_fold_strap_compact` 将包括后背段在内的整根肩带 `y` 强拽至前胸（`y < cy - 0.014`）并向内收窄（`1 - 0.12 * t_arch`），导致后带穿肩且前胸怪褶；
2. `Basis -> state_half_off` 单段线性 Morph 插值在滑块 `20%–70%` 中段直线切穿锁骨/三角肌；
3. `underwear_bralette` 未纳入 `CLOTH_SIM_TARGETS`，仍走老旧纯数学刚体平移 `_deform_lingerie_shoulder_slip`；
4. 滑落至大臂后的肩带仍携带 `Spine2` / `Shoulder` 权重，抬手/摆臂时易浮空或穿臂。

本任务采用**方案 2（运行时轻量 1D 悬链线 XPBD）**，直接复用 `#062–#070` 已落地的重力、锥形胶囊与防 30Hz 闪动底座，**零新增前端按钮/滑块**，一次性治好全部肩带装（并覆盖 `#051` AI 生衣复用的自定义变体）。

---

## 核心方案设计

### 1. 适用范围与拓扑自动识别
- **统一纳管肩带模板**：`underwear_bralette`、`inner_top_camisole`、`top_fitted`、`dress_camisole_mini`（及未来绑定这些模板/包含细肩带拓扑的自定义单品）。
- **纯几何肩带链自动提取（零手工刷权重）**：
  - 在 `web/live_cloth_xpbd.js`（严守无 DOM/WebGL、严格 DAG `math3d.js -> live_cloth_xpbd.js -> live_gbuffer.js`）按静息网格拓扑与高度自动切分左/右独立肩带链条：连接**前胸衣身锚点**与**后背衣身锚点**且横跨肩顶（`y_rest_norm` 高位窄带段）的连续顶点簇；
  - 将每根细肩带映射为轻量 **1D 中心线悬链 XPBD（约 `24–32` 粒子/带，单帧耗时 `< 0.1 ms`）**，高模肩带截面顶点通过弧长参数 + 局部正交标架随动还原（保截面宽度与弧长，零扁平撕裂）。

### 2. 「目标层 × 修正层」解耦（杜绝双层打架）
- **肩带顶点豁免旧版 `state_half_off` 硬拽 Morph**：衣身/胸口仍保留既有 `#034` / `#064` 目标层半褪形变（保证前胸与后背锚点随衣身自然下落），仅对已接管的肩带链顶点抑制 `state_half_off` / `state_one_shoulder` / `state_left_shoulder` 的肩带硬拽位移，杜绝 Morph 与 XPBD 互扯。
- **复用既有物理底座（零重复造轮子）**：
  - **锚点**：首尾粒子分别硬钉在实时 DQS 蒙皮后的前胸/后背衣身锚点顶点上；
  - **碰撞体**：直接复用 `#066` 14 个锥形身体胶囊（重点锁定锁骨、左右三角肌肩峰球与左右上臂锥形胶囊），叠加 `depth_tier` 微偏移保证多层肩带叠穿时外层肩带自然压在内层肩带外侧；
  - **重力与防抖休眠**：直接复用 `#064` 世界重力方向、`#069` 无量纲屈曲柔顺度与 Rayleigh 阻尼（`28%`）+ `rms < 2 mm/s` 自动静止休眠，彻底杜绝 30Hz 垂直闪动与风洞感。

### 3. 连续滑块驱动（零新增 UI）
- 直接消费现有左肩 / 右肩 / 双肩滑落连续进度 `[0..1]`（含 `#064`/`#070` 的 `PoseClothHints` 与 `undressDir`）：
  - **`0%–25%`（贴肩微松）**：略微放松肩带张力并沿锁骨/三角肌向肩外侧轻滑（不穿肩）；
  - **`25%–70%`（绕三角肌滑落）**：持续施加向三角肌外侧的切向引导滑力，肩带顺着真实肩弧滑下，前段留在胸前、后段留在后背，自然过渡无直线切肩；
  - **`70%–100%`（挂臂 U 形垂荡）**：完全滑出三角肌后，受世界重力自然挂在左右上臂外侧形成松弛 U 形悬垂环；歪头/抬手/走路实时随动且静止自动休眠。

---

## 前置依赖、并发边界与参考规范

- **前置依赖**：
  - 已完成底座：`#053–#056`（三档物理）、`#064`（世界重力垂坠）、`#066`（14 锥形身体胶囊）、`#069`（防 30Hz 闪动）、`#070`（闭袖束缚豁免 `camisole`/`bralette`）；
  - **并发等待项（强建议顺序）**：等待 **`衣柜槽位与交互优化` Phase 1** 落地（将 XPBD 实例键由 `partId` 升级为 `instanceId` 隔离并引入 `depth_tier` 层深）后再动 `web/live_gbuffer.js` 与 `web/live_stage_controller.js`，避免同文件合并冲突，同时天然支持「文胸 + 吊带 + 连衣裙」多件肩带叠穿互不串台！
- **与 Phase 2/3 并行性**：Phase 2/3 为纯衣柜前端 UI 瘦身，本任务零新增 UI，Phase 1 落盘后可与 Phase 2/3 **100% 并行**。
- **参考规范**：
  - `kb/zoetrope_garment_deformation_overhaul_spec.md`
  - `kb/zoetrope_exp_garment_gravity_phase3_and_graduation_064_spec.md`
  - `kb/zoetrope_xpbd_buckling_and_vertical_flutter_069_spec.md`
  - `kb/zoetrope_upper_arm_restraint_and_bodice_slide_070_spec.md`
  - `kb/graveyard/garment_heuristic_patch_stacking_and_blind_test_pitfalls.md`

## 交付验收清单
- [ ] 在 `web/live_cloth_xpbd.js` 实现纯几何细肩带自动拓扑识别与轻量 1D 悬链 XPBD 求解器（复用 14 锥形胶囊、世界重力、防闪动阻尼与休眠），严守 `math3d -> live_cloth_xpbd -> live_gbuffer` DAG 与 `< 0.1 ms/带`
- [ ] 接入 `web/live_gbuffer.js` / `web/live_stage_controller.js`（对齐 `instanceId` 与 `depth_tier` 叠穿微偏移），豁免肩带顶点上的旧版 `state_half_off` 硬拽 Morph，统一纳管 `underwear_bralette`、`inner_top_camisole`、`top_fitted`、`dress_camisole_mini`
- [ ] 补齐专项单测（0–100% 滑落全程零切肩穿透、前带留前/后带留后、抬手随动、静止 `rms < 2 mm/s` 休眠、多件叠穿互不串台），并通过 `Tests/visual_regression_harness.py` Chrome WebGL2 双角色视觉拼图实测验收（含 `#051` 紫色蕾丝文胸实穿）
