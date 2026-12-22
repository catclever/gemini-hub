---
id: video_to_action_gvhmr_colab_pipeline_049
title: 动作拓展 Phase 2：短视频单目 3D 动捕闭环（Colab GPU GVHMR + 防抖循环 + 舞台热加载）
status: backlog
priority: medium
tags:
- motion-extension
- video-to-action
- gvhmr
- colab-gpu
- live-2.0
session: null
---

# 动作拓展 Phase 2：短视频单目 3D 动捕闭环（Colab GPU GVHMR + 防抖循环 + 舞台热加载）

## 任务目标与背景
优先级 2 · 短视频单目 3D 动捕闭环（Colab GPU `GVHMR` + 可选 `WiLoR` 手部 → Zoetrope 24 FPS 52 骨连续动作库）：
1. Colab GPU 视频动捕管线（遵循 `colab-usage` SOP，GPU VM 内零 rclone、用完即 `stop` 验证 0.00/hr）：处理 3–15s MP4/MOV 参考视频，运行 `GVHMR` 世界坐标人体运动恢复（重力对齐全局盆骨轨迹 + 脚部接触判定，根治滑步与镜头晃动漂移），可选叠加 `WiLoR` 补齐 30 根手指骨，输出逐帧 SMPL-X 旋转与盆骨轨迹 JSON。
2. 本地后处理与动作清洗管线（`actions/importers.py` + `actions/anti_penetration_ik.py`）：重采样至 24 FPS、One-Euro/Savitzky-Golay 时序防抖滤波、A-Pose 静息系共轭重定向、前臂扭转分摊、防穿模 IK、脚踝/脚尖锁地以及可选「首尾 12 帧 SLERP 无缝循环」合成。
3. 舞台接入（复用 Phase 1 `server.py` + `web/` 动作导入/管理面板）：支持导入视频动捕结果、预览调节循环/呼吸/手型预设并一键持久化到 `assets/actions/`，双角色零烘焙通用。
前置依赖：`image_to_pose_colab_extraction` 闭环落地。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
