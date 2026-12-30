---
id: kaelina_ponytail_side_gap_fix_096
title: 修复 Kaelina 女王高马尾纯侧面“前后双尾”断层
status: completed
priority: high
tags:
- kaelina
- hair
- ponytail
- bugfix
session: conversation://d2ae1ce0-8de5-42cf-8a93-5759200ab8e0
---

# 修复 Kaelina 女王高马尾纯侧面“前后双尾”断层

## 任务目标与背景
修复 Kaelina `3D 精模头` 下「女王高马尾」默认发带版（`kaelina_ponytail_ribbon_3d.glb`）在纯侧面（`Yaw ≈ ±90°`）裂成前后两根马尾的断层问题：
- 按 `anime_head_3d.glb` 脑后原装短尾（`Y = 1.462~1.753 m`, `Z_min = -0.106 m`）逐层实测轮廓，重塑 `garments/build_kaelina_ribbon_hair_3d.py` 中的发圈与主/外层羽簇轨迹，使其紧密贴合/完整包裹原装短尾后顺滑过渡至中背发梢，消除悬空双尾；
- 在纯侧面（`Yaw = ±90°`）与 3/4 侧背角（如 `Yaw = ±135°`）与正背（`Yaw = 180°`）实机验收确认只看到一根自然连贯的高马尾。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 修复内容
- `garments/build_kaelina_ribbon_hair_3d.py`（重建 `assets/live_parts/kaelina_curvy/kaelina_ponytail_ribbon_3d.glb`，`4,903` 顶点 / `9,566` 面 / `370,460 B`）：
  1. 逐层对齐 `anime_head_3d.glb` 脑后原装短尾实测包络（`Y = 1.45–1.72 m`, `Z = -0.065..-0.106 m`, `|X| <= 0.055 m`）；
  2. 新增 `plume_wrap` 轮廓使 7 束加厚主羽簇紧密包裹原装短尾（前侧收至 `Z = -0.047..-0.059`，后侧包至 `Z = -0.118..-0.140`），同时保留颈部/肩胛安全余量（`23–38 mm`）；
  3. 新增左右 2 束 `side_wrap` 包侧发带封住 `Yaw = ±90°` 侧面短尾轮廓，并将 6 束外层飞丝收贴至 `Z = -0.114..-0.128`；
  4. 发圈扩至 `major_r=0.042, minor_r=0.0115` 贴合丸子头根部，并对 `Y >= 1.46 m` 根部区域做 GPU 微风锁定（`swing = 0`），防止摆动时露出短尾。

## 验证结论
- **几何包络校验（Python）**：`Y = 1.45..1.72 m` 全 **9/9** 个高度切片 `back_ok=True, side_ok=True`，`dot_p50=0.985, frac<0=0.0021`。
- **浏览器实机验收**（`http://127.0.0.1:18090/?cb=ponywrap1`，`3D 精模头` 默认发带版）：
  - `0` 控制台报错，`kaelina_ponytail_ribbon_3d.*` 全量 HTTP `200 OK`；
  - `Yaw 93°`（全身）与 `Yaw 91°`（半身特写）、`Yaw 274°`（`-86°`）、`Yaw 139° / 236°`（侧背 3/4）、`Yaw 172°`（正背）、`Yaw 0°`（正脸）全角度均只看到**一根自然连贯的高马尾**，无原装短尾露馅、无悬空双尾断层。
- **交付状态**：本地工作区完成，未执行 `git commit/push`。

## 二次圆润收束精修（消除发圈后方平顶折角）
- 将 `plume_wrap`、`side_wrap`、`side_lock` 在 `t=0` 发根处收束进发圈/鬓角（`w_env = 0.42–0.46`、`th_env = 0.34–0.48`），再圆润膨出包覆原装短尾（`tie = [0, 1.698, -0.062]`），并把鬓角发根内收至 `xr=0.062, zr=0.018`；
- 重建 `kaelina_ponytail_ribbon_3d.glb`（`5,043` 顶点 / `9,846` 面 / `380,540 B`）：`Y=1.45..1.72 m` 全 **9/9** 切片 `back_ok=True, side_ok=True`，`dot_p50=0.979, frac<0=0.0020`。
- 浏览器复核（`http://127.0.0.1:18090/?cb=ponywrap2`，`半身特写 640p`）：`Yaw 90°`、`Yaw 262°`、`Yaw 133°` 均只见一根圆润自然的单一高马尾，原平顶折角彻底消除，0 报错（见 `final_step_53.png`）。
