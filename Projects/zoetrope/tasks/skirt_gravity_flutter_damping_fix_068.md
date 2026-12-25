---
id: skirt_gravity_flutter_damping_fix_068
title: 修复重力垂坠默认开启后的裙摆 30Hz 风吹闪动抖动
status: completed
priority: high
tags:
- cloth-physics
- xpbd
- bugfix
session: conversation://2124a5fe-07b6-4aba-8f93-8e28dd71771a
---

## 根因定位
`#064` 转正默认开启后，裙摆在微倾站姿（`colab_kaelina_standing`）、`walk_casual`、`sit_idle` 过渡帧及半褪（`half_off`）解冻状态下出现 30 Hz 高频“风吹闪动”，根因为三处耦合：
1. `web/live_cloth_gravity_exp.js` (`evaluateHostPlumbState`) 中 `outState.gravityScale` 未按 `tiltWeight` 平滑过渡，骨盆倾角越过 `2.0°` 死区瞬间重力阶跃跳变 `+12%~+18%`；且 `sitGate` 在 `sitFactor = 0.263`（`sit_idle` 第 4 帧）仍触发单帧铅垂脉冲。
2. `web/live_cloth_xpbd.js` 后子步几何投影（`_solveSparseTensilePass` / LRA / `maxDist` / `_solvePostTensileCoreGuard`）移动 `pos` 时未同步 `prevPos`，向下一帧注入虚假 Verlet 速度，叠加碰撞 `0.85` 弹跳在 `gravityExp` 激活态与半褪解冻态下形成 30 Hz 自激抖动环。

## 修复内容
- `web/live_cloth_gravity_exp.js`：将 `outState.gravityScale` 改为 `1.0 + (profile.gravityScale - 1.0) * outState.tiltWeight` 连续平滑过渡，并收紧 `sitGate = 1.0 - smoothstep(0.05, 0.22, sitFactor)` 消除 `sit_idle` 第 4 帧单帧脉冲。
- `web/live_cloth_xpbd.js`：新增零 GC 预分配缓冲 `this.prePostPos`，在 `expDynamicsActive`（铅垂激活 / 半褪或撩起解冻）下将最终碰撞吸收系数提升至 `0.98` 并同步后子步几何投影位移至 `prevPos`，同时对 `expHalfOffUnfreeze` 增加平滑速度阻尼，同时完整保留直立态与 `OFF` 基线 `0.000 mm` 恒等。

## 验证结论
- 数值降噪实测：`idle_breathe (half_off=0.55)` `bottom_skirt_a_line` 帧间峰值位移 `10.85 → 1.49 mm`（降 7.3x）、30 Hz 振荡顶点 `1584 → 189`（降 8.4x）；`colab_kaelina_standing` `bottom_skirt_pleated_long` 振荡顶点 `815 → 65`（降 12.5x）、`rmsMean 0.082 → 0.049 mm`；`sit_idle` 第 4 帧与基线偏差 `68.0 → 0.000 mm`。
- 单元测试：`.venv/bin/python -m unittest Tests.test_exp_garment_gravity_phase1_062 Tests.test_exp_garment_gravity_phase3_064 -v` 全部通过（`#062` 5/5、`#064` 7/7），且 `#065`（5/5）与 `#055`（7 项功能门禁 40/40）零回归。
