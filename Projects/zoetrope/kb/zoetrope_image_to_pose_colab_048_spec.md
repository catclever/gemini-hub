---
title: Zoetrope 单图提取 3D 姿态闭环规范 (#048)
description: '#048 Image-to-Pose Colab NLF SMPL-X extraction spec: kaelina Tesla T4
  TorchScript worker (pure-Python Drive REST v3, 4 empirical NLF compatibility rules),
  hybrid T-to-A retargeting with 3D finger flexion & inverted-pose grounding guard,
  WYSIWYG baked live-pose saving, and /api/pose-extract/* in-stage studio.'
date: '2026-12-24'
---

# Zoetrope 单图提取 3D 姿态闭环规范 (#048)

- **关联任务**：`image_to_pose_colab_extraction_048`（已验收结项，建立在 `#046`/`#050`/`#051` 底座之上）
- **核心模块**：`colab/extract_pose_nlf.py`、`actions/smplx_retarget.py`、`actions/importers.py`、`pipeline/pose_extract.py`、`pipeline/asset_store.py`、`server.py`、`web/pose_extract_controller.js`、`web/live_gbuffer.js`、`web/live_stage_controller.js`

## 1. Colab GPU 推理工人与真实 NLF 兼容铁律
- **模型选择**：NeurIPS 2024 **NLF (`nlf_l_multi.torchscript`)**，`detect_smpl_batched(..., model_name='smplx')`。零 `mmcv`、零 `chumpy`、免官网 SMPL-X `.npz` 注册墙；缓存位于 `gdrive_kaelina:zoetrope/models/nlf_l_multi.torchscript`（`495.7 MB`）。
- **Colab 运行铁律**：专走 **`kaelina`** Pro+ 账号（避开 `catclever`）；严格纯 Python **Google Drive REST API v3**（VM 内零 `rclone`），读取后立即删除 `/tmp/.drive_stage.conf`；结束后必 `stop` 并确认 `Usage rate: 0.00/hr`。
- **实机 Tesla T4 踩坑与已固化契约**：
  1. `torch.jit.load()` 前必须先 `import torchvision`，否则报 `Unknown builtin op: torchvision::nms`。
  2. 官方 NLF/SMPL-X 55 骨索引顺序：`16..21` 为 `left_shoulder, right_shoulder, left_elbow, right_elbow, left_wrist, right_wrist`，`22..24` 为 `jaw, left_eye_smplhf, right_eye_smplhf`（非 16..18）。
  3. 单位差异：`joints3d` / `joints3d_nonparam` / `vertices3d` / `joint_uncertainties` 为 **mm**，但 **`trans` 本身已是米（m）**，严禁在 `mm_to_m` 转换时除以 1000。
  4. 主下载链接优先使用 `https://bit.ly/nlf_l_pt`（GitHub `/releases/latest/download/nlf_l_multi.torchscript` 返回 404）。

## 2. SMPL-X → MPFB2 混合重定向与倒立安全接地 (`actions/smplx_retarget.py`)
- **向后兼容**：保留 `actions/importers.py` 中旧 `smplx_gvhmr` 世界增量共轭路径（`< 0.1°`），新增 `zoetrope_smplx_pose_v1` / `smplx_nlf` / `smplx_tpose` / `smplx_camera` 专用重定向管线。
- **坐标系与 T→A 混合求解**：
  - OpenCV 相机系 `(x, -y, -z)` 转 glTF Y-up；修复 `spine1/2/3 -> Spine/Spine1/Spine2` 映射；
  - 四肢用比例缩放后的 3D 关节向量直驱 `#046` 解析 2-Bone IK + 肩肱锁骨联动 + 肘铰链对齐 + 60/40 前臂/手腕扭转分摊，彻底消除 SMPL-X T-Pose 与 MPFB2 A-Pose ~42° 臂角差；
  - 30 指骨优先从 `explicit_joints3d`（NLF 毫米级 3D 手指坐标）解算弯曲角 `[0°, 95°]`（抗 `pose_axis_angle[25..54]` 2–4 rad 噪声），低置信度平滑回退放松卷曲（左 `-Z` / 右 `+Z`）。
- **支撑点保护接地 (`ground_clip_feet`)**：常规站/蹲按双脚+脚尖最低点 `0 mm` 锁地；倒立/单手撑地等手/膝/头低于脚的姿态按最低支撑点（`hand/knee - 0.06m`、`head - 0.14m`）着地。

## 3. 舞台工坊与 WYSIWYG 精修保存
- **后端 `/api/pose-extract/*` (`pipeline/pose_extract.py`)**：对齐 `#051` 异步任务模式，支持 4 档可插拔提供器：`remote_http`、`gemini_vlm`（`gemini-helium` Interactions `v1beta` 快速粗姿态草稿）、`local_preview`、`smplx_json`；零凭据泄露。
- **前端 `web/pose_extract_controller.js`**：挂载于「资产库 → 动作与姿态」顶部 `#asset-pose-extract-slot`，懒加载状态（零启动请求），严守 `player.js` 46 exports / `window.ZoetropeStage` 34 冻结方法 / 100% `<label for>` 配对。
- **WYSIWYG IK 烘焙保存**：`LiveRigController.serializeLivePose()` 输出 `baked_hips_delta_m`、`baked_bone_deltas_xyzw`、`reference_rest_world_xyzw`，`AssetStore._convert_live_pose_to_clip()` 优先读取烘焙增量并自动跨体型共轭，确保拖拽 8 个控制点精修后保存与舞台所见 100% 一致。
