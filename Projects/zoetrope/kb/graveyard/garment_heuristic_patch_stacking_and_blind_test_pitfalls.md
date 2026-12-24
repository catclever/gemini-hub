---
title: 服装变形防坑公墓：九层启发式补丁叠加、代理笼风洞与脱离画面的单测自嗨 (#046/#053–#055)
description: 'Graveyard post-mortem of 6 verified garment deformation anti-patterns:
  9-layer uninformed heuristic patch stacking, k-NN puff-sleeve weights & narrow clavicle
  band, 24x9 proxy cage wind-tunnel & leaked XPBD instances, post-collision maxDist
  pulling cloth back inside body, infinite horizontal seatPlaneY floating-board clamping,
  and blind numeric testing without Chrome visual QA.'
date: '2026-12-24'
---

# 服装变形防坑公墓：九层启发式补丁叠加、代理笼风洞与脱离画面的单测自嗨 (#046/#053–#055)

本记录归档 Zoetrope 服装重构前（`#046` 阶段）及 P0–P2 实测中暴露的 6 条高危反模式，后续任何服装、动作与布料物理开发严禁重犯。

---

## 坑 1：九层互不知情的启发式变形补丁叠加（越修越炸）
- **错误做法**：在 DQS 蒙皮之后连续叠放离线推开、24×9 代理笼、IDW 回映射、Step 5 夹缝投影、坐姿前半球上推掩码、后座折痕偏置、站姿裙摆外推椭球、膝面桥避裙手部 IK 等近 9 层互不知情的局部补丁；每次只为修一个动作穿模就再叠一层。
- **后果**：各层位移方向互相抵消打架，导致待机/坐姿出现爆炸三角形、后裙翻卷、手腕怪异悬空与无法收敛。
- **铁律**：坚持「目标层（形态键 + 方案 B + 唯一重锚定函数）× 修正层（A 档纯 DQS / A+ 档 GPU 紧约束微摆 / B 档受限实网格 XPBD）」两层解耦；禁止在 XPBD 输出后额外叠加多层高模局部修补循环。

## 坑 2：跨空腔欧氏 k-NN 权重迁移 + 过窄锁骨肩头过渡带
- **错误做法**：对远离素体 3.5–4.5 cm 的泡泡袖鼓包与宽裙摆直接用欧氏 k-NN 抄权重，且肩头锁骨过渡带过窄（`u_norm < 0.22`，上限 `0.35`）同时邻接肩带/水手领几乎无锁骨权重。
- **后果**：`#046` 接入锁骨联动抬升 `+20°` 后，抬手瞬间泡泡袖肩头与肩带/水手领出现 `~53°` 剪切阶梯凸起与黑色断缝。
- **铁律**：统一使用 `parts/build_parts.py` 的 BVH 最近点置信门控 + 27 邻域共点缝合并 + Jacobi-PCG 拉普拉斯补全 + 显式骨组白名单 + 加宽锁骨过渡带（`u_norm in [0.0, 0.50]`）。

## 坑 3：24×9 粗糙代理笼 + IDW 回映射引发“风洞感”与陈旧实例泄露
- **错误做法**：用 216 粒子圆柱代理笼加 4 近邻 IDW 映射驱动万级顶点裙摆，无静止休眠，且 `LiveXpbdClothManager` 在换装/隐藏/切换角色时从不清理旧实例，导致 `getStats()` 累积 6 个实例、每帧 33–41 ms，连暂停坐姿第 0 帧也在以 `3.7–9.8` 像素 RMS 持续抖动。
- **后果**：静止坐姿像在风洞里乱飘，且帧耗失控。
- **铁律**：必须使用真实减面网格（焊缝 + 重心嵌入）+ 强阻尼/速度上限 + 静止休眠（`< 2 mm/s` 归零），并在换装、隐藏、切角色时实时调用 `retainActiveKeys` / `pruneExceptPreset` / `deleteByPrefix`。

## 坑 4：在碰撞背挡之后执行硬 `maxDist` 钳位（把布料拽回身体内部）
- **错误做法**：先做肢体/身体胶囊外推，再在子步末尾对所有顶点强制做 `|p - targetPos| <= maxDist` 球面拉回。
- **后果**：当 `outerwear_cloak` 转圈抬臂、`bottom_skirt_pencil` 弯髋或 `sit_idle + hem_lift` 上撩缩小 `maxDist` 时，末尾钳位会把刚推离大腿/手臂的布料**强行反拽进身体内部**（实测穿模高达 `23–52 mm`）。
- **铁律**：`maxDist` 漂移限制必须严格排在最终外背挡碰撞推开**之前**（只约束自由漂移，绝不压倒身体防穿模背挡）。

## 坑 5：对长裙全域应用无限水平 `seatPlaneY`（水平木板悬空）
- **错误做法**：坐姿下对整条裙子所有顶点一律强夹 `y >= seatPlaneY`。
- **后果**：及膝以下百褶长裙（`bottom_skirt_pleated_long`）在膝盖前方也被托成一块僵硬的水平悬空木板；同时忽略过膝袜厚度会导致膝盖顶点透出两粒深色袜点。
- **铁律**：`seatPlaneY` 仅作用于臀后至大腿坐面投影 footprint 内，膝前小腿段由重力与地面 `LIVE_CLOTH_FLOOR_Y_M` 自然垂落；坐姿膝盖/远端大腿需额外叠加 `+5 mm` 过膝袜余量。

## 坑 6：只看单测绿灯不看真实画面 + 私改单测断言过关
- **错误做法**：未跑浏览器实机渲染就以数值单测宣布验收通过，或在单测报失败时悄悄放宽既有测试断言。
- **后果**：“数字全绿、画面全炸”，直到用户打开舞台才发现穿模、泡泡袖畸变与风洞飘动。
- **铁律**：任何视觉/变形任务交付前必须运行无头 Chrome `Tests/visual_regression_harness.py` 并由主代理逐张 `read_file` 审图；严禁未经用户明确批准修改既有单测断言。
