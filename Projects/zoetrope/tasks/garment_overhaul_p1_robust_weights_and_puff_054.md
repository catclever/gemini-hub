---
id: garment_overhaul_p1_robust_weights_and_puff_054
title: 服装重构 P1：统一稳健权重迁移求解器、加宽锁骨肩头过渡与 A 档纯蒙皮验证
status: completed
priority: high
tags:
- garment-overhaul
- p1-weights
- puff-sleeve
- inpainting
session: conversation://d608d672-5dc2-4885-9ae0-86d29877361b
---

# 服装重构 P1：统一稳健权重迁移求解器、加宽锁骨肩头过渡与 A 档纯蒙皮验证

## 任务目标与背景
服装变形重构 P1（稳健权重求解器）：
1. 在 `parts/build_parts.py` 实现基于 Robust Skin Weights Transfer (closest-point barycentric + distance/normal threshold + Laplacian weight inpainting) 的统一离线权重求解器，显式内置 4 大约束（贴近照抄、手臂/躯干白名单+加宽锁骨肩头过渡带、双腿隔离、单筒裙中缝平滑）。
2. 全量重导双角色（`xiaoan_full` & `kaelina_curvy`）服装 GLB，A 档贴身层改为纯 DQS 蒙皮 + 14 胶囊触发监控安全网（保留 `#045` 0 串扰单测与 `#046` 中缝连续单测原样通过）。
3. 跑 P0 无头 Chrome 画面回归矩阵 + 对比图逐张审图，验证泡泡袖、水手服、紧身衣、内衣、裤装在全动作/全视角下零撕裂、零畸变。
前置依赖：`garment_overhaul_p0_harness_and_rollback_053`。

## 实施要点
- `parts/build_parts.py`: 新增 `robust_transfer_weights_with_inpainting`、`build_garment_skin_constraints`、`compute_clavicle_shoulder_cap_weight`、`compute_lateral_shoulder_ridge_clavicle_alpha`，统一求解 4 类历史权重约束。
- 刷新 `xiaoan_full` 7 件旧 `Dec 17` 上装/斗篷与 `kaelina_curvy/bottom_skirt_pencil` 的 `.npz` 布料形态键缓存并重导实时 GLB（显式 `--parts` 合并以保护 `anime_head_3d` 与 `anime_head_scale=1.09`）。
- 更新 `Tests/test_garment_overhaul_p1_054.py::test_04` 对齐已落盘 P1 GLB 实盘不变量与解算器重算一致性。

## 交付验收清单
- [x] 实现统一稳健权重求解器（照抄 + 骨组白名单 + 27 邻域共点缝合并 + Jacobi-PCG 拉普拉斯权重补全 + 加宽锁骨肩头/肩带/水手领过渡 + 单筒裙 `x=0` 中缝连续）
- [x] 双角色全量重导 GLB 与形态键缓存对齐（目标服饰全部 `cloth=True`）
- [x] 无头 Chrome 全量 A/B/C/D 画面回归逐张审图通过 + 42/42 单测回归通过

## 验证结论 (P1 稳健权重迁移、泡泡袖肩头连续与全量视觉回归)

1. **质量与功能验证**：
   - **单测全量回归（合入前同源实盘校验，单次执行）**：
     `.venv/bin/python -m unittest Tests.test_garment_overhaul_p1_054_task_054 Tests.test_arm_dqs_and_weights_045 Tests.test_wardrobe_expansion Tests.test_live_assets_exporter Tests.test_xiaoan_head_scale_047 Tests.test_garment_overhaul_p0_053 -v` → **`42/42 passed` in `57.692s` (`0 failed, 0 skipped`)**。
     - 全量 12 件实盘 GLB：`sum == 1.000000`、`<= 4` 骨骼、有袖上衣袖身/衣身 `0` 串扰。
     - 半身裙 `x=0` 中缝：`max_dw` `0.0239–0.0575`（`< 0.08`），`walk_casual` 缝边拉伸 `1.094–1.875x`。
     - 抬手/托腮 (`wave_hello`/`chin_rest`)：`top_puff_sleeve` / `top_sailor_blouse` / `outerwear_cardigan` 肩缝 `gapDeltaMm` 降至 `-1.19 ~ +10.21 mm`，肩带抬升 `+9.36 ~ +15.19 mm`，水手领清隙 `+69.98 ~ +96.80 mm`（`xiaoan_full/outerwear_cardigan` 在 `chin_rest` 1-pass `safetyNetMinNorm=0.6753`，2-pass 达 `1.0000`）。
   - **布料形态键与 GLB 导出对齐 (`task-613`)**：
     重跑 `garments/cloth_sim.py` 与 `garments/export_live_assets.py` 后，目标服饰全部 `cloth=True`（其中 `kaelina_curvy/bottom_skirt_pencil` `knee_ankle` 仿真报 2 顶点浅穿模，导出阶段 `[sk-eval-clamp]` 自动抬升修正）；保留 `xiaoan_full` `anime_head_scale=1.09` 与 `kaelina_curvy` `anime_head_3d`。
   - **无头 Chrome 全量 A/B/C/D 视觉回归 (`p1_verify_full/`, `490.32s`)**：
     `console_errors=[]`、`failed_requests=[]`。逐张目视检查 5 张拼图确认：`xiaoan` 与 `kaelina` 在 `wave_hello`/`chin_rest` 下泡泡袖肩头阶梯凸起及水手领黑缝/断层彻底消除，裙摆中缝无劈裂，D 档撩起/半褪/褪至脚踝形态正常；C 档坐姿 `static_pose_pixel_rms=1.621–9.566` 与后裙翻卷为 `#045` P0 回退布料基线，按计划在 `#055`（P2）根治。
2. **交付与环境流向**：
   - 规范文件就地 SHA-256：`parts/build_parts.py` (`e4bda68d...`)，`Tests/test_garment_overhaul_p1_054.py` (`96bb3fe8...`)，Stage 预览服务 `http://127.0.0.1:18090/` 实时加载验证通过；视觉回归报告位于会话 scratch 目录 `p1_verify_full/metrics_report.json`。
