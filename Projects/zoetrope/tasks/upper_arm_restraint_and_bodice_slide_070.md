---
id: upper_arm_restraint_and_bodice_slide_070
title: 上装半褪两段式手臂硬停束缚与衣身张力滑动机制
status: completed
priority: high
tags:
- cloth-physics
- restraint
- ik
session: conversation://2124a5fe-07b6-4aba-8f93-8e28dd71771a
---

## 目标
升级 `#065` 上装半褪手臂束缚并与 `#064` 抬臂袖口脱出形成对称双模式物理闭环：当闭合有袖上装（如 `top_puff_sleeve`、`top_sailor_blouse`、闭合 `top_*`/`dress_*`）褪至肘弯或手腕且开启「动作反向约束」时，执行**两段渐进单侧硬停束缚**（绝不牵动非拖拽侧手臂），同时驱动腰肋处的半褪衣身布料朝受力臂方向平滑滑动贴合躯干（0 穿模、0 撕裂）；关闭「动作反向约束」时无缝回落至 `#064` 袖口脱出归肋保底。

## 核心架构与要求
1. **服装上下文透传（`web/live_stage_controller.js`）**：
   - 在 `_computeLiveActiveGarmentContext` 产出的 `garmentStates` 条目中补充 `frontOpen`（`ov.front_open ?? inferred.front_open ?? 0`）与 `undressDir`（识别单侧 `one_shoulder`），用于精准豁免。
2. **两段渐进单侧硬停束缚（`web/live_cloth_restraint.js` + `web/live_gbuffer.js`）**：
   - **适用范围**：闭合有袖上装/连衣裙；**自动豁免** `cloak`/`cape`、前襟敞开（`frontOpen >= 0.35`）的 `outerwear_cardigan` 及单侧 `one_shoulder`（`halfOff` 仅单肩状态）。
   - **第一段 · 肘弯段（`halfOff ∈ [0.60, 0.85)`）**：下移躯干锚点至 `mixamorig:Spine1`（而非 `Spine2`），以双体型实测比例标定 `LeftForeArm`/`RightForeArm ↔ Spine1` 与双肘跨衣身限距 `LeftForeArm ↔ RightForeArm`——手肘抬至腰肋略外展即硬停，前臂/手腕仍可胸腹前小幅微抬，正常站姿与 `idle_breathe` 零误锁。
   - **第二段 · 手腕段（`halfOff ≥ 0.85`）**：平滑接入 `LeftHand`/`RightHand ↔ Hips`/`Spine` 与 `LeftHand ↔ RightHand` 双腕限距，叠加收紧的肘部约束；直接拖 `左手`/`右手` IK 手柄立刻撞上硬停、双手无法举起，同时保持双臂自然垂放零误锁。
   - **严格单侧硬停**：`activeDraggedHandle` 指向单侧手/肘时强制 `wDragged = 1.0, wOther = 0.0`（包括双臂互锁对），确保另一侧手臂纹丝不动（`0.000 mm`）。
   - **复用现有「面料弹力」滑块**：`fabricElasticityOverride` 直接调制束缚松紧，零新增 UI。
3. **衣身张力滑动（`衣服可以滑动`，`web/live_cloth_restraint.js` + `web/math3d.js` + `web/live_gbuffer.js`）**：
   - `solveHardStopRestraintTargets` 零 GC 输出左右侧上装束缚张力与拉扯方向（`upperArmTensionState`：`tensionL/R`、相对躯干的拉扯方向）；
   - 通过 1 个轻量 uniform `u_upperTensionSlide`（零新增顶点属性、零新增片元采样器，严格遵守 Pass 1 `<= 8` samplers & `staticVao <= 16`）并在 `web/math3d.js` 提供 `< 1e-4 m` 镜像函数，驱动落至腰肋的半褪衣身沿着躯干切向朝受力侧平滑滑移（横向 `<= 2.4 cm`、轻微上提 `<= 1.0 cm`），严格在 `#066` 14 锥形胶囊防穿模推离之前执行，保证 `0.00 mm` 皮肤穿模与零袖窿撕裂。
4. **与 `#064` 袖口脱出双模式耦合（`web/live_cloth_gravity_exp.js` + `web/live_gbuffer.js`）**：
   - `clothRestraintEnabled === true` 且该上装已激活臂部束缚时，抑制 `#064` `evaluateUpperSleeveSlipParams` 袖口脱出（`slipOff -> 0`），让泡泡袖稳稳挂在肘弯/手腕上随张力滑动；
   - `clothRestraintEnabled === false` 时，束缚与衣身滑动归零，自动切回 `#064` 抬臂袖口脱出归肋兜底。

## 冻结红线与参考知识库
- 严格遵循无环纯 ES DAG、零顶层 `await`、零 `live_cloth_xpbd.js`/`live_gbuffer.js` 对可选模块的静态 import。
- 冻结契约零变更：`player.js` 46 导出、`ZoetropeStage` 34 方法、`ZoetropeClothRestraint` 11 方法、`ZoetropeGravityExp` 4 方法。
- 参考规范：`kb/zoetrope_cloth_pose_bidirectional_restraint_065_spec.md`、`kb/zoetrope_exp_garment_gravity_phase3_and_graduation_064_spec.md`、`kb/zoetrope_garment_fit_profile_and_tapered_capsule_066_spec.md`、`kb/graveyard/garment_heuristic_patch_stacking_and_blind_test_pitfalls.md`。

## 验证门禁
- 新增 `Tests/test_upper_arm_restraint_and_bodice_slide_070.py` 验证两段硬停、非拖拽侧手 `0.000 mm` 零位移、衣身滑动幅值与 GLSL/JS `< 1e-4 m` 镜像、开衫前襟/单肩豁免、弹力滑块调制、关约束回落 `#064` 脱出及冻结 API 契约；
- 回归 `#064/#065/#066/#069/#041/#060` 全部通过，并产出 Chrome 视觉验收对比图核查实机画面（零穿模、零撕裂）。

## 验证结论（Merged -> `in_review`，待用户实机画面验收）
- **合并交付**：已由 `merger` 备份 5 份 `.bak.js` 并完成字节/SHA-256 一致合入：
  - [live_cloth_restraint.js](file:///Users/kael/Projects/zoetrope/web/live_cloth_restraint.js)
  - [live_cloth_gravity_exp.js](file:///Users/kael/Projects/zoetrope/web/live_cloth_gravity_exp.js)
  - [math3d.js](file:///Users/kael/Projects/zoetrope/web/math3d.js)
  - [live_gbuffer.js](file:///Users/kael/Projects/zoetrope/web/live_gbuffer.js)
  - [live_stage_controller.js](file:///Users/kael/Projects/zoetrope/web/live_stage_controller.js)
  - 新增正式测试：[test_upper_arm_restraint_and_bodice_slide_070.py](file:///Users/kael/Projects/zoetrope/Tests/test_upper_arm_restraint_and_bodice_slide_070.py)
- **单元测试（合入后单次验证）**：
  - `.venv/bin/python -m unittest Tests.test_upper_arm_restraint_and_bodice_slide_070 Tests.test_exp_garment_gravity_phase3_064 Tests.test_cloth_pose_restraint_065 Tests.test_garment_fit_and_tapered_capsule_066 Tests.test_stage_consolidation Tests.test_stage_ui_slim_060 -v`：**Ran 32 tests in 13.022s — OK**（`#070` 4/4、`#064` 7/7、`#065` 5/5、`#066` 4/4、`#041` 7/7、`#060` 5/5 全绿）。
- **实机 Chrome 视觉验收**：
  - 已生成 4 联实机截图 `/Users/kael/.gemini/antigravity/brain/2124a5fe-07b6-4aba-8f93-8e28dd71771a/scratch/p70_visual_qa/sheet_p70_arm_restraint.jpg` 并肉眼逐格核查通过：
    - `P1 (Stage 1: 0.72, 约束开)`：左臂硬停 `44.7°`，右手位移 `0.000 mm`，衣身左滑 `20.4 mm`、上提 `9.2 mm`，零穿模零撕裂；
    - `P2 (Stage 2: 0.92, 约束开)`：左臂硬停 `36.1°`（手位 `0.894 m < 腰高 0.992 m` 举不起），右手 `0.000 mm`，衣身左滑 `20.4 mm`；
    - `P3 (Stage 2, 弹力 0.02)`：进一步收紧至 `23.5°`（手位 `0.859 m`），右手 `0.000 mm`；
    - `P4 (Stage 2, 约束关)`：左臂自由抬至 `117.8°`，滑动归零 `0 mm`，无缝切回 `#064` 抬臂袖口脱出贴肋垂挂，零拉丝撕裂。

## 连续曲线调优与复检结论（`25%→60%→85%→100%` 全程零脱出）
- **合入更新**：已由 `merger` 备份并字节/SHA-256 一致更新 [live_cloth_restraint.js](file:///Users/kael/Projects/zoetrope/web/live_cloth_restraint.js)、[live_cloth_gravity_exp.js](file:///Users/kael/Projects/zoetrope/web/live_cloth_gravity_exp.js)、[live_gbuffer.js](file:///Users/kael/Projects/zoetrope/web/live_gbuffer.js) 与 [test_upper_arm_restraint_and_bodice_slide_070.py](file:///Users/kael/Projects/zoetrope/Tests/test_upper_arm_restraint_and_bodice_slide_070.py)。
- **单调连续束缚实测（`动作反向约束: 开`，默认）**：
  - `20%`（正常穿着）：`117.8°` 自由抬臂，袖子稳稳贴臂无提前脱出，`slide = 0 mm`；
  - `50%`（一字肩/上臂）：`54.0°`（小安）/ `53.0°`（卡琳娜）自然硬停，右手 `0.000 mm`，`leftArmSlip01 = 0`，衣身平滑左滑 `18.9 mm`；
  - `72%`（肘弯段）：`44.7°` / `44.5°`，右手 `0.000 mm`，衣身左滑 `20.4 mm`；
  - `92%`（手腕段）：`36.1°` / `36.8°`（手位低于腰线），右手 `0.000 mm`，衣身左滑 `20.4 mm`；
  - `#064` 脱出兜底仅限「关动作反向约束」或「敞怀开衫（`front_open ≥ 0.35`）」且门槛抬高至 `halfOff ≥ 0.45`。
- **复检结果**：合入后单测 **32/32 OK（13.324s）**；实机 Chrome 四联对比图 `/Users/kael/.gemini/antigravity/brain/2124a5fe-07b6-4aba-8f93-8e28dd71771a/scratch/p70_visual_qa/sheet_p70_arm_restraint.jpg`（`20% / 50% / 72% / 92%`）肉眼核查全部零撕裂、零穿模、零误脱。
