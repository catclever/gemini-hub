---
id: live_webgl2_skin_normal_l1_proxy_and_soft_jiggle_089
title: WebGL2 Pass 0 皮肤法线、L1 代理降采样与胸臀克制柔体动态
status: completed
priority: high
tags:
- webgl2
- normal-map
- soft-tissue
- jiggle
session: conversation://1f0d46e6-cdab-48a1-b28f-78a09b3b87b8
---

## 目标
在实时 WebGL2 引擎（`web/live_gbuffer.js`、`web/live_stage_controller.js`）完成三项无缝协同升级：
1. **L1 素体 CPU 碰撞代理降采样**：`_buildBodySurfaceProxyCache()` 在面对 `SUBSURF L1`（~5.35 万顶点）`body_base.glb` 时确定性降采样至 `4200~4800` 顶点，确保 `Tests/test_garment_overhaul_p2_055.py`（`4000<=count<=5500` 且 `<4.0ms`）稳定通过。
2. **Pass 0 切线空间皮肤法线贴图（`TEXTURE1`）**：
   - 为 `body_base` 懒加载 `normal_map`（缺失时回退 1×1 中性 `(128,128,255)` 法线图），绑定至 Pass 0 空余的 `TEXTURE1`（`u_normalTex`），**0 新增 Pass 1 采样器（严守 <=8）、0 新增顶点属性（严守 <=15）**；
   - 片元端用 `dFdx/dFdy` 构造屏幕空间 cotangent TBN 扰动 `v_viewNormal` 后写入 `fragAux.gb`，遵循统一凹坑物理极性契约（顶光照射时凹坑上壁暗、下唇亮）；
   - 在 `partId == 1` 及颈部上段平滑衰减法线扰动至 `0.0`，严守皮肤零 Sobel 铁律；暴露 `window.ZoetropeBodyDetail` 调试接口。
3. **方案 C：胸 / 臀自然克制柔体二次动态（`_stepSoftTissueJiggle`）**：
   - 在 `LiveRigController.evaluate()` 紧邻 `_stepAplusArmSway(dt)` 新增零 GC 2nd-order 弹簧阻尼求解器，跟踪 `Spine2`（左右胸独立惯性）与 `Hips`（臀部）的世界运动加速度并投影回骨骼局部空间；
   - 直接复用角色 `soft_tissue.zones.bust` / `waist_hip` 软度档案（小安丰润柔和 vs 公主紧致克制），高阻尼克制手感（`zeta ≈ 0.62~0.70`，最大振幅胸 `<= 7.5mm`、臀 `<= 4.5mm`，无橡皮果冻感）；穿戴未脱下之 `underwear_bralette` 时自动施加文胸承托阻尼（约 `0.48×` 振幅、更高固有频率）；
   - 在 Pass 0 顶点着色器（`#067` 皮肤勒痕之后、DQS 之前）通过 4 个 `vec4` uniform + `u_softJiggleLayerScale` 施加局部高斯柔动与解析法线偏转（0 新增采样器/顶点属性），并与贴身内衣/紧身上装/紧身下装（`second_skin_elastic` / `fitted_knit`）同频同相联动防穿模；暴露 `window.ZoetropeSoftTissueJiggle` 调试接口。

## 关键架构约束与知识参考
- 参考知识库：`~/.gemini/Projects/zoetrope/kb/zoetrope_live_gbuffer_and_per_preset_cloth_morphs_spec.md`、`~/.gemini/Projects/zoetrope/kb/zoetrope_volumetric_skin_compression_067_spec.md`、`~/.gemini/Projects/zoetrope/kb/zoetrope_garment_fit_profile_and_tapered_capsule_066_spec.md`、`~/.gemini/Projects/zoetrope/kb/graveyard/zoetrope_stage4_animation_and_shader_pitfalls.md`。

## 验证计划
- 新增 Node/Python 单元测试验证：L1 代理降采样顶点预算（4000~5500）、Pass 0 采样器/属性槽上限与 TBN 凹坑极性符号、颈部法线归零、`_stepSoftTissueJiggle` 零瞬移发散/高阻尼收敛/文胸承托衰减/角色差异化/贴身层同相联动系数，以及语法无误。

## 验证结论（双轨验收 · 待用户实机确认）
1. **质量验证（单测 + 实机 Chrome WebGL2 QA）**：
   - 单测：`node --check web/live_gbuffer.js web/live_stage_controller.js web/shaders.js` + `python -m unittest -v Tests/test_live_body_refinement_and_jiggle_089.py` → **`7/7 PASSED`（2.14s）**，覆盖 L1 代理确定性降采样（`4280` 顶点）、Pass 0 `2/8` 采样器与 `<=15` 属性槽硬约束、TBN 肚脐凹坑四向极性、全 Pass 0 GLSL 静态符号/类型/Uniform 双向一致性审计、`_stepSoftTissueJiggle` 高阻尼收敛/文胸 `0.48×` 承托/角色软度分化/贴身层同相联动。
   - Chrome WebGL2 实机验收（`http://127.0.0.1:18090/`）：0 console error、0 WebGL shader 报错、0 HTTP 404，双角色（`xiaoan` / `kaelina`）纯素体正/40°侧/背 180° 及贴身内衣（`Cream Bralette` + `Cream Brief`）与走路动画均稳跑 `104–120 FPS`；同步修复了既有 `#086` `u_lowerAnchorActive` 未声明报错与 `web/shaders.js` `isEyeSocketUv` 背部脊柱 UV 重叠误裁洞。
2. **交付轨迹**：
   - 已合并 `web/live_gbuffer.js`、`web/live_stage_controller.js`、修复 `web/shaders.js` 与 `Tests/test_volumetric_skin_compression_067.py`（Pass 0 采样器计数 `<= 2`）；保留 `window.ZoetropeBodyDetail` 与 `window.ZoetropeSoftTissueJiggle` 调试接口。

### 第二轮（BJD 全身精雕与雕塑光影升级）验证补充
- 单测：`node --check`（`live_gbuffer.js`, `live_stage_controller.js`, `shaders.js`）+ `Tests/test_live_body_refinement_and_jiggle_089.py` → **7/7 PASSED**（默认 `bodyNormalStrength = 1.28`，锁骨与四肢 `partId==4/5` 100% 满幅法线，Pass 1 斜上方雕塑主光 ~3× 法线斜率灵敏度 + 柔和侧逆丝缎轮廓光，Pass 1 采样器仍 `<= 8`、脸颈洁净零变动）。
- Chrome WebGL2 实机 5 视角验收（`http://127.0.0.1:18090/?nocache=4`）：0 console error、0 HTTP 404、`110–120 FPS` 满帧运行，双角色全身/20°胸腹骨盆特写/180°背臀膝踝均精致自然、0 颈缝、0 破洞。
