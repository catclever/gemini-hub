---
id: image_to_pose_colab_extraction_048
title: 动作拓展 Phase 1：单图提取 3D 姿态闭环（Colab GPU SMPL-X + 呼吸合成 + 舞台微调保存）
status: backlog
priority: high
tags:
- motion-extension
- image-to-pose
- colab-gpu
- smplx
- live-2.0
session: null
---

# 动作拓展 Phase 1：单图提取 3D 姿态闭环（Colab GPU SMPL-X + 呼吸合成 + 舞台微调保存）

## 任务目标与背景
优先级 1 · 单图姿态提取闭环（Colab GPU 高精度 SMPL-X 提取 → Zoetrope 52 骨含手指动作 + 微呼吸 + 舞台精修保存）：
1. Colab GPU 推理工人（通过 `colab` 子代理按 `colab-usage` SOP 运行，严格纯 Python Drive REST v3、不装 VM 内 rclone）：采用 `SMPLer-X` / `CameraHMR` (+ `WiLoR` 手部补强) 从单张照片、Cos 图或二次元立绘提取完整 SMPL-X 3D 骨骼旋转（躯干 + 锁骨 + 头部 + 双手 30 指骨），输出轻量标准 JSON（<50 KB）。
2. 本地后处理与入库管线（依赖 `#046` 修复后的 `actions/importers.py` 静息系共轭）：自动映射到 `zoetrope_mixamo_52` 52 骨，串联 `#046` 前臂/手腕扭转分摊、7 椭球+8 指尖防穿模 IK、脚踝+脚尖双接地锁脚；自动叠合成 48 帧 24 FPS 柔和呼吸循环（支持一键切换纯静态定格），写入 `assets/actions/<action_id>.json` 并热更新 `actions_index.json`。
3. 舞台前端交互与本地桥接（`server.py` + `web/` 动作面板）：新增「图生姿态」导入/保存入口，支持上传单图或直接拖入 Colab 导出的 SMPL-X Pose JSON、在 Live 2.0 舞台即时预览并用现有拖拽控制点精修肢体/头部，一键「保存为自定义动作」永久入库，双角色（小安/公主）零烘焙通用。
前置依赖：`ik_clavicle_twist_retarget_and_grounding_046` 完成合并。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
