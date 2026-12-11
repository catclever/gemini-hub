---
id: action_library_and_realtime_3d_preview_011
title: Stage 4A：接入通用动作库与免烘焙实时 3D 水彩预览出口
status: completed
priority: medium
tags:
- roadmap
- stage-4a
- animation
- realtime-3d
session: conversation://98eb6dab-9429-4bf9-8b77-070f0ae860cf
---

# Stage 4A：接入通用动作库与免烘焙实时 3D 水彩预览出口

## 任务目标与背景
路线图 Stage 4A（通用动作库与免烘焙实时 3D 预览出口）：利用 Stage 1–3 产出的标准绑骨 3D 资产，直接实时驱动无上限动作库，无需预先烘焙动作即可交互预览。

### 核心目标与交付
1. **角色无关的标准骨架动作库接入**：支持导入与重定向 `Mixamo`（`.fbx`/`.bvh`）、`VRoid`（`.vrma`）/ `MMD` 日常小动作（走路、挥手、转圈、托腮、喝茶、坐下）及单目视频提取动作，统一归一化至 Stage 1 标准骨架。
2. **跨体型防穿模修正（Anti-Penetration IK）**：针对抱臂、叉腰、托腮等接触类动作，按当前基模体型表面自动做轻量 IK 外推，避免胖瘦切换时手腕陷入躯干。
3. **免烘焙实时 3D 预览台**：在浏览器/本地工具中直接加载 Stage 3 产出的绑骨 `.glb` + 实时水彩 NPR 着色器，随时切换无限动作与视角，作为“不烘焙动作”的实时互动出口与烘焙前快速试衣验模台。

前置依赖：`base_body_parametric_mannequins`、`design_to_3d_and_uv_unwrapper`（可先基于 Stage 1 基模提前启动）。起源对话：`conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（Stage 4A · #011 交付验收）
- **质量与功能验证**：
  - 动作导出：`.venv/bin/python -m actions.library` 退出码 `0`，生成 7 条无缝循环标准 52 骨动作（`idle_breathe`、`walk_casual`、`wave_hello`、`twirl_spin`、`chin_rest`、`sip_tea`、`sit_idle`）及 `assets/actions/actions_index.json`。
  - 动作库与防穿模 IK 单测（复用 `dev` 实测）：`.venv/bin/python -m unittest Tests/test_actions_and_ik.py Tests/test_mannequins.py Tests/test_uv_baker.py -v` -> **22/22 passed (10.775s)**；`xiaoan_full` 与 `kaelina_curvy` 接触类动作（含 `chin_rest`、`sip_tea` 及深度穿模测试）修正后 `max_penetration_after_m <= 1e-4`。
  - 3D 预览台与服务端合并后实测：`.venv/bin/python -m unittest Tests/test_preview3d.py Tests/test_web_player.py -v` -> **9/9 passed (1.038s)**；`node --check` 与实测 `.glb` 解析确认双体型 `52` 骨、`7/7` 挂点完整读取。
- **交付产物**：`actions/{__init__,action_spec,importers,anti_penetration_ik,library}.py`、`assets/actions/`、`web/{gltf_loader,shaders3d,preview3d}.js`、`web/preview3d.{html,css}`、`server.py`（`/preview3d` 与 `.glb`/`.bvh`/`.vrma` MIME）、`web/index.html`（顶栏切换入口）、`Tests/{test_actions_and_ik,test_preview3d}.py`。

- **修复日志（2026-12-10）**：修复 [preview3d.js](file:///Users/kael/Projects/zoetrope/web/preview3d.js#L756-L762) 拼接 `actions_index.json` 相对路径时遗漏 `/assets/actions/` 前缀导致 `GET /idle_breathe.json` 等动作文件 404 的问题；`node --check` 与 `.venv/bin/python -m unittest Tests/test_preview3d.py -v` **4/4 passed (0.514s)**。

- **二次修复日志（2026-12-10）**：
  - 依据真实 `.glb` 骨骼静息局部坐标重构 [library.py](file:///Users/kael/Projects/zoetrope/actions/library.py) 手臂 2-bone IK 与手掌/手指局部基向量（修正 `walk_casual` 矢状面自然摆臂、`sip_tea` 拇指朝上握杯手型与手指内卷符号）。
  - 在 [anti_penetration_ik.py](file:///Users/kael/Projects/zoetrope/actions/anti_penetration_ik.py) 与 [preview3d.js](file:///Users/kael/Projects/zoetrope/web/preview3d.js) 同步升级为 **7 椭球碰撞体**（新增 `neck_throat`、`face_jaw_chin`）+ **8 指尖骨骼真实 FK 采样**，消除 `chin_rest` 面部穿模。
  - 实测：`.venv/bin/python -m unittest Tests/test_actions_and_ik.py -v` **11/11 passed (2.857s)**；`node --check web/preview3d.js` 退出码 `0`；双体型 `chin_rest` 最小间隙 `+28mm / +31mm`、`sip_tea` `+54mm / +88mm`（`max_penetration_after_m = 0.0 m`）。

- **三次精调日志（2026-12-10）**：
  - `walk_casual`：重构为四相生物力学步态（足跟着地 -> 支撑中立 -> 蹬离 -> 摆动）+ 髋部内收与逐帧接地锁脚，消除悬空感。
  - `chin_rest`：依据 `xiaoan_full.glb` / `kaelina_curvy.glb` 真实面颊/下颌顶点切片，将 `face_jaw_chin`、`head_cranium`、`neck_throat` 碰撞体与前端 `ANTI_PENETRATION_MARGIN_M` 收紧至 `5 mm`，实测手部指尖轻贴面颊 `3.5–6.0 mm` 且零穿透。
  - 实测：`.venv/bin/python -m unittest Tests/test_actions_and_ik.py -v` **11/11 passed (4.816s)**；`node --check web/preview3d.js` 退出码 `0`。
