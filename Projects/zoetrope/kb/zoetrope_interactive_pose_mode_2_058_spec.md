---
title: Zoetrope Live 2.0 凹动作 2.0 规范 (#058)
description: '#058 Live 2.0 Interactive Pose Mode 2.0 spec: 11-handle ergonomic IK,
  knee drag fixes, hand/wrist decoupling panel, twist-free limb-lift skirt stability,
  3D depth interaction, undo/redo, symmetry, and verified regression gates.'
date: '2026-12-24'
---

# Zoetrope Live 2.0 凹动作 2.0（Interactive Pose Mode 2.0）规范 (#058)

- **关联任务**：`interactive_pose_mode_ergonomic_ik_and_cloth_sync_058`（已验收结项）
- **核心模块**：`web/live_gbuffer.js`、`web/live_cloth_xpbd.js`、`web/live_stage_controller.js`、`web/ui_bindings.js`、`web/index.html`、`web/styles.css`、`web/asset_manager_controller.js`、`web/pose_extract_controller.js`、`web/player.js`
- **契约守卫**：严守 `web/player.js` 46 个具名导出与 34 个冻结 `ZoetropeStage` 方法不变。

## 1. 全身人体工学 IK（11 控制点）
- 控制点由 8 扩展为 11：`head`, `chest`, `hips`, `left/right hand`, `left/right elbow`, `left/right knee`, `left/right foot`。
- **重心下蹲**：拖拽 `hips` 默认启用自动锁脚下蹲（可开关）。
- **上身与末端**：支持 `chest` 弯折/扭转、`head` 歪头 Roll、踮脚与脚踝自动找平+地面限位、自适应无奇点肘/膝极向量、60/40 前臂/手腕扭转分摊、以及 30 指骨 7 套手势预设与握紧滑条。
- **膝盖拖拽修正**：
  - 直腿上拉自动抬脚屈腿（`1.1 mm -> 167.1 mm`）；
  - 屈腿垂直拖拽使用 `_computePoleVectorFromHintPoint`（基于 hip-foot 轴最近点）消除横摆（`+32.6 mm -> 0.0 mm`）；
  - 消除限位回拉死区（`0.3 mm -> 21.7 mm`）并修复滚轮/Z 滑条标量 `depthDeltaWorld` 自动锁脚（`0.000 mm -> 101.7 mm`）。

## 2. 手部位置与手腕旋转解耦（Option B）
- 手部控制球加入 `4px` 拖拽死区，点击不误触位置偏移（`0.000°`）。
- 选中 `left_hand`/`right_hand` 时展开专属 `#live-pose-wrist-section`（独立 `Pitch`/`Yaw`/`Roll` 与 `↺ 仅重置手腕`，隐藏通用 `rot-a`/`rot-b`，主重置文案切换为 `↺ 重置手部位置`）。
- 修复微拖跳变（`38.8° -> 0.29°`）、上扫步长（`99.0° -> 5.34°`）与横胸反穿腕扭（`135.7° -> 14.53°`）。

## 3. 协作式防穿模与布料同步
- **防穿模与控制点同步**：尊重 `userPoleHints`、按实际解算骨位渲染控制点、补齐肘部穿肋骨/双腿互穿/3d_anime 头碰撞放大，并解除坐姿披风翼面顶起屏蔽。
- **去扭转肢体顶起判定**：`web/live_cloth_xpbd.js` `_updateCurrentLimbStates` 改用去扭转骨轴 swing 角及 `_curLimbSwingQ`，消除轴向扭转站姿（如 `colab_kaelina_standing`）的伪 `liftAmt = 1.000`（`a_line` `119.95 -> 3.21 mm`、`pleated_long` `99.20 -> 6.03 mm`、`pencil` `110.09 -> 7.00 mm`）。
- **站姿铅笔裙频闪与 `#057` 兼容**：`standingProxySkirt = !isCloak && !seated && !this._anyActiveLimbLift && Boolean(bodySurfaceProxy)`（`web/live_cloth_xpbd.js:7122`），同时消除 `idle_breathe` 铅笔裙 `mask & 1` 频闪（`20.70 -> 1.96 mm`）并守住 `#057` 站姿抬腿 `0.00 mm` 穿透。

## 4. 3D 深度交互与工作流闭环
- 支持非方形视口宽高比、`Alt+拖拽`/滚轮/滑条 Z 轴推拉、`revZ` 深度排序拾取、悬停高亮、双击/右键单点复位、40 步 Undo/Redo、左右镜像与实时对称开关。
- 修复 `pole_hints` 序列化、`importLivePose` 竞态、`#048` 精修第 0 帧对齐、存盘自动退出凹动作及切动作清残留。

## 5. 已知边界（转交布料物理架构）
- `colab_kaelina_standing` 中下垂手指（`bodySurfaceProxy` vert `2867`, `n=-X`）与大腿外侧（vert `3915`, `n=+X`）形成的 `3.1 cm` 反向法线夹心会导致侧裙 `7–9 mm` 微抖，建议由布料碰撞层基于 `proxy.coreFlags` 拆分体表与手部胶囊职责（已转交服装物理垂坠专项）。
