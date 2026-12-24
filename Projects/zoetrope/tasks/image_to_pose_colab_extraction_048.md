---
id: image_to_pose_colab_extraction_048
title: 动作拓展 Phase 1：单图提取 3D 姿态闭环（Colab GPU SMPL-X + 呼吸合成 + 舞台微调保存）
status: completed
priority: high
tags:
- motion-extension
- image-to-pose
- colab-gpu
- smplx
- live-2.0
session: conversation://d608d672-5dc2-4885-9ae0-86d29877361b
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

## 验证结论
- **质量与功能验证（双轨实证）**：
  - **专项与回归单测**：
    - `#048` 专项前后端合并后：`Tests/test_image_to_pose_backend_048.py` + `Tests/test_image_to_pose_web_048.py` **`14/14 OK`（`5.543s`）**；倒立支撑点接地保护微调后后端复跑 **`8/8 OK`（`4.935s`）**。
    - 9 套件回归批跑（`task-1089`）：`test_ik_retarget_grounding_046` **`7/7 OK`**、`test_asset_manager_web_050` **`5/5 OK`**、`test_garment_gen_web_051` **`4/4 OK`**、`test_stage_consolidation` **`7/7 OK`**、`test_live_zoetrope_028` **`9/9 OK`**（沙箱仅拦截 `050/051` 两条本地回环 socket 测试，线上 `/api/pose-extract/*` 与 `/api/assets/actions/import` 已通过实机 Chrome 端到端验证）。
  - **Colab GPU 实机验证（`kaelina` Pro+，Tesla T4，纯 Python Drive REST v3、零 VM 端 `rclone`）**：
    - 3 张真图（`anime_kaelina_front.jpg` 二次元立绘、`photo_pose_2.jpg` 7 人合照深蹲、`photo_pose_1.jpg` 单手倒立街舞）全量 55 骨检出，单图推理 `1.42–12.81s`（首图含编译 `16.39s`），置信度均值 `0.621–0.855`，导出 JSON **`5,337–5,399 B`**（全部 `< 50 KB`）。
    - 账单核验：计费 **`0.09 CU`**（`1022.12 -> 1022.03 CU`），已停机确认 **`Usage rate: 0.00/hr`、`Active assignments: 0`**；模型已缓存至 `gdrive_kaelina:zoetrope/models/nlf_l_multi.torchscript`（`495,696,900` bytes）。
    - 实机修复 4 项真实 NLF 兼容问题：`import torchvision` 预注册 `torchvision::nms`、官方 SMPL-X `16..24` 索引顺序（`shoulder/elbow/wrist` 在 `16..21`，`jaw/eyes` 在 `22..24`）、`trans` 米制防重复除以 1000、`https://bit.ly/nlf_l_pt` 主下载链优先。
  - **Chrome Headless 舞台实机视觉验收（`p48_stage_verify/`，`0` console errors）**：
    - `sheet_048_colab_stage_verify.jpg`：覆盖立绘站姿、深蹲（双脚平贴地面、裙摆自然垂坠无穿模）、倒立街舞（最低撑地手部着地无沉地）、以及 Live 2.0 IK 拖拽抬手精修 → 保存自定义动作 → 重载（公主 + 跨体型小安像素级一致且 `#057` 披风自然顶起）。
    - `ui_048_pose_studio.png`：资产库「动作与姿态」顶部工坊 UI、`[hidden]` 显隐与布局正常。
- **交付与环境流向**：
  - 新增：`actions/smplx_retarget.py`（SHA-256 `ee5e889d...`，含倒立支撑点保护）、`pipeline/pose_extract.py`、`colab/extract_pose_nlf.py`（SHA-256 `73f7a6ee...`）、`web/pose_extract_controller.js`、`Tests/test_image_to_pose_backend_048.py`（SHA-256 `65a9957b...`）、`Tests/test_image_to_pose_web_048.py`。
  - 更新合并：`actions/importers.py` (`82a5815e...`)、`pipeline/asset_store.py` (`cced7f22...`)、`server.py` (`e733e01b...`)、`web/live_gbuffer.js` (`9267cb85...`)、`web/live_stage_controller.js` (`6623ed15...`)、`web/index.html` (`54265c3f...`)、`web/styles.css`、`web/player.js` (`63b64db5...`，保持 46 exports / 34 API)、`web/ui_bindings.js` (`dae88b5c...`)、`web/asset_manager_controller.js` (`8924ceb4...`)；零残留 `*_task_048*` 草稿。
  - 舞台预览服务 `http://127.0.0.1:18090/` 已热重载上线；知识库已归档 `zoetrope_image_to_pose_colab_048_spec.md`。
  - 用户验收结论：2026-12-24 确认「整体不错」「先结项~」。
