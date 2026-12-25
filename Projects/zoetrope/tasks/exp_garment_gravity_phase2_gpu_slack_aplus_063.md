---
id: exp_garment_gravity_phase2_gpu_slack_aplus_063
title: 实验 Phase 2：Class A+/A 免重烘焊接松弛场与 GPU 重力稳态垂坠
status: completed
priority: medium
tags:
- experiment
- garment-gravity
- gpu-shader
- class-aplus
- live-2.0
session: conversation://2124a5fe-07b6-4aba-8f93-8e28dd71771a
---

# 实验 Phase 2：Class A+/A 免重烘焊接松弛场与 GPU 重力稳态垂坠

## 任务目标与背景
独立实验 Phase 2（承接 Phase 1 `#062`，保持实验开关隔离与零重烘 `.glb`，并合入 Class A 极端姿态防撕裂/防穿模治理）：
1. **免重烘焊接松弛场**：加载期焊接计算跨 UV 缝 `0.000 mm` 一致的逐顶点松弛场 `a_slack`（占用 `staticVao` 空余 `location 14`，零每帧 CPU 循环，兼容内置 29 件及 `#050/#051` 自定义服装）。
2. **Class A+ GPU 重力稳态垂坠**：泡泡袖二阶阻尼弹簧引入姿态重力残差稳态平衡偏移 `x_grav = c_sag * Δg_pose`（手臂平举/俯身停止后保持自然下垂稳态而非归零），并将覆盖面扩展至水手衫大方领后翼、胸前领结与衣摆。
3. **Class A 贴身层与管状层松弛协同**：修身上衣、内衣、阔腿长裤/短裤复用同一松弛场与同向单调分层保距（贴体区 `slack=0` 紧致纯 DQS，阔腿裤口/下摆按材质档位随 `Δg_pose` 微垂 + 14 胶囊外推）。
4. **【新增合入】极端关节折叠凹槽平滑外推（Crease-Safe Smooth-Min Pushout）**：
   - 将 GPU Pass 0 顶点着色器中 Class A 的 14 胶囊顺序径向硬推升级为**关节折叠角感知的平滑混合外推**；
   - 当髋屈 `> 110°`（抬腿过头、一字马）或深屈膝时，在腹股沟/腘窝多胶囊重叠凹槽内平滑阻尼相互冲突的反向法线推开，根治相邻顶点被推向相反方向导致的锯齿折叠撕裂，同时保持外侧皮肤零穿模。
5. **【新增合入】极端姿态动态层间保距与裆部中线 DQS 对齐校验**：
   - 在极端屈髋/劈叉折叠区按关节折叠角单调微增 `u_layerClearanceBias`（与 `#030` 级联壳层同向），防止内衣/底裤边缘反穿短裤或长裤；
   - 核查 Class A 裤装/短裤/底裤在裆部中线的 DQS 双四元数最短路径符号一致对齐，防止双腿大幅反向旋转时中线坍缩。

设计蓝图：`~/.gemini/Projects/zoetrope/design/tentative/2026-12-24_exp_garment_gravity_drape_plan.md`（来源会话 `conversation://2124a5fe-07b6-4aba-8f93-8e28dd71771a`，极端姿态合入讨论 `conversation://402a8dcf-1022-4310-a8dc-d77008286e13`）

## 实施要点
- 核心模块：`web/live_gbuffer.js`（`LIVE_GBUFFER_VERT_SRC`、`staticVao` `location 14`、`LiveRigController` 折叠角/重力残差传递）、`web/live_cloth_gravity_exp.js`、`web/math3d.js`
- 架构守卫：严守 Class A 不被 XPBD 污染、Pass 1 片元采样器 `<= 8`、`staticVao` 属性 `<= 16`、跨 UV 缝连续误差 `< 0.1 mm`、默认关闭态零回归。

## 交付验收清单
- [ ] 加载期焊接 `a_slack`（`location 14`）与 Class A+/A GPU 重力稳态垂坠实现
- [ ] Class A 14 胶囊折叠凹槽平滑外推（Crease-Safe Smooth-Min）+ 动态层间保距 + 裆部 DQS 对齐校验
- [ ] 自动化单测 + 无头 Chrome 视觉矩阵（Sheets A/B/C/D 零退化 + 极端屈髋/劈叉 Class A 对比目视验收）

## 验证结论（Exp Phase 2 · 实测双轨证据）
### 1. 质量与功能验证
- **全量自动化单测（零修改既有断言）**：
  - 命令：`.venv/bin/python -m unittest Tests.test_exp_garment_gravity_phase2_063 Tests.test_exp_garment_gravity_phase1_062 Tests.test_garment_overhaul_p2_055 Tests.test_pose_agnostic_limb_lifting_057 Tests.test_interactive_pose_engine_058 Tests.test_interactive_pose_ui_058 Tests.test_stage_consolidation Tests.test_stage_ui_slim_060 Tests.test_arm_dqs_and_weights_045 -v`
  - 实测结果：**57/57 一次性全部通过（`39.252s`）**（`#063` 5/5、`#062` 5/5、`#055` 7/7 40/40 指标、`#057` 4/4、`#058` 17/17、`#041` 7/7、`#060` 5/5、`#045` 7/7；零 Top-Level `await`、46 exports / 34 冻结 API / Pass 1 `<= 8 samplers` / `staticVao` `location 14 <= 15`）。
  - 关键数值指标：
    - `buildWeldedGarmentSlackField` 跨 UV 缝差异 **`0.000000 mm`**，单件加载期构建 `0.59–3.55 ms`（`top_sailor_blouse` 领翼/领结峰值 `31.99/29.22 mm`，`bottom_trousers` 裤口 `22.0 mm`，严格单调 `inner_top_* 6.7–7.0 mm < top_fitted 11.9 mm`）；
    - Class A+ `_stepAplusArmSway` 水平平举稳态：`OFF = 0.000 mm`，`ON = -13.47 mm`（小安）/ `-14.47 mm`（公主）；
    - 极端关节折叠凹槽 Smooth-Min 外推：腹股沟对向法线对称误差 `> 10 mm -> 0.00000 mm`，碰撞体顺序敏感误差 `> 20 mm -> 0.00000 mm`，外侧皮肤 `0.0000 mm` 穿透；极端动态层间保距严格单调 `brief (0.0) < camisole (2.3) < shorts (5.2) < trousers (5.4) < cloak (8.9) mm`；`180°` 一字马/`135°` 高抬腿裆部中线 DQS 零坍缩零 NaN。
- **无头 Chrome WebGL2 视觉回归（主代理逐张目视审查）**：
  - 命令：`.venv/bin/python Tests/visual_regression_harness.py --out-dir .../p63_visual_qa --sheets A,B,C,D,E2 --static-pose-rms`
  - 实测结果：`console_errors = 0`, `failed_requests = 0`；默认关闭态 Sheets A/B/C/D 零退化（静态坐姿 4/4 `0.0–0.1 ms` 休眠，`maxPen = 0.0`）；Sheet E2（`sheet_gravity_exp_p2_ab.jpg`）目视确认 T-pose 泡泡袖自然稳态下坠、俯身/侧倾水手领与阔腿裤口垂坠、双层内搭零透穿，以及 `165°` 一字马与 `130°` 高抬腿下短裤+底裤与长裤腹股沟折叠平滑、零锯齿撕裂、零底裤反穿与零中线坍缩。

### 2. 交付与产物路径
- 合并改动文件：`web/math3d.js`, `web/live_cloth_gravity_exp.js`, `web/live_cloth_xpbd.js`, `web/live_gbuffer.js`, `Tests/visual_regression_harness.py`（保留 5 份 `.bak.*` 备份待验收清理）
- 新增专项单测：`Tests/test_exp_garment_gravity_phase2_063.py`
- Chrome 视觉审图输出：`/Users/kael/.gemini/antigravity/brain/2124a5fe-07b6-4aba-8f93-8e28dd71771a/scratch/p63_visual_qa/sheet_gravity_exp_p2_ab.jpg`
