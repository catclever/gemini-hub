---
id: pose_extract_wire_target_preset_and_prompt_hint_102
title: 接通图生姿态 target_preset 角色碰撞体与前端 prompt_hint 提示词输入框
status: completed
priority: medium
tags:
- pose-extract
- 048
- frontend
- backend
session: conversation://23d4b8a5-0c1e-4538-940b-f08e9e670865
---

# 接通图生姿态 target_preset 角色碰撞体与前端 prompt_hint 提示词输入框

## 任务目标与背景
接通 #048 图生姿态工坊两处前后端断头：

1. **后端接通 `target_preset`（`pipeline/pose_extract.py`）**：
   - `dispatch_pose_extract_request`（multipart & JSON 双入口）读取 `target_preset` 并透传至 `PoseExtractJobManager.submit_job()` 与 `_run_job()`；
   - `_load_reference_profile(target_preset)` 校验预设 ID（正则 `^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$` 且 `resolve().is_relative_to(m_dir.resolve())` 防路径穿越），优先加载对应 `<preset>/<preset>.glb` 与 `<preset>_meta.json` 作为目标角色碰撞体，未传/无效/缺失时安全回退 `xiaoan_full`；
   - Job 记录中保留 `target_preset`（请求的及实际解析的）并在 `retarget_smplx_pose_to_clip`、`ground_clip_feet`、`apply_anti_penetration_to_clip` 中统一使用该角色 `profile`；同时在 `monocular_pose` 分支保持向后兼容。

2. **前端暴露 `prompt_hint` 姿态提示词输入框（`web/index.html`、`web/pose_extract_controller.js`）**：
   - 在 `#pose-extract-form` 中新增姿态提示词输入项 `#pose-extract-prompt-hint`（配严格 `<label for="pose-extract-prompt-hint">`）；
   - `web/pose_extract_controller.js` 缓存 `this.poseExtractPromptHintInput`，在 `submitPoseExtractJob(options)` 中支持 `options.promptHint` / 输入框值并随 `FormData` 透传 `prompt_hint`（非空时或透传字段）。

3. **工程红线与回归验证**：
   - 严守 `web/player.js` 46 named exports、`window.ZoetropeStage` 34 冻结方法、`web/index.html` 100% `<label for>` 配对、零重复 ID、零正 `tabindex`；
   - 在 `Tests/test_image_to_pose_backend_048.py` 与 `Tests/test_image_to_pose_web_048.py` 中补充 `target_preset`（含 `kaelina_curvy` 与非法/穿越值回退 `xiaoan_full`）与 `prompt_hint` 全链路单测，运行全套 `#048` 前后端单测通过。

参考知识文档：`~/.gemini/Projects/zoetrope/kb/zoetrope_image_to_pose_colab_048_spec.md`、`~/.gemini/Projects/zoetrope/kb/zoetrope_stage_asset_manager_050_spec.md`、`~/.gemini/Projects/zoetrope/kb/zoetrope_workbench_dock_3d_closet_and_cloth_drag_059_spec.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量验证（复用 `dev` 沙盒叠加态单次全量单测证据）**：
   - 命令：`PYTHONDONTWRITEBYTECODE=1 /Users/kael/Projects/zoetrope/.venv/bin/python -m unittest -v Tests.test_image_to_pose_backend_048 Tests.test_image_to_pose_web_048`（沙盒叠加目录 `/Users/kael/.gemini/antigravity/brain/b755cded-66fd-4345-8df2-3b82cfd52c5e/scratch/zoetrope_verify_102` 精确映射全部 5 份 `_task_102` 草稿）
   - 结果：`Ran 15 tests in 6.460s — OK`（`TestImageToPoseBackend048` **9/9 OK**，含新增 `test_09_target_preset_and_prompt_hint_wiring_102` 覆盖 `kaelina_curvy` 碰撞体加载、`../etc/passwd` / `nonexistent_preset` 安全回退 `xiaoan_full` 与 `prompt_hint` 透传；`TestImageToPoseWeb048` **6/6 OK**，覆盖 `node --check`、全量 `<label for>` 与零重复 ID、46 exports / 34 冻结 `ZoetropeStage` API / 零启动请求、`#pose-extract-prompt-hint` 透传 FormData）。
2. **交付痕迹**：
   - `merger` 已逐字节校验备份原文件（`.bak`）并完成 5 个正式文件替换与 `_task_102` 草稿清理：`pipeline/pose_extract.py`、`web/index.html`、`web/pose_extract_controller.js`、`Tests/test_image_to_pose_backend_048.py`、`Tests/test_image_to_pose_web_048.py`。
   - 当前已移入 `in_review`，待用户确认验收后清理 `.bak` 并结项。
