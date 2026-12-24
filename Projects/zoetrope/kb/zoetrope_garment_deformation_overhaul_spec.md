---
title: Zoetrope 服装变形系统架构规范：稳健权重迁移、三档物理分流与受限实网格 XPBD (#053–#056)
description: '#053-#056 Garment Deformation Overhaul V3 architecture: preserved Target
  Layer (baked cloth_morphs + Plan B zoned blend + unified math3d.js host-bone re-anchoring),
  offline robust Laplacian weight transfer & widened clavicle shoulder transition,
  3-tier physics (Class A pure DQS, Class A+ GPU damped puff-sleeve sway, Class B
  welded real-mesh constrained XPBD with LRA/bodySurfaceProxy/hand-indent/sleep/pruning),
  and mandatory Chrome visual QA.'
date: '2026-12-24'
---

# Zoetrope 服装变形系统架构规范：稳健权重迁移、三档物理分流与受限实网格 XPBD (#053–#056)

## 1. 总体分层架构（「目标层」×「修正层」）

```text
目标层（严格保留 #031/#032/#034/#037/#043 常数与契约）：
  离线物理布料形态键 (.npz) -> 方案 B 分区互斥混合 -> 统一宿主骨骼重锚定 (web/math3d.js) -> 52 骨 DQS 蒙皮
                                                                                                   |
修正层（按服装拓扑严格三档分流，绝不叠加互不知情的启发式修补）：                                       v
  - A  档（贴身层：裤装/短裤/内衣/修身上衣/开衫/袜履）：纯 DQS + #030 级联间隙 + 14 胶囊安全网 (staticVao, hasSkin=1)
  - A+ 档（泡泡袖/水手领等局部立体装饰）：GPU staticVao 保留 + 左/右上臂二阶阻尼弹性微摆 (<= 2.2 cm, 静止归零)
  - B  档（悬垂布料：裙装/连衣裙腰下裙摆/披风）：焊缝减面真实网格受限 XPBD + 重心嵌入 + 动态 VBO (xpbdVao)
```

### 模块无环依赖铁律（DAG）
- `web/math3d.js` → `web/live_cloth_xpbd.js`（零 DOM/WebGL 依赖） → `web/live_gbuffer.js` → `web/live_stage_controller.js` / `web/wardrobe_controller.js`。
- 严禁 `live_cloth_xpbd.js` 反向 import `live_gbuffer.js`；所有共享宿主骨骼重锚定公式（`computeHostBoneReanchorWeights`、`packReanchorDualQuats`、`computeReanchoredSkinnedTargetDqsJS`）唯一维护于 `web/math3d.js`，保证 GLSL / JS 镜像 / XPBD 误差 `< 1e-4 m`。
- 始终遵守 Pass 1 片元着色器 `<= 8` 采样器预算、`<= 4` 归一化蒙皮权重、零每帧 GC 分配。

---

## 2. 离线蒙皮权重：统一稳健权重迁移求解器（P1 `#054`）

核心实现：`parts/build_parts.py`（`robust_transfer_weights_with_inpainting`、`build_garment_skin_constraints`、`compute_clavicle_shoulder_cap_weight`、`compute_lateral_shoulder_ridge_clavicle_alpha`）。

1. **可信表面重心照抄**：以素体 BVH 最近点重心插值替代欧氏 k-NN，仅当 `closest_dist <= dist_threshold`（上衣/袖 `0.024 m`、裙/下装 `0.028 m`、开衫 `0.034 m`）且 `dot(v_norm, closest_normal) >= 0.25` 时记为 Dirichlet 锚点。
2. **共点缝合并与拉普拉斯补全**：27 邻域空间哈希合并共点 UV 缝（`1e-5 m`）确保 `x=0` 中缝连续；泡泡袖鼓包、外张裙摆与游离饰件沿服装真实拓扑边通过 Jacobi-PCG 拉普拉斯热扩散（`L_ff W_f = -L_fa W_a`）平滑补全，输出严格 top-4 归一化权重（`0` 零权重顶点）。
3. **内置 4 大显式骨组白名单约束（照抄与补全全程强制）**：
   - 有袖上衣衣身/肩带/领片严格禁止 `ALL_ARM_BONES`（`0` 串扰），袖筒严格禁止 `TORSO_CORE_BONES`（`0` 串扰）；
   - 加宽袖山锁骨过渡带至 `u_norm in [0.0, 0.50]`，并在肩带与水手领翼引入外侧锁骨联动权重，彻底消除 `#046` 锁骨抬升 `+20°` 时的肩头阶梯断层与领袖黑缝；
   - 裤装/短裤保持左右腿与裆部隔离；
   - 单筒裙摆中缝跨 `x=0` 跳变 `max_dw < 0.08`。
4. **导出与形态键对齐铁律**：
   - 增量重导 GLB 时务必显式传入 `--parts ...` 触发 `merge_parts=True`，保护 `xiaoan_full` `anime_head_scale=1.09` 与 `kaelina_curvy` `anime_head_3d` 不被覆写；
   - 修改人体素体后须核对 `assets/parts/cloth_morphs/<preset>/*.npz` 的 `basis_uv_sha256`，失配时重跑 `garments/cloth_sim.py` 对齐以防导出静默降级为 `cloth=False`。

---

## 3. 实时布料与微摆引擎（P2 `#055`）

### 3.1 Class B 真实减面网格受限 XPBD（`web/live_cloth_xpbd.js`）
- **焊缝减面网笼与重心嵌入**：合并 UV 重复顶点并空间聚类为真实表面网笼（`P ≈ 700–1,114 <= 1,800`），提取真实结构边、跨共享边等距弯曲约束与腰头/领口 Dijkstra 测地 **LRA 长程系绳**；高模顶点通过三角形重心增量 `targetRenderPos + fw * baryDelta` 还原，保留 SUBSURF L1 褶裥锐度与 `0.000 mm` 中心缝连续。
- **逐顶点 `maxDist` 与碰撞优先级**：`maxDist[k] = baseMaxDist[k] * (1 - liftFactor[k])` 直接复用统一重锚定与方案 B 分区信号；**`maxDist` 必须严格在碰撞背挡之前执行**，绝不允许把已被肢体推开的顶点反拽回身体内部。
- **两阶段碰撞与身体表面背挡**：`LiveRigController.getBodySurfaceProxy()` 零分配蒙皮 4,502 个躯干+四肢素体顶点（每帧一次共享缓存）；先解算手/前臂胶囊压入（自然压出 `~15 mm` 坐姿裙面凹陷，已彻底退役旧版 `seated_skirt_lap_bridge` 与 `standing_skirt_flare` 避裙手部 IK），再以核心身体胶囊（含坐姿膝盖/过膝袜 `+5.5 mm` 补强）与 `bodySurfaceProxy` 外法线背挡兜底，确保 `0` 穿透大腿。
- **材质手感分化与限域椅面支持**：
  - `bottom_skirt_a_line`：高弯曲刚度 + 高目标回归刚度，廓形挺括；
  - `bottom_skirt_pleated_long`：低目标回归刚度 + 重力主导 + 紧腰头 LRA；`seatPlaneY` 仅作用于臀后至大腿坐面投影区内（`seatFrontDist`），小腿前段自然越过膝盖向下垂落至 `>= LIVE_CLOTH_FLOOR_Y_M (0.012)`，彻底根除水平木板悬空；
  - `bottom_skirt_pencil`：紧身小余量；`dress_camisole_mini`：腰上胸衣硬固定 `freeDrapeWeight = 0`；`outerwear_cloak`：领肩固定、下摆宽余量流动。
- **强阻尼静止休眠与实例生命周期**：姿态静止 `~1.5s`（90 帧）后均方根速度 `< 2 mm/s` 自动进入休眠（步耗 `0.0–0.1 ms`、`static_pose_pixel_rms` 降至 `0.03–0.33`），彻底消灭风洞感；`LiveXpbdClothManager` 接入 `prunePreset` / `pruneExceptPreset` / `retainActiveKeys`，在换装、隐藏、切角色时即时销毁陈旧实例（`instanceCount` 严格等于当前穿着悬垂件数）。

### 3.2 Class A+ 泡泡袖/水手领 GPU 二阶阻尼微摆（`web/live_gbuffer.js`）
- 保持 `isXpbdHangingClothPart("top_puff_sleeve") === false` 与 `staticVao`（`hasSkin = 1.0`）不变；
- `LiveRigController` 维护左/右上臂二阶临界阻尼弹簧（`omega = 16.0, zeta = 0.86`，瞬移/切动作自动清零，幅值硬限 `<= 2.2 cm`，静止 `0.8s` 衰减归零），在 Pass 0 顶点着色器经由手臂权重与泡泡袖鼓包径向带 `[0.125*sc..0.245*sc]` 叠加，并位于 14 胶囊外推之前。

---

## 4. 强制视觉回归与验证红线
- 任何权重或布料引擎改动必须执行无头 Chrome WebGL2 回归矩阵：
  `.venv/bin/python Tests/visual_regression_harness.py --out-dir <scratch_dir> --sheets A,B,C,D --static-pose-rms`
  （Sheets A 泡泡袖/上装、B 裙摆/披风、C 坐姿动态与暂停静止 RMS、D 撩起/半褪/褪至脚踝），且交付前主代理必须逐张 `read_file` 目视审查全部拼图；
- 严禁未经用户明确批准修改既有单测断言。
- 后续动作无关的「通用肢体顶起布料机制（披风抬手顶起 + 裙摆抬腿顶起）」已单列为 `#057`（`pose_agnostic_limb_lifting_cloth_057`）。
