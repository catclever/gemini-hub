---
id: smplx_wrist_rom_and_anatomical_hand_retarget_104
title: 修复 SMPL-X 腕关节 ROM 与大拇指/30指骨解剖级重定向及原始 NLF 存证
status: completed
priority: high
tags:
- smplx
- retarget
- wrist
- hand
- 048
session: conversation://23d4b8a5-0c1e-4538-940b-f08e9e670865
---

# 修复 SMPL-X 腕关节 ROM 与大拇指/30指骨解剖级重定向及原始 NLF 存证

## 任务目标与背景
修复 SMPL-X 图生姿态重定向中的腕关节反折/偏置、大拇指反掰与 30 指骨过弯/展不平缺陷，并修复原始 NLF JSON 存证：

1. **腕关节 3 大数学修复（`actions/smplx_retarget.py`）**：
   - **修复 W1（严禁遮挡手跌回脱节的 `wquats[wr_k]` 参数化世界朝向）**：手部置信度 `< 0.35` 时严禁套用与 2-Bone IK 小臂脱节的 NLF 参数化 `pose` 链世界旋转；改以当前 IK 解出的小臂朝向 `u_lower` 与中性手掌基准对齐，在置信度 `[0.20, 0.45]` 区间与刚性手掌目标平滑 SLERP 过渡，低置信时保持自然中性腕姿。
   - **修复 W2（手腕生理 ROM 钳位）**：在 `apply_forearm_hand_twist_split` 60/40 分摊后，将残余 `LeftHand`/`RightHand` 局部旋转在手腕解剖基座（掌屈/背伸轴、桡/尺偏轴、手掌纵轴）下分解并严格钳位至人体生理 ROM（掌屈 `<= 70°`、背伸 `<= 72°`、桡偏 `<= 25°`、尺偏 `<= 35°`、手腕自身残留轴向扭转 `<= 20°`）。
   - **修复 W3（刚性手掌基座 `middle1` 替换指尖 `middle3`）**：在 `smplx_retarget.py` 新增刚性手掌基座计算（SMPL-X 侧取 `wrist -> mean(index1, middle1, ring1, pinky1)` 或 `middle1`，MPFB2 rest 侧对应取 `Hand -> mean(HandIndex1..Pinky1)` 或 `HandMiddle1`），消除手指弯曲被重复计入腕俯仰的 `20°–30°` 系统误差（不改 `actions/library.py` 既有内置动作基座，零回归）。

2. **大拇指与 30 指骨解剖级重定向修复（`actions/smplx_retarget.py`）**：
   - **修复 H1（大拇指真实局部对掌屈曲轴）**：废弃硬编码 Left `-Z` / Right `+Z` 套用于大拇指的错误逻辑；直接从 MPFB2 `rest_pose` 的真实世界骨骼矩阵计算每根指骨（尤其 `Thumb1/2/3`）向掌心/对掌方向屈曲的真实局部旋转轴（实测 MPFB2 左右大拇指 `Thumb1/2` 均为局部 `-X` 内收对掌），彻底杜绝大拇指向手背外侧反掰。
   - **修复 H2（相对 Rest Pose 弯曲增量，允许负 Delta 展平）**：从 `target_profile.rest_pose` 实测每根指骨的静息弯曲角 `rest_flex_deg`（约 MCP `15°–23°`、PIP `6°–13°`），计算 `delta_deg = target_flex_deg - rest_flex_deg` 并允许负角度增量（下限 `-rest_flex_deg - 10°`）以展平撑地平掌；低置信遮挡手回退目标改为绝对自然放松角（`MCP 22°, PIP 24°, DIP 16°` 减 `rest_flex_deg`），避免在 rest 上二次叠加成 50° 爪；对高置信 3D 单节异常毛刺（如 MCP 85°+PIP 7° 铁板折页）做柔和的相邻节联动平滑。

3. **原始 NLF 存证修复（`pipeline/pose_extract.py` + `pipeline/asset_store.py`）**：
   - `AssetStore.import_action` 增加可选 `raw_source_bytes: bytes | None = None` 与 `raw_source_ext: str | None = None` 参数；
   - `pose_extract.py` 保存重定后的 `clip` 时传入真实原始 `raw_pose` 的 JSON 字节作为 `source_raw.json`，不再覆写为 `action.json` 副本。

4. **全量单测 + 零 CU 离线重跑两套实测动作验证**：
   - 在 `Tests/test_image_to_pose_backend_048.py`（或新增 `Tests/test_smplx_hand_wrist_retarget_104.py`）补充严格 FK 数值断言（双角色 `kaelina_curvy`/`xiaoan_full` 大拇指正向弯曲必朝掌心 `palm > 0`、低置信手腕绝不反折且受 ROM 钳位、平掌 0° 目标能展平至 `< 10°`、刚性掌基座不受手指弯曲污染、`source_raw.json` 保存原始 `raw_pose`）；
   - 使用 Drive 拉回的真实原始 NLF JSON（`raw_floor_kneel_lookback.json`、`raw_floor_reading_sit.json`）做 0 CU 离线重算并更新舞台资产，验证两套动作 FK 腕角与指姿全面恢复自然。

参考知识文档：`~/.gemini/Projects/zoetrope/kb/zoetrope_image_to_pose_colab_048_spec.md`、`~/.gemini/Projects/zoetrope/kb/graveyard/zoetrope_stage4_animation_and_shader_pitfalls.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量验证（复用 `dev` 沙盒叠加态单次全量回归证据 + 两套实机原始 NLF 零 CU 离线重算验证）**：
   - **沙盒核心回归套件（叠加层 `overlay_104`）**：**29 / 29 PASSED (`OK` in `8.29s`)**
     - `Tests.test_smplx_hand_wrist_retarget_104`：**6 / 6 OK**（双角色 `kaelina_curvy`/`xiaoan_full` 大拇指 FK 对掌方向 `palm > 0, ulnar > 0`、低置信手腕中性衔接+ROM 钳位、刚性掌基座抗指屈污染、平掌负 delta 展平 `< 8°` + 铁板折页平滑、`source_raw.json` 真实 NLF 存证、两套实机 NLF 回归）
     - `Tests.test_image_to_pose_backend_048`：**9 / 9 OK**
     - `Tests.test_image_to_pose_web_048`：**7 / 7 OK**
     - `Tests.test_colab_pose_bridge_103`：**7 / 7 OK**
   - **邻接零回归验证**：`Tests.test_actions_and_ik` **11 / 11 OK**、`Tests.test_ik_retarget_grounding_046` (`test_01..04`) **4 / 4 OK**、`Tests.test_asset_manager_backend_050` (`TestAssetStoreCore` + `TestAssetManagerAPIDispatcher`) **9 / 9 OK**（合计 **53 / 53 PASSED**，`actions/library.py` 零改动）。
   - **两套实机原始 NLF 零 CU 离线重算对比**：
     - `floor_kneel_lookback`（跪撑回眸）：左手腕总角 `160.8° (翻面 dot=-0.433)` → **`0.0° (dot=+0.616)`**；右手撑地四指 MCP `14.8–27.5° (卡爪)` → **`-0.4°～3.2° (真正展平)`**；左右大拇指由外撇反掰转为掌心对掌 `(+0.58..+0.66, +0.74..+0.79)`；`source_raw.json` 恢复为真实 `5,378 B` `zoetrope_smplx_pose_v1`。
     - `floor_reading_sit`（曲膝捧读）：左手腕总角 `89.6° (外翻 dot=+0.360)` → **`5.1° (dot=+0.953)`**；右手掌法线 `dot=+1.000`；中/无名指由 `(65.8°/6.0°, 83.2°/5.8°)` 折页爪平滑为 `(46.5°/16.2°, 64.3°/21.3°)`；`source_raw.json` 恢复为真实 `5,403 B` `zoetrope_smplx_pose_v1`。
2. **交付痕迹**：
   - `merger` 已逐字节校验完成 5 份文件合入（`.bak_104.py` 备份保留，零 `_task_104` 残留）：`actions/smplx_retarget.py`、`pipeline/asset_store.py`、`pipeline/pose_extract.py`、`Tests/test_image_to_pose_backend_048.py`、`Tests/test_smplx_hand_wrist_retarget_104.py`；
   - 已离线重算落盘最新 `assets/custom_assets/actions/items/{floor_kneel_lookback,floor_reading_sit}/{action.json,source_raw.json}`（0.00 CU）；
   - 当前移入 `in_review`，待用户刷新舞台视觉验收后清理 `.bak_104.py` 并结项。
