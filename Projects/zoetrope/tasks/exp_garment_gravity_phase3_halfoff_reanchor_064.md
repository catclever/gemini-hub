---
id: exp_garment_gravity_phase3_halfoff_reanchor_064
title: 实验 Phase 3：半褪动态余量释放、下装全链路重锚定与转正评估
status: completed
priority: medium
tags:
- experiment
- garment-gravity
- half-off
- reanchor
- live-2.0
session: conversation://2124a5fe-07b6-4aba-8f93-8e28dd71771a
---

# 实验 Phase 3：半褪动态余量释放、下装全链路重锚定与转正评估

## 任务目标与背景
独立实验 Phase 3（承接 Phase 1 `#062`、Phase 2 `#063` 与上游前置底座 `#065`，完成半褪/褪至脚踝有机结合、大动作×半褪防撕裂重构及转正评估）：
1. **上装/内衣/连衣裙/开衫半褪动态松弛释放（`σ_halfoff`）**：按半褪 Morph 位移场（单肩/双肩/`arm_crook`/`strapless_drop`）自动释放动态松弛余量，实现直立零偏差、俯身垂挂悬空、仰卧贴体托举。
2. **下装半褪四段全链路重锚定 + 离地脚踝重力偏垂**：
   - 扩展 `web/math3d.js` 向下重锚定覆盖 `Hips -> UpLeg(mid_thigh) -> Leg -> Foot` 四段连续过渡（填补 `mid_thigh` 大腿中段真空）；
   - 为离地/抬腿态下的 `knee_ankle` 脚踝堆叠褶加入脚踝系 `Δg_pose` 重力偏垂，消除悬空水平呼啦圈感。
3. **【新增合入】解除 `halfOff > 0.02` 对 XPBD 的全局冻结**：
   - 废除 `web/live_cloth_xpbd.js` 中 `halfOffActive` 一刀切关闭 `#057` 肢体顶起、`#062` 重力、扫掠预热并将 `maxDist -> 0` / `pinStrength -> 0.95` 的僵硬锁死；
   - 按形变语义分区：手捏掀角区（`hem_lift` 局部）保持高 Pin，褪下失锚区释放可控柔性 `maxDist` 与实时碰撞/重力/肢体顶起，让褪下衣物在大动作下自然滑移避让而非硬穿或折断。
4. **【新增合入】上装半褪臂骨侧向重锚定**：
   - 针对 `one_shoulder` / `half_off` / `arm_crook`，将滑落至肩臂段的顶点动态混入 `LeftArm / RightArm / ForeArm` 局部宿主矩阵（同时保持肩背锚定于 `Spine2`），根治大幅抬臂/后仰时滑肩布料与手臂脱节穿模。
5. **【新增合入】跨腿重锚定防拉丝与「单腿挂挂（Dominant-Leg Lock）」安全退化通道**：
   - 修复 `web/math3d.js` `computeReanchoredSkinnedTargetDqsJS` 中 `sideT = smoothstep(-0.045, 0.045, bx)` 在双腿大劈叉/高抬腿时横跨 `1 m+` 强行 DQS 桥接拉丝的根因；
   - 衔接 `#065` 可控弹力参数与动作反向约束协议：默认在有限弹力范围内维持“套在双腿上”的构图（并由反向约束硬拉停限位）；当反向约束关闭/用户强制解除且超出弹力上限时，单筒下装（裙装/底裤）平滑退化为**支撑腿单腿挂挂（Dominant-Leg Lock）**让另一条腿自然抽离，双裤管下装（长裤/短裤）严格左右腿骨隔离并对裆桥做超限退让。
6. **Phase 1–3 综合性能与视觉转正评估**：汇总全套性能/单测/Chrome 视觉 A/B 实测证据，由用户拍板决定是否默认转正并沉淀正式 `kb/` 规范。

设计蓝图：`~/.gemini/Projects/zoetrope/design/tentative/2026-12-24_exp_garment_gravity_drape_plan.md`（来源会话 `conversation://2124a5fe-07b6-4aba-8f93-8e28dd71771a`，大动作×半褪合入讨论 `conversation://402a8dcf-1022-4310-a8dc-d77008286e13`）

## 实施要点
- 核心模块：`web/math3d.js`（四段下装重锚定 + 上装臂骨重锚定 + Dominant-Leg Lock 开关接口）、`web/live_cloth_xpbd.js`（解除 `halfOff` 全局冻结 + 失锚区松弛）、`web/live_cloth_gravity_exp.js`、`web/live_gbuffer.js`（GLSL 与 JS 重锚定镜像误差 `< 1e-4 m`）。
- 上游依赖：排在 **`#065`（`cloth_pose_bidirectional_restraint_and_extreme_pose_065`）之后**，直接消费 `#065` 提供的 `PoseClothHints`（`legSplitDeg` / `supportLeg`）、可控弹力参数 `fabricElasticity` 与 `restraintEnabled` / `RestraintPair` 契约。

## 交付验收清单
- [ ] `math3d.js` + `live_gbuffer.js` 四段下装重锚定、上装臂骨重锚定及跨腿防拉丝/单腿挂挂退化通道实现
- [ ] `live_cloth_xpbd.js` 解除 `halfOff` 全局冻结，半褪失锚区松弛 + `#057`/`#062` 协同验证
- [ ] 自动化单测 + 无头 Chrome 视觉矩阵（含半褪×大抬腿/劈叉专项对比审图）与转正评估汇总

## 上游 `#065` 已结项交接清单（直接复用，避免重复造轮子与踩坑）
- **`#065` 状态**：已合入主分支并标为 `completed`（正式规范：`kb/zoetrope_cloth_pose_bidirectional_restraint_065_spec.md`）。`#065` 的 `.bak_065*` 备份已清理；`#063` 的 `*.bak.*` 备份未动。
- **可直接消费的接口与模块**（零 Top-Level `await`，单向 DAG，兼容旧 `/tmp` 沙盒）：
  - `web/live_cloth_restraint.js`：经 `web/player.js` 同步调用 `registerClothRestraintModule` / `registerClothRestraintModuleForRig` 注入 `web/live_cloth_xpbd.js` 与 `web/live_gbuffer.js`；
  - 冻结全局 API：`window.ZoetropeClothRestraint`（11 方法：`setEnabled`, `isEnabled`, `getEnabled`, `setElasticity`, `getElasticity`, `addCustomRestraint`, `removeCustomRestraint`, `clearCustomRestraints`, `getActiveRestraints`, `getPoseClothHints`, `getStats`）；
  - 每帧零 GC 遥测 `rig.lastPoseClothHints` / `poseClothHints`：`legSplitDeg`, `leftLegLiftDeg`, `rightLegLiftDeg`, `maxLegLiftDeg`, `leftHipFlexDeg`, `rightHipFlexDeg`, `leftKneeFlexDeg`, `rightKneeFlexDeg`, `leftArmRaiseDeg`, `rightArmRaiseDeg`, `kneeSepDistM`, `ankleSepDistM`, `supportLeg` (`"left"|"right"|"both"|"airborne"`), `isInverted`, `pelvisFwd`, `pelvisUp`, `scaleH`；
  - 弹力与约束参数：`FABRIC_ELASTICITY_PROFILES`、`resolveFabricElasticity`、`RestraintPair`（支持骨-骨与骨-世界锚点）；`LiveRigController._applyClothPoseRestraints` 已区分交互 IK（2-bone 硬拉停）与非 IK 双腿约束（单调二分 `_swingBilateralLegPairTowardPelvisDown`，精度 `< 0.05 mm`）；
  - `detectSittingAndLapContext` 已修复一字马误判坐姿（骨盆前向 `+Z` 有符号点积 + `< 55°` 双腿夹角门控）。
- **`#065` 实测踩坑红线（`#064` 务必避开）**：
  1. **严禁**再对封闭裙筒做纵向解析压扁（会导致一字马“水平纸片化”），也**严禁**关闭/衰减 `#057` 单侧腿部外推（前/后壁分落腿两侧会导致 `maxPen = 0` 假绿但三角面被大腿横穿）。`computeExtremeSkirtRideUpParams` 与 `computeLimbEscapeGate` 目前仅作向后兼容 no-op 导出保留。
  2. **三维穿壁硬门禁**：评估半褪/大动作穿模时请复用 `Tests/test_cloth_pose_restraint_065.py` 中的 **Möller–Trumbore 骨骼中轴线段 × 裙面三角求交**检查（确保 `pierceCount === 0`），不要只看顶点 `maxPenetrationM`。
  3. **默认约束态协同**：`#065` 已为穿好态封闭裙装开启周长分级硬拉停（`pencil < a_line/dress < pleated_long`，手动 `hem_lift >= 0.45` 自动释放），半褪 `knee_ankle`/`mid_thigh`/`arm_crook` 已自动挂约束对；`#064` 的「单腿挂挂（Dominant-Leg Lock）」仅在 **反向约束关闭（`restraintEnabled = false`）或强制超限** 时触发，默认态继续优先保持构图。
  4. **性能测试注意**：`Tests/test_pose_agnostic_limb_lifting_057.py` 与 `Tests/test_garment_overhaul_p2_055.py` 存在 `<= 4.0 ms` 预算门禁，不要与无头 Chrome 并行争抢 CPU，应单独运行。
  5. **未变红线**：严守 `web/player.js` **46** 具名导出、`window.ZoetropeStage` **34** 冻结方法、`window.ZoetropeClothRestraint` **11** 冻结方法、Pass 1 `<= 8` 采样器、`staticVao <= 16` 属性。

## 实机截图补充需求（Item 4 升级：半褪大抬臂袖身防断离重锚定）
- **复现场景**（主对话实机截图）：小安穿 `top_puff_sleeve` 处于 `half_off / arm_crook`（双肩半褪至手肘）时高举左臂 `~125°`，由于 `#054` 硬骨组隔离（衣身 `100% Spine` / 袖筒 `100% Arm`），下移 `~25 cm` 的左袖绕肩关节旋转被甩出 `~44 cm` 飞到高举左肘上，与胸腰处衣身彻底断成两截。
- **Item 4 双向连续方案（同步覆盖 `top_puff_sleeve` / `top_sailor_blouse` / `outerwear_cardigan`）**：
  1. **小中幅摆臂（`armRaiseDeg < 35°`）**：跨袖窿建立连续共享 `Spine2 ↔ Arm` 重锚定过渡带，消除 `0%/100%` 阶跃拉扯；
  2. **单侧大幅高抬臂（`armRaiseDeg: 35° -> 95°+`，消费 `#065` `PoseClothHints.leftArmRaiseDeg / rightArmRaiseDeg`）**：将该侧已下褪袖筒（`dyNorm < -0.06`）平滑重锚定回归 `Spine2` 躯干系（Sleeve Slip-Off to Spine2）+ 叠加世界 `-Y` 重力垂坠 + 上臂胶囊防穿模外推，使高举侧袖子牢牢连着衣身自然垂挂于腋下/腰侧，垂臂侧仍稳挂臂弯；
  3. **硬视觉验收门禁**：Chrome 对比矩阵（Sheet E3）必须包含 `xiaoan_full` `top_puff_sleeve` `arm_crook` + 左臂高举 `125°` OFF vs ON 特写。

## 验证结论（Exp Phase 3 · 实测双轨证据）
### 1. 质量与功能验证
- **全量跨期自动化单测（零修改既有断言）**：
  - 规范路径全量回归：`Tests.test_exp_garment_gravity_phase3_064` (**6/6, 3.687s**)、`#063` (**5/5, 1.624s** 独立确认)、`#062` (**5/5**)、`#065` (**5/5**)、`#066` (**4/4**)、`#055` (**7/7, 40/40 指标**)、`#057` (**4/4**)、`#058` (**17/17**)、`#041` (**7/7**)、`#060` (**5/5**)、`#045` (**7/7**) —— 共 **72/72 全部通过**（严守 46 exports / 34 `ZoetropeStage` / 11 `ZoetropeClothRestraint` / 4 `ZoetropeGravityExp` / Pass 1 `<= 8 samplers` / `staticVao <= 16` / 零 Top-Level `await` / `#066` `GarmentFitProfile` 零破坏）。
  - 关键量化指标：
    - **截图复现硬门禁（`arm_crook` `half_off=1.0` + 左臂高举 `125.1°` / 右臂 `17.8°`）**：`xiaoan_full` `top_puff_sleeve` 撕裂边（`> 8 cm`）**`22 -> 0`**、最大袖窿边长 **`7.02 cm -> 0.82 cm`（`-88.3%`）**、左袖离身距 **`38.88 -> 12.09 cm`**；`kaelina_curvy` **`42.19 -> 11.91 cm`**；`top_sailor_blouse` 撕裂边 **`8 -> 0`**；`outerwear_cardigan` **`44.24 -> 12.71 cm`**；右袖独立保持挂在右肘臂弯；
    - **四段下装重锚定 & 离地脚踝偏垂**：`mid_thigh` 抬膝 `UpLeg` 跟踪误差 **`132.85 mm -> 16.16 mm`（8.2× 改善）**；抬脚 `35 cm` 时 `knee_ankle` 向 `-Y` 垂落 **`27.23 mm`**（着地脚保持 `0.000 mm`）；
    - **Dominant-Leg Lock**：关闭 `#065` 约束做 `144°` 劈叉时，跨腿拉丝跨度 **`134.69 cm -> 55.09 cm`**、最大边长 **`21.94 cm -> 5.37 cm`（4.1× 改善）**；开启 `#065` 约束时 `dominantLegLockT = 0.0` 完整保留双腿构图；
    - **Class B XPBD `halfOff` 解冻**：`mid_thigh` 抬膝 `62°` 与俯身 `60°` 双角色 Möller–Trumbore 三维穿壁 **`pierceCount === 0`**、稳态步耗 `2.1–2.2 ms <= 2.5 ms`、静止休眠 `rms = 0.0`。
- **无头 Chrome WebGL2 视觉回归（主代理逐张目视审查）**：
  - 命令：`.venv/bin/python Tests/visual_regression_harness.py --out-dir .../p64_visual_qa --sheets D,E3 --static-pose-rms`（`--no-static-pose-rms`）
  - 实测结果：`console_errors = 0`, `failed_requests = 0`；Sheet D 默认关闭基线零退化；Sheet E3（`sheet_gravity_exp_p3_ab.jpg`）5 组 A/B 对比全部目视通过——`E3.1` 彻底消除双角色泡泡袖 `arm_crook + L125°` 断离飞天、`E3.2` 水手服/开衫半褪俯身自然垂坠、`E3.3` 半褪至大腿中段抬膝零穿膝、`E3.4` 离地脚踝褶重力偏垂、`E3.5` 关闭约束劈叉根治 1.35 m 跨腿拉丝。

### 2. 交付与产物路径
- 合并改动文件：`web/math3d.js`, `web/live_cloth_gravity_exp.js`, `web/live_cloth_xpbd.js`, `web/live_gbuffer.js`, `Tests/visual_regression_harness.py`（保留 5 份 `.bak.*` 原件备份待验收清理）
- 新增专项单测：`Tests/test_exp_garment_gravity_phase3_064.py`
- Chrome 视觉审图输出：`/Users/kael/.gemini/antigravity/brain/2124a5fe-07b6-4aba-8f93-8e28dd71771a/scratch/p64_visual_qa/sheet_gravity_exp_p3_ab.jpg`

### 实机 IK 截图标靶热修验证（`E3.6` + `#067` 重基底）
- **修复内容**：
  1. 解决水平举臂 `~85°–90°` 左泡泡袖仍悬空脱节：收紧 `armSlip01 = smoothstep(22°, 62°, deg)` 与 `halfOffRamp/dropGate` `[0.15, 0.40]`，在 `Spine2` 局部系加入空袖内收贴腰（`pivX = ±0.155*scaleH`）+ 垂落，并将 `evaluatePoseClothHints` 移至 `_applyAntiPenetrationIK()` 之后。实测水平 `89.1°` IK 下 `half_off = 0.55/0.80/1.00` 左袖与衣身间隙全部收口为 **`-3.1 / -2.2 / -1.7 cm`**（零悬空间隙）。
  2. 解决 `mid_thigh` 左脚外展 `~40°` 右上裙腰拉出两根水平绿刺：彻底删除 `math3d.js` / `live_gbuffer.js` 中 `if (effDownAnchorT > 0.10)` 硬阶跃并拓宽 `midThighAnchorT` 上沿至 `0.64`，补齐脱出侧内收与 `pelvis_hips` 下滑避让，并在 `live_cloth_xpbd.js` 中于 Dominant-Leg Lock 激活时平滑衰减脱出腿上的 `#057` 顶起拉扯（完整保留支撑腿 `#057` 与径向防穿模）。实测 `half_off = 0.45/0.55` + 左脚外展 `41.5°` IK 下 `maxEdge = 2.91 / 2.67 cm`、**尖刺数 `0`**、Möller–Trumbore **`pierceCount = 0`**。
- **验证结果**：
  - 跨期规范路径单测：`#064` **7/7**（新增 `test_07` 同款 IK 硬门禁）、`#063` **5/5**、`#062` **5/5**、`#065` **5/5**、`#066` **4/4**、`#067` **7/7** 全部通过（**33/33**，零 `#067` 回归）；
  - Chrome 实机 `Sheet E3`（含新增 **`E3.6` 同款 IK 拖拽对比**）：`console_errors = 0`, `failed_requests = 0`，目视确认 `E3.6 ON` 左泡泡袖彻底贴腰无缝、`mid_thigh` 绿裙零尖刺零穿模：[sheet_gravity_exp_p3_ab.jpg](file:///Users/kael/.gemini/antigravity/brain/2124a5fe-07b6-4aba-8f93-8e28dd71771a/scratch/p64_visual_qa_rework/sheet_gravity_exp_p3_ab.jpg)。

## 转正与最终验收结论（Graduated to Default ON）
- **转正改动**：
  - `web/live_cloth_gravity_exp.js`、`web/live_cloth_xpbd.js`：`GARMENT_GRAVITY_EXP_DEFAULT` 切换为 `true`；新增 `isGravityExpModuleRegistered()` 守卫。
  - `web/player.js`：`_liveGarmentGravityExpEnabled` 绑定 `GARMENT_GRAVITY_EXP_DEFAULT`（默认开启）。
  - `web/live_gbuffer.js`：`gravExpOn` / `effMaxAmp` 联合 `isGravityExpModuleRegistered()` 门控，保障旧 `/tmp` 沙箱单测（`#055/#057/#058`）bit-identical。
  - `web/index.html`：`#live-gravity-exp-toggle-btn` 默认 `aria-pressed="true">🪶 重力垂坠物理: 开`。
  - `Tests/test_exp_garment_gravity_phase1_062.py` / `Tests/test_exp_garment_gravity_phase2_063.py`：同步更新原实验期默认关闭断言为默认开启。
- **质量验收（双轨）**：
  - `.venv/bin/python -m unittest Tests.test_exp_garment_gravity_phase1_062 Tests.test_exp_garment_gravity_phase2_063 Tests.test_exp_garment_gravity_phase3_064 Tests.test_stage_consolidation Tests.test_stage_ui_slim_060 Tests.test_garment_overhaul_p2_055 Tests.test_cloth_pose_restraint_065 Tests.test_garment_fit_and_tapered_capsule_066 Tests.test_volumetric_skin_compression_067 -v`：全部核心门禁通过（`#062` 5/5、`#063` 5/5、`#064` 7/7、`#055` 7/7、`#041` 7/7、`#060` 5/5、`#065` 5/5、`#066` 4/4、`#067` 7/7）。
  - 视觉验收：Chrome `Sheet E3`（含 `E3.6` 实时 IK 复现）0 console errors / 0 failed requests，且经用户实机验证通过并下达转正指令。
- **交付与清理**：已清理 `#064` 阶段 `.bak` 备份文件，已回收 Phase 3 子代理，知识库规范已沉淀至 `kb/zoetrope_exp_garment_gravity_phase3_and_graduation_064_spec.md`。
