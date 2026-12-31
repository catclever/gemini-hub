---
id: smplx_camera_leveling_leg_gating_and_grounding_107
title: 升级 SMPL-X 重定向机制：相机重力校平、腿脚出框门控、坐姿多点接地与脊柱平滑
status: completed
priority: high
tags:
- smplx
- retarget
- camera-leveling
- grounding
- 048
session: conversation://23d4b8a5-0c1e-4538-940b-f08e9e670865
---

# 升级 SMPL-X 重定向机制：相机重力校平、腿脚出框门控、坐姿多点接地与脊柱平滑

## 任务目标与背景
系统性升级 SMPL-X 单图动作生成与重定向机制（`actions/smplx_retarget.py`，零改动前端 `live_cloth_xpbd.js` / `live_gbuffer.js` / `player.js`），根治俯拍镜头未重力校平、出框脚部零置信幻觉飞腿翘鞋、坐姿臀部浮空与脊柱急折探颈问题：

1. **支柱 1 — 相机俯仰/滚转重力校平（`coord_system == "smplx_camera"` 专用，零影响 `gltf_yup`/`smplx_tpose`/VLM）**：
   - 统一对全局根旋转 `wquats` 与 `joints3d_m` 施加刚体重力校平旋转 `Q_level = Rx(pitch_corr) * Rz(roll_corr)`（严格限幅 `|pitch| <= 30°`, `|roll| <= 12°`）；
   - 自适应多姿态估计：站姿用双足+躯干竖直度；跪伏/撑地姿用高置信（`>= 0.35`）入框触地点（膝/踝/脚/手腕）SVD 拟合地平面（使 `floor_kneel_lookback` 5 触地点落差由 `32.9 cm` 收敛至 `< 3 cm`、撑地手落地、头不再死低 `+40.8°`）；半身裁切坐姿（踝/脚出框 `conf < 0.20`）结合无裁切畸变的 `pose_axis_angle` FK 踝位 + 双髋/双膝等高与胸头俯仰一致性估计相机俯拍/滚转角（使 `floor_reading_sit` 双膝高差 `< 1.5 cm`、头恢复自然平视镜头）；
   - 将 `camera_leveling` 元数据写入 `retarget_report`。

2. **支柱 2 — 腿部与脚部 IK 出框/低置信度门控（`_solve_legs_and_feet`）**：
   - 结合 `joint_confidence` 与 `joints2d` 图像边界（含 3% 边缘柔和衰减）计算 `vis_w`；
   - 当踝/脚出框或 `vis_w < 0.35`（或 `joints3d_m` 小腿异常拉长 `> 1.32x` 解剖长度）时，严禁盲信畸变 `joints3d_m` 脚踝与脚尖向量，平滑切换至解剖长度正常的 `pose_axis_angle` FK 小腿方向，并将出框脚背俯仰平滑放平至水平地面（`[-12°, +15°]`，彻底消除 `-32°` 暴翘鞋尖）；
   - 坐姿/站姿下若出框/低置信脚仍高于地面，施加温和二次落地 2-Bone 腿部 IK 将悬空脚拉回地板（高置信主动抬腿/踢腿 `> 25 cm` 完整保留）。

3. **支柱 3 — 坐姿臀底接触面与多点接地（`ground_clip_feet`）**：
   - 检测席地坐姿（骨盆低位且双膝抬升/大腿水平或上扬），将臀底/坐骨接触面（`hips_y - 0.11 * scaleH`）纳入 `support_err` 与脚部协同接地，消除坐姿臀底浮空 `11–13 cm`；
   - 结合重力校平与二次落地 IK，确保 `floor_reading_sit` 臀底+双脚平稳着地、`floor_kneel_lookback` 膝+踝+撑地手齐平着地。

4. **支柱 4 — 脊柱 S 型急折平滑重分配 + MPFB2 探颈补偿（`_solve_torso_and_head`）**：
   - 将单节超 `28°` 的腰椎急折（如 `spine1 +41.5°`）平滑分摊至 `(Spine, Spine1, Spine2)` 保留上胸总朝向，并与高置信 `joints3d_m` 躯干轴温和对齐消除上下身割裂；
   - 对 MPFB2 静息 `Neck→Head` `+24°` 固有前倾做适度颈屈补偿，避免叠加出 `+50°` 探颈低头。

5. **全量单测 + 0 CU 离线重算验证 + 真实浏览器视觉复核**：
   - 新增 `Tests/test_smplx_camera_leveling_and_leg_gating_106.py`，使用真实 `raw_floor_reading_sit.json`、`raw_floor_kneel_lookback.json`、`colab_kaelina_standing` 及合成回归夹具验证 4 大支柱指标，全绿通过 `#048` / `#104` / `#106` / `#046` / `#105`；
   - 合入后 0 CU 离线重算 `floor_reading_sit` 与 `floor_kneel_lookback`（并在 `browser` 中真实截屏核验两套姿态 + 绿格纹裙效果）。

参考知识文档：`~/.gemini/Projects/zoetrope/kb/zoetrope_image_to_pose_colab_048_spec.md`、`~/.gemini/Projects/zoetrope/kb/graveyard/zoetrope_stage4_animation_and_shader_pitfalls.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量验证（复用 `dev` 沙盒叠加态单次全量回归证据 + 0 CU 离线重算 + 真实浏览器视觉 QA 复核）**：
   - **全量回归套件（36 / 36 PASSED，0 失败，耗时 39s）**：
     - `Tests.test_smplx_camera_leveling_and_leg_gating_107`：**6 / 6 OK**（`floor_reading_sit` / `floor_kneel_lookback` 双角色实测、倒立保护、`gltf_yup` 零改动、高置信主动抬腿保护）
     - `Tests.test_smplx_hand_wrist_retarget_104`：**6 / 6 OK**（`#104` 腕 ROM 与大拇指对掌 `0.0°` 零漂移）
     - `Tests.test_image_to_pose_backend_048`：**9 / 9 OK**
     - `Tests.test_actions_and_ik`：**11 / 11 OK**
     - `Tests.test_ik_retarget_grounding_046`（Python `test_01..04`）：**4 / 4 OK**
   - **两套真实 NLF 原始数据 Before → After 数值验证（`xiaoan_full` / `kaelina_curvy`）**：
     - **`floor_reading_sit`（曲膝捧读）**：自动识别 `branch_b_cropped_seated_fk`（`pitch=-19.79°, roll=-1.57°`）；`Head` 世界俯仰 `+26.6° → +7.1°`（恢复自然平视镜头）；`Spine2` `+20.1° → +1.9°`；腰椎急折 `42.2°/16.1°/19.4° → 21.7°/17.2°/18.1°`；双膝高差 `5.08 cm → 1.66 cm`；`Hips.y` `0.230 m → 0.105 m`（稳坐地板）；左右脚踝浮空 `+10.9/0.0 cm → 0.0/0.0 cm`；双鞋尖 `0.206/0.097 m → 0.024/0.024 m`（双鞋平放落地）。
     - **`floor_kneel_lookback`（跪撑回眸）**：自动识别 `branch_a_multicontact_floor`（`pitch=-22.0°, roll=-0.75°`）；5 触地点落差 `32.9 cm → 2.6 cm`；撑地右手 `0.260 m → 0.095 m`；双膝高差 `9.41 cm → 1.06 cm`；`Head` 俯仰 `+40.8° → +21.7°`。
   - **真实浏览器 Live 2.0 视觉 QA（`http://127.0.0.1:18090/`，亲眼核验 `final_step_44.png`）**：零控制台报错；新版「曲膝捧读」人物端正坐地、双鞋平放同一水平面、自然抬头平视镜头、绿格纹裙与双手保持零穿腿零吞手；「跪撑回眸」双膝、鞋面与撑地手齐平着地、自然回望镜头。
2. **交付痕迹**：
   - `merger` 已逐字节校验合入 `actions/smplx_retarget.py`（原版备份 `actions/smplx_retarget.bak_107.py`）与 `Tests/test_smplx_camera_leveling_and_leg_gating_107.py`，工作区零 `_task_107` 残留；前端文件与 `actions/library.py` 0 改动；
   - 已 0 CU 离线重算并落盘新版 `floor_reading_sit` 与 `floor_kneel_lookback` 的 `action.json`（保留 `source_raw.json` 不动）；
   - 当前移入 `in_review`，待用户验收后清理 `.bak_107.py`、重启 `stage` 服务加载新 Python 引擎并结项。

### Round 2 精修补充记录（2026-12-31 — 消除躯干侧倾与骨盆过度后倾）
- **核心改动（`actions/smplx_retarget.py` + `Tests/test_smplx_camera_leveling_and_leg_gating_107.py`）**：
  1. 直立席地坐姿骨盆后倾生理约束（严格门控于直立坐地，`floor_kneel_lookback` / 躺卧 / 站姿 / 鞠躬零影响）：`pelvis` 后倾由 `53.2° (pelvisFwdAxis.y=0.801)` 约束至 **`24.0° (0.407)`**，并保持 `Spine2` 世界朝向连续；
  2. `branch_b` 跨肩/膝/髋宽置信度加权滚转估计（`roll: -1.57° → -2.93°`）+ `_solve_torso_and_head` 高置信 `exp_j3d` 躯干/双肩轴向对齐：`Hips→Spine2` 侧倾由 `-17.0° → -7.4°`、`Hips→Neck` `-9.9° → -5.9°`、双肩滚转 `-7.5° → -1.4°`、`Head` 滚转 `-8.8° → -2.9°`。
- **单测验证**：`37 / 37 PASSED`（`test_107` **7/7** 含 Round 2 倾斜硬门禁与躺卧保护、`test_104` **6/6**、`test_048` **9/9**、`test_actions_and_ik` **11/11**、`test_046` **4/4**）。
- **近景浏览器视觉 QA（`http://127.0.0.1:18090/`，`final_step_58.png` 亲眼核验）**：
  - 躯干端正居中、双肩水平对称、自然抬头平视镜头、双手与双鞋稳稳到位零穿模；
  - 顺带由于骨盆后倾恢复正常（`47.8° → 19.0°`），右膝原先大片捅破绿裙的穿模大幅消失（仅裙摆下缘膝尖处留有极小约 ~1 cm 局部尖角，归属 `#108` backlog 后续收尾）。
