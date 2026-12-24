---
title: Zoetrope 独立实验方案：全服装垂坠重力机制、穿脱耦合与三层碰撞解耦 (exp_garment_gravity_drape)
date: 2026-12-24
status: tentative_experiment
conversation: conversation://2124a5fe-07b6-4aba-8f93-8e28dd71771a
---

# 全服装垂坠重力机制、穿脱耦合与三层碰撞解耦（独立实验方案）

## 1. 实验目标与安全边界
- **目标**：在不破坏 `#053–#058` 已验收生产链路的前提下，以独立可切换实验（`drapeExpEnabled = false` 默认关闭）验证「全服装世界重力垂坠 × 半褪/撩起有机耦合 × C0/C1/C2 碰撞分层」完整架构，经 Chrome 视觉矩阵 `Sheets A/B/C/D + E` 目视审图达标后再正式转正。
- **物理边界**：
  - 本实验严格聚焦**纯服装体系（Class A / Class A+ / Class B）**；
  - 3D 头发/高马尾（`#036/#038` 一体化 `anime_head_3d.glb` 焊在 `Head` 单骨上）与大狐尾（`tail_fox_fluffy` 实心体积体）属于 **1D 弹簧骨骼链（Spring-Bone Chain）**，不混入薄壳布料实验，后续另立独立任务。
- **架构与性能红线**：
  - 严格遵守单向 DAG：`web/math3d.js` → `web/live_cloth_gravity_exp.js`（零 DOM/WebGL 依赖） → `web/live_cloth_xpbd.js` → `web/live_gbuffer.js` → `web/live_stage_controller.js` / `web/player.js`；
  - Pass 1 片元采样器 `<= 8`、`staticVao` 顶点属性 `<= 16`（最多使用 `location 14`）、跨 UV 缝连续误差 `< 0.1 mm`；
  - 主线程总物理步耗 `<= 2.5 ms/frame`，静止 `~1.5s` 严格收敛休眠（`rmsSpeed < 2 mm/s -> 0.0 ms`）；
  - 严禁私改既有单测断言，默认 `drapeExpEnabled = false` 下全部既有单测与视觉基线 100% 恒等。

## 2. 统一核心原理：姿态重力残差 × 动态面料松弛度 × 三层碰撞
- **姿态重力残差**：$\Delta \mathbf{g}_{\text{pose}} = \mathbf{g}_{\text{world}} - \mathbf{R}_{\text{host}} \cdot (0, -1, 0)$。直立态下 $\Delta \mathbf{g}_{\text{pose}} \equiv \mathbf{0}$，零回归破坏既有立体剪裁、`#030` 级联防穿模、`#034` 撩起与 `#043` 脚踝堆叠。
- **材质分档垂坠刚度矩阵**：
  - `stiff_tailored`（铅笔裙、水手领根部）：$\kappa \approx 0.35$
  - `crisp_pleated`（A 字百褶短裙、水手大方领后翼/领结）：$\kappa \approx 0.62\text{–}0.65$
  - `knit_drape`（晋升 Class B 的 `outerwear_cardigan` 针织开衫、泡泡袖鼓包）：$\kappa \approx 0.78$
  - `soft_flowy`（百褶长裙、吊带连衣裙下摆、斗篷）：$\kappa \approx 0.88\text{–}0.92$
  - `unpinned_cowl`（半褪释放的滑肩折带、胸前 U 领、离地脚踝褶）：残差自由垂挂 + 胶囊托举
- **三层正交碰撞分层（C0 / C1 / C2）**：
  - **C0 (`CoreBodySurfaceProxy`)**：修复 `web/live_gbuffer.js` `_buildBodySurfaceProxyCache()` 仅读 `jts[v*4]` 未排序槽位导致手指顶点漏入 `coreFlags=1` 的缺陷，改为遍历全部 4 槽权重求和门控（`wCore(Hips, Spine*, UpLeg, Leg) >= 0.65 && wUpperLimb(Shoulder, Arm, ForeArm, Hand, Fingers*) <= 0.10`），物理剔除非核心顶点，根除 `colab_kaelina_standing` 垂手手指 `-X` 法线与大腿外侧 `+X` 法线夹心微抖；
  - **C1（平滑肢体胶囊层）**：手/前臂交互完全由光滑锥形胶囊承担，加入「窄缝防夹死柔顺限深（Pinch-Gap Compliance）」，手压入深度严禁越过 C0 核心体表安全壳；
  - **C2（环境支撑面）**：保留限域椅面 `SeatFootprint`（绝不重犯无限 `seatPlaneY` 木板坑），扩展通用地面 `FloorPlane` 托举。

## 3. 三阶段实验里程碑
- **Exp Phase 1（底座 + Class B 核心）**：
  1. C0/C1 碰撞分层修复（四槽核心权重门控 + 窄缝柔顺限深，根治 `colab_kaelina_standing` 左裙摆 `7–9 mm` 微抖）；
  2. 新建纯 ES 独立实验模块 `web/live_cloth_gravity_exp.js` + 双轨总开关（`window.ZoetropeStage.setGarmentGravityExpEnabled` / `getGarmentGravityExpEnabled` + UI 轻量开关，默认 `false`）；
  3. Class B 重力铅垂引导目标（绕腰头/领口枢轴按材质分档 $\kappa$ 球面旋转 `targetPos` 向世界 `-Y` 对齐）+ 逐粒子撩起扇区解冻（废除全局 `!hasAnyMorphDeform` 一刀切，前撩时后摆与两侧保持实时 XPBD/LRA/`#057` 肢体顶起）；
  4. `outerwear_cardigan` 在实验模式下晋升 Class B 实网格 XPBD（肩背与袖筒高锚定，左右敞开前襟 + 下摆高自由度 XPBD + 静止休眠）；
  5. 专项 Node/Python 单测 + Chrome 视觉回归（既有 Sheets `A/B/C/D` + 新增 `Sheet E` A/B 重力与微抖对比矩阵）。
- **Exp Phase 2（Class A+ / A GPU 松弛场与重力稳态）**：
  - 免重烘加载期焊接计算跨缝一致 `a_slack`（`location 14`），泡泡袖升级重力稳态平衡点，覆盖水手领后翼/领结与阔腿裤口/衣摆。
- **Exp Phase 3（半褪动态释放 + 下装全链路重锚定 + 转正评估）**：
  - 滑肩/抹胸/开衫半褪位移自动释放动态余量俯身垂挂，`mid_thigh` 大腿段连续重锚定，`knee_ankle` 离地脚踝褶顺 $\Delta\mathbf{g}_{\text{pose}}$ 自然偏垂；汇总全套实测数据决定转正。
