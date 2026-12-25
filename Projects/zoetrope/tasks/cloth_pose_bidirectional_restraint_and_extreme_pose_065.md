---
id: cloth_pose_bidirectional_restraint_and_extreme_pose_065
title: 动作×服装双向张力约束、可控弹力与极限姿态防撕裂引擎
status: completed
priority: high
tags:
- cloth-physics
- pose-restraint
- extreme-pose
- xpbd
- ik
- live-2.0
session: conversation://402a8dcf-1022-4310-a8dc-d77008286e13
---

# 动作×服装双向张力约束、可控弹力与极限姿态防撕裂引擎

## 任务目标与背景
排期前置：`#064`（Exp Phase 3 半褪重锚定）的直接上游前置底座（来源讨论 `conversation://402a8dcf-1022-4310-a8dc-d77008286e13`）。

解决动作引擎升级（`#048` / `#058` 释放接近 180° 无限制髋/腿自由度）后，一字马、抬腿过头等夸张动作以及大幅度动作叠加衣物褪下引发的撕裂与穿模问题；确立「方案 2（构图优先 + 克制可控弹力）× 方案 3（核心：通用骨骼双向张力约束，未来直接复用为捆绑/束缚系统底座）」统一架构：

1. **A · 动作→服装遥测（`PoseClothHints`）+ 一字马误判坐姿修复**：
   - 修复 `web/live_cloth_xpbd.js` `detectSittingAndLapContext` 使用无符号水平投影 `hypot(vL.x, vL.z)` 导致横叉/竖叉一字马误飙高 `sitFactor` 并激活假椅面/前倾变形的缺陷，改为骨盆前向 `+Z` 有符号投影 + 双腿夹角门控（`< 55°`）；
   - `LiveRigController` 每帧零 GC 输出 `PoseClothHints`（`legSplitDeg`、左右腿抬升角 `leftLegLiftDeg`/`rightLegLiftDeg`、支撑腿判定 `supportLeg`、髋/肩折叠角、`isInverted`），供本任务与 `#063` / `#064` 统一消费。

2. **B · 核心机制（方案 3）：通用骨骼双向张力约束求解器（硬拉停，兼容未来捆绑系统）**：
   - 抽象与具体服装解耦的通用约束对协议 `RestraintPair`：`{ boneA, boneB, worldAnchor?, maxDistM, elasticityRatio, stiffness, mode, sourceId }`；
   - **当前服装自动挂载**：下装 `knee_ankle` 自动注册 `(LeftFoot, RightFoot)` 束缚对、`mid_thigh` 注册 `(LeftKnee/UpLeg, RightKnee/UpLeg)`、紧身铅笔裙注册跨步限位、上衣 `arm_crook` 注册臂弯束缚；
   - **未来捆绑/束缚零改动扩展**：绳索/手铐/脚镣/缎带/环境锚点只需声明同一套约束对（双腕背后、腕-踝、腕-腰、肢体-世界锚点等，并将 `elasticityRatio` 设为 `0.00–0.02` 近乎刚性）即可直接驱动动作反向限制；
   - **交互手感：硬拉停（Anchor-Clamped Hard Stop）**：在 `LiveRigController.evaluate()` 的 `_applyUserLimbIK` 与 `_applyAntiPenetrationIK` 之间执行距离约束投影——交互拖拽单侧肢体超过 `maxDistM = restDist * (1 + elasticityRatio)` 时直接硬限位拉停（明确呈现“被勒住拖不动”的手感，绝不做无控制的四肢联动乱拽）；非交互静态动作播放 / `#048` 外部参考图姿态导入时支持按质心对称投影或通过 `restraintEnabled` 一键开关解除束缚；
   - **架构守卫**：纯数据契约注入，严守单向 DAG（禁止 `live_cloth_xpbd.js` 反向 import `live_gbuffer.js`）。

3. **C · 有限可控弹力参数（方案 2 · 构图优先）**：
   - 引入克制、可配置的材质/全局弹力系数 `fabricElasticity`（按材质档位默认克制，避免橡皮筋式拉长：捆绑/刚性 `0.00–0.05`、铅笔裙/牛仔 `0.06–0.12`、常规棉/百褶裙 `0.12–0.20`、针织高弹 `0.20–0.28`，并支持参数调节）；
   - 在 `L <= L_rest * (1 + fabricElasticity)` 范围内优先维持“套在腿上/束缚态”的完整构图，紧绷但不撕裂。

4. **D · Class B 极限姿态超限安全兜底（动态上滑退让 + 肢体脱出 + 防穿隧扫掠）**：
   - 针对非束缚态裙装（如 `worn` 态抬腿过头、一字马）或主动关闭反向约束后超出弹力上限的场景：
     - 目标层衰减裙摆中下段跨腿 `50/50` DQS 拉扯并平滑切入**动态上滑退让（Dynamic Ride-Up）**；
     - `#057` 修正层基于腰头 LRA 测地可达距离引入**肢体脱出（Limb Escape）**门控，高抬腿远端超出裙摆物理长度时有序解除顶起绑定，让腿从裙口外侧自然探出，根除 LRA vs 碰撞死锁撕裂；
     - 将 `#057` 扫掠热启动扩展为单帧肢体角位移 `> 12°` 自动触发的帧间自适应扫掠子步，防止快速大动作穿隧。

5. **验证红线**：
   - 严禁在 XPBD 输出后叠加多层互不知情的局部补丁，严禁碰撞后 `maxDist` 反拽，维持 Pass 1 `<= 8` 采样器与静止 `0.0 ms` 休眠；
   - 自动化单测（覆盖一字马 `sitFactor == 0`、硬拉停束缚限位、未来自定义双腕/腕-腰约束对通用性、弹力区间与超限上滑/脱出）+ 无头 Chrome WebGL2 极端姿态（一字马、抬腿过头、脚踝半褪束缚）视觉矩阵逐张目视审图。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（#065 · 双轨实测证据）
### 1. 质量与功能验证
- **全量自动化单测（零修改既有断言，兼容并发合入的 `#063`）**：
  - 联合回归命令：`.venv/bin/python -m unittest Tests/test_cloth_pose_restraint_065.py Tests/test_exp_garment_gravity_phase2_063.py Tests/test_exp_garment_gravity_phase1_062.py Tests/test_pose_agnostic_limb_lifting_057.py Tests/test_interactive_pose_engine_058.py Tests/test_stage_ui_slim_060.py Tests/test_stage_consolidation.py -v` -> **`42/42 OK (25.721s)`**（`#065` 5/5、`#063` 5/5、`#062` 5/5、`#057` 4/4、`#058` 11/11、`#060` 5/5、`#041` 7/7）。
  - 独立 P2 性能门禁命令：`.venv/bin/python -m unittest -v Tests/test_garment_overhaul_p2_055.py` -> **`7/7 OK, 40/40 指标 (14.458s)`**。
  - **总计 49/49 全部通过**；严守零顶层 `await`、单向 DAG、`web/player.js` 46 exports / `ZoetropeStage` 34 冻结方法 / `ZoetropeClothRestraint` 11 冻结方法、Pass 1 `<= 8` 采样器、`staticVao` 15 `<= 16` 属性。
- **关键实测数值**：
  - **一字马坐姿误判修复**：`sit_idle` 保持 `sitFactor = 1.000`，`160°–170°` 横叉/竖叉与 `145°–150°` 抬腿过头 `sitFactor = 0.000`；
  - **双向硬拉停约束与捆绑通用性**：`knee_ankle` 侧拖脚部硬拉停误差 `< 2 mm`（支撑脚漂移 `< 1 mm`），`elasticity` `0.02` vs `0.25` 精确比例生效，紧身铅笔裙常规抬膝/侧抬 `clampedCount = 0`、`140°` 劈叉精准硬拉停；自定义捆绑对 `(LeftHand, RightHand)` / `(LeftHand, Spine2)` / `(LeftHand, worldAnchor)`（`elasticity=0.01`）全部 `< 2 mm` 精确硬拉停；
  - **Class B 极限防撕裂 & 防穿隧**：双角色 × 三款裙装 `160°` 一字马 / `145°` 抬腿过头全部 `0` NaN、`maxPenetrationM = 0.00–1.27 mm`、`p95Stretch = 1.029–1.190`（基线 `1.190–2.432`），`a_line`/`pencil` 极端拉伸峰值由 `2.27–3.72` 降至 `1.26–1.52`；单帧 `40°` 快踢自动触发自适应扫掠子步（`substeps >= 5`）；静止休眠 `rmsSpeed = 0.0`。
- **无头 Chrome WebGL2 视觉回归（主代理逐张高分辨率目视审查）**：
  - 命令：`.venv/bin/python Tests/visual_regression_harness.py --out-dir /Users/kael/.gemini/antigravity/brain/402a8dcf-1022-4310-a8dc-d77008286e13/scratch/p65_visual_qa --sheets A,B,C,D,R --static-pose-rms`
  - 实测结果：`console_errors = 0`, `failed_requests = 0`；Sheets A/B/C/D（含静态坐姿 4/4 `0.0–0.1 ms`、`maxPenM = 0.0`）零退化；Sheet R（`sheet_cloth_restraint_065.jpg`）目视确认 `170°` 横叉 A 字裙/百褶长裙自然上滑/垂地零撕裂、`145°` 抬腿过头肢体自然脱出、紧身铅笔裙 ON 硬拉停 vs OFF 上滑对比、`knee_ankle` 侧拖硬拉停零拉丝、自定义双腕手铐束缚精准合拢。

### 2. 交付与产物路径
- 新增纯 ES 核心与单测：`web/live_cloth_restraint.js`、`Tests/test_cloth_pose_restraint_065.py`
- 三方无损合入文件（完整保留 `#063` 改动与 `.bak.*` 备份，并另存 `.bak_065.*` 备份待验收清理）：`web/live_cloth_xpbd.js`, `web/live_gbuffer.js`, `web/live_stage_controller.js`, `web/player.js`, `web/ui_bindings.js`, `web/index.html`, `Tests/visual_regression_harness.py`
- Chrome 视觉审图输出：`/Users/kael/.gemini/antigravity/brain/402a8dcf-1022-4310-a8dc-d77008286e13/scratch/p65_visual_qa/sheet_cloth_restraint_065.jpg`（及同目录 Sheets A/B/C/D）

### 3. R2 方案 A 零穿壁返工验收（修复初版 Sheet R 劈叉/高抬腿穿墙问题）
- **根因修正**：
  - 废除初版 `computeLimbEscapeGate` 关闭 `#057` 单侧腿部推开的缺陷，修复 `> 90°` 高抬腿 `d_world` 法线反向；
  - `computeExtremeSkirtRideUpParams` 改为按真实裙长 `restSkirtLengthM`（移除 `24 cm` 硬上限）区分双腿劈叉全高底边风琴上掀与单腿抬高过头单侧半球底边翻掀，守住封闭裙筒拓扑不变量（腿只从底边裙口露出，绝不穿壁）。
- **新增 Möller–Trumbore 三维穿壁硬门禁**：
  - `Tests/test_cloth_pose_restraint_065.py` 对 4 条骨骼中轴线段（`UpLeg->Leg`, `Leg->Foot`）与最终渲染裙面所有三角做精确求交，双角色 × 三款裙装 × `160°` 劈叉 & `145°` 抬腿过头 **12/12 + 站/坐姿全部 `pierceCount === 0`**、`maxPen <= 1.25 mm`；
  - 独立复测 `Tests/test_pose_agnostic_limb_lifting_057.py` **`4/4 OK (5.817s, avgStepMs 1.92–3.70 ms)`**，`#065/#063/#062/#058` 联合功能全绿；
- **Chrome WebGL2 R2 视觉矩阵复审**：
  - 命令：`.venv/bin/python Tests/visual_regression_harness.py --out-dir /Users/kael/.gemini/antigravity/brain/402a8dcf-1022-4310-a8dc-d77008286e13/scratch/p65_visual_qa_r2 --sheets R`
  - 结果：`console_errors = 0`, `failed_requests = 0`，全部 8 格 `maxPenetrationM = 0.0`；目视确认新图 [sheet_cloth_restraint_065.jpg](file:///Users/kael/.gemini/antigravity/brain/402a8dcf-1022-4310-a8dc-d77008286e13/scratch/p65_visual_qa_r2/sheet_cloth_restraint_065.jpg) 中 A 字裙与百褶长裙在 `170°` 横叉下整圈底边干净上掀堆褶于双大腿上方（零穿侧壁），`145°` 抬腿过头站立侧自然垂坠、抬腿侧底边向上翻掀露出整条高抬腿（零穿前壁），铅笔裙/脚踝半褪/双腕手铐硬拉停均完好。

### 4. R3 方案 B 清理与分级硬拉停定稿验收（彻底消除“纸片化”与高抬腿穿腿）
- **架构净简化**：
  - 彻底删除 `web/live_cloth_xpbd.js` 中 513 行解析压扁变形代码（`_updateLiveExtremeSkirtClearanceBudgets` / `_applyExtremeSkirtTargetDeform` / `tensileOnly` 劈叉压扁），保持 100% 自然立体三维裙摆垂坠；
  - `web/live_cloth_restraint.js` 升级为 **方案 B 全封闭裙装周长分级硬拉停**（严格单调：`bottom_skirt_pencil` < `bottom_skirt_a_line / dress_*` < `bottom_skirt_pleated_long` 膝/踝双段约束），并在用户手动撩裙 `max(frontLift, backLift) >= 0.45` 时自动放行腿部自由度；
  - `web/live_gbuffer.js` 修复双腿非 IK 姿态约束求解器，改用单调二分 `_swingBilateralLegPairTowardPelvisDown`（精度 `< 0.05 mm`，彻底消除宽劈叉大腿反折上翘）。
- **自动化验证与穿壁门禁**：
  - `Tests/test_cloth_pose_restraint_065.py` **`5/5 OK (4.978s)`**：双角色 × 三款裙装 × 160° 劈叉 / 145° 高抬腿 **12/12 `pierceCount === 0`**、`dropRatio = 0.76–1.12`（立体不扁塌）、`a_line`/`pleated_long` 全部 `maxPen = 0.00 mm`；常规站/走/转/坐及 `#057` 65° 抬膝 / 45° 侧抬全部 **`clampedCount === 0`**；`hem_lift = 0.85` 自动放行高踢腿 `>= 105°`；
  - 独立 `#063` **`5/5 OK (1.625s)`**，`#062` `5/5`、`#058` `11/11`、`#060` `5/5`、`#041` `7/7` 全绿。
- **Chrome WebGL2 R3 视觉矩阵复审**：
  - 命令：`.venv/bin/python Tests/visual_regression_harness.py --out-dir /Users/kael/.gemini/antigravity/brain/402a8dcf-1022-4310-a8dc-d77008286e13/scratch/p65_visual_qa_r3 --sheets R`
  - 实测图：[sheet_cloth_restraint_065.jpg](file:///Users/kael/.gemini/antigravity/brain/402a8dcf-1022-4310-a8dc-d77008286e13/scratch/p65_visual_qa_r3/sheet_cloth_restraint_065.jpg)（`console_errors = 0`）：目视确认全部 8 格立体裙摆自然舒展、零纸片化、零穿腿穿壁（`pencil 54.6° < a_line 58.9° < pleated_long 63.9°`、`hem_lift=0.85` 释放踢腿至 `111.1°`、`knee_ankle` 与自定义双腕手铐硬拉停精准零穿模）。
