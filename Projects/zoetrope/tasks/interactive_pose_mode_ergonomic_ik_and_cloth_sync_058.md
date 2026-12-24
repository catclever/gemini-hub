---
id: interactive_pose_mode_ergonomic_ik_and_cloth_sync_058
title: Live 2.0 凹动作 2.0：全身人体工学 IK、协作防穿模、布料同步与深度交互升级
status: completed
priority: high
tags:
- live-2.0
- interactive-pose
- ik
- cloth-sync
- ux
session: conversation://d608d672-5dc2-4885-9ae0-86d29877361b
---

# Live 2.0 凹动作 2.0：全身人体工学 IK、协作防穿模、布料同步与深度交互升级

## 任务目标与背景
Live 2.0 凹动作 2.0（Interactive Pose Mode 2.0）全面升级，接入 #046/#048/#055/#057 底座：
1. 全身自然人体工学 IK（web/live_gbuffer.js）：拖重心自动锁脚下蹲（可开关）、8→11 控制点（新增胸腰 chest + 左/右膝 left_knee/right_knee）、歪头 Roll / 扭胯 / 手腕微调 / 踮脚与脚踝自动找平+地面限位、自适应无奇点肘/膝极向量、手动 IK 正式接入 60/40 前臂/手腕扭转分摊、30 指骨 7 套手势预设与握紧滑条。
2. 协作式防穿模与布料同步（web/live_gbuffer.js + web/live_cloth_xpbd.js）：防穿模尊重 userPoleHints、按实际解算骨位绘控制点+进入半球法线平滑贴体防瞬移甩背、补齐肘部穿肋骨/双腿防互穿/3d_anime 头碰撞放大；解除坐姿披风翼面顶起屏蔽、站姿手戳裙摆补张力后护栏。
3. 3D 深度拖拽与工作流闭环（web/live_stage_controller.js + web/ui_bindings.js + web/index.html + web/styles.css + web/asset_manager_controller.js + web/pose_extract_controller.js）：修复非方形视口宽高比、Alt+拖拽/滚轮/滑条 Z 轴前后推拉、按 revZ 深度排序拾取、悬停高亮、双击/右键单点复位、40 步撤销重做、左右镜像与实时对称开关、以及修复 pole_hints 序列化、importLivePose 竞态、#048 精修对齐第 0 帧、存盘自动退出凹动作与切动作清残留。
参考规范：kb/zoetrope_stage_asset_manager_050_spec.md, kb/zoetrope_image_to_pose_colab_048_spec.md, kb/zoetrope_pose_agnostic_limb_lifting_cloth_057_spec.md, kb/graveyard/zoetrope_stage4_animation_and_shader_pitfalls.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **5 套联合单测全绿（`38/38 OK`, `51.795s`）**：
  - `Tests/test_garment_overhaul_p2_055.py` (`7/7`, 40/40 指标绿；`bottom_skirt_pencil` `freeRen99` `1.58–1.66 -> 1.06–1.14`)
  - `Tests/test_interactive_pose_engine_058.py` (`11/11`)
  - `Tests/test_interactive_pose_ui_058.py` (`6/6`)
  - `Tests/test_ik_retarget_grounding_046.py` (`7/7`)
  - `Tests/test_stage_consolidation.py` (`7/7`)
- **`#057` 回归校验 (`Tests/test_pose_agnostic_limb_lifting_057.py`)**：
  - 全 12 用例几何顶起、`thighMaxPenMm = 0.00 mm`、`armMaxPenMm = 0.00 mm`、`rms = 0` 休眠全通过（含 `web/live_cloth_xpbd.js:7122` `!this._anyActiveLimbLift` 守卫修复）；仅 2 次 macOS 瞬时 CPU 抖动读数 `4.07 / 4.86 ms` vs `4.0 ms`。
- **实测修复指标（3 项复测问题）**：
  1. 膝盖拖拽：直腿上拉 `1.1 mm -> 167.1 mm`（自动抬脚屈腿）；屈腿垂拖横摆 `+32.6 mm -> 0.0 mm`；限位回拉死区 `0.3 mm -> 21.7 mm`；滚轮/Z 滑条 `0.000 mm -> 101.7 mm`。
  2. 手部与手腕解耦：点击手球 `4px` 死区（`0.000°`），展开专属 `#live-pose-wrist-section`（`Pitch/Yaw/Roll` + `↺ 仅重置手腕`，隐藏 `rot-a/rot-b`，主重置文案改为 `↺ 重置手部位置`）；微拖跳变 `38.8° -> 0.29°`，上扫最大步长 `99.0° -> 5.34°`，横胸反穿腕扭 `135.7° -> 14.53°`。
  3. 站姿裙摆抖动止血：`_updateCurrentLimbStates` 改用去扭转骨轴 swing 角，消除 `colab_kaelina_standing` 伪 `liftAmt=1.000`（`a_line` `119.95 -> 3.21 mm`、`pleated_long` `99.20 -> 6.03 mm`、`pencil` `110.09 -> 7.00 mm`）；消除 `bottom_skirt_pencil` `mask & 1` 频闪（`idle_breathe` `maxJump` `20.70 -> 1.96 mm`, `rms = 0.231 mm`）。
- **Chrome 实机视觉 QA（`0` console errors）**：
  - `scratch/p58_stage_verify/ui_058_pose_mode_2.png`、`scratch/p58_stage_verify/sheet_058_pose_mode_2.jpg`
  - `scratch/p58_fix_verify/ui_058_wrist_panel.png`、`scratch/p58_fix_verify/sheet_058_bugfixes.jpg`
  - 核验 11 个控制点、手腕独立面板、直腿屈膝上拉、三款裙装站姿与坐姿披风顶起均正常。

### 2. 交付与归档痕迹（Delivery Trace）
- **合并文件**：
  - `web/live_gbuffer.js` (`320,169 B`), `web/live_cloth_xpbd.js` (`302,746 B`), `web/index.html` (`101,733 B`), `web/styles.css` (`82,715 B`), `web/live_stage_controller.js` (`110,917 B`), `web/ui_bindings.js` (`66,788 B`), `web/asset_manager_controller.js`, `web/pose_extract_controller.js`, `web/player.js`（严守 `46` 具名导出与 `34` 个冻结 `ZoetropeStage` 方法）
  - `Tests/test_interactive_pose_engine_058.py` (`80,044 B`), `Tests/test_interactive_pose_ui_058.py` (`53,965 B`)
- **备份目录**：`scratch/p58_premerge_backups/`、`scratch/p58_fix_backups/`
- **预览服务**：`http://127.0.0.1:18090/`（`stage` 运行中，已加载最新静态文件）
- **知识库归档**：`zoetrope_interactive_pose_mode_2_058_spec.md`
- **遗留转交项**：`colab_kaelina_standing` 下垂手手指（`bodySurfaceProxy` vert `2867`, `n=-X`）与大腿外侧（vert `3915`, `n=+X`）反向法线夹心导致的约 `7–9 mm` 侧裙微抖属底层布料碰撞架构问题，已转交 [服装物理垂坠机制分析](conversation://2124a5fe-07b6-4aba-8f93-8e28dd71771a) 统一处理。
