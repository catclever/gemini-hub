---
id: exp_colab_hunyuan3d_full_head_and_dynamic_expr_036
title: Colab Hunyuan3D-2mv 小安完整 3D 精模头（含发+狐耳）与 3D 脸部动态表情系统
status: in_review
priority: high
tags:
- experimental
- colab
- hunyuan3d
- dynamic-expressions
session: conversation://bdc605a8-1861-4479-8ab0-eb70c58186f6
---

# Colab Hunyuan3D-2mv 小安完整 3D 精模头（含发+狐耳）与 3D 脸部动态表情系统

## 任务目标与背景
方案 1：使用 kaelina Colab GPU 跑 Hunyuan3D-2mv 生成带原画白短发与狐耳的小安完整 3D 精模头（彻底消除 2D 头发悬浮离头问题），并在 3D 脸部建立无缝正面 UV 表情区，实时合成原画精绘眨眼/微笑/惊讶/害羞/高贵与视线追踪。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Dual-Track Quality Evidence）
- **Colab GPU 完整头模生成（`kaelina` 账号独占，Tesla T4 SM 7.5，全程零 `rclone` 二进制）**：
  - 基于严格三向对齐的「小安带白短发+狐耳」4 视角透明底参考图，按双进程显存/内存隔离方案运行 `tencent/Hunyuan3D-2mv`（`hunyuan3d-dit-v2-mv` 50 步塑形，峰值显存 `5.96 GB`）+ `hunyuan3d-delight-v2-0`（`3.26 GB`）+ `hunyuan3d-paint-v2-0`（`7.80 GB`），生成 `xiaoan_fullhead_textured.glb`（`36,036` 顶点 / `50,000` 面 / `2048×2048` 贴图）及 4 视角预览 `preview_4views.png`。
  - 账单核验：`colab-as kaelina stop` 已停机，`colab-as kaelina sessions` 无活跃实例，`Usage rate: 0.00/hr`，本次总计仅消耗 **`0.84 CU`**（余额 `855.60 -> 854.76 CU`）。
- **Blender 护发颈圈嫁接 + 双区动态表情 UV 拆图**：
  - 命令：`.venv/bin/python garments/graft_hunyuan_head_3d.py --preset xiaoan_full --source-glb .../xiaoan_fullhead_textured.glb --hair-mode 3d_full`（退出码 `0`）
  - 产物：`assets/live_parts/xiaoan_full/anime_head_3d.glb`（`V=28835 F=35999 face_polys=2573 scale=0.1493 ao_mean=0.935`）、`anime_head_sheet.png`（`2048×1024` 双区贴图）、`anime_head_face_base.png`（`1024×1024` 无静态眉眼残影的平滑肤底）、`anime_head_surf.png`（`1024×512`，发区 `R=17` HAIR + 脸颈区 `R=16` SKIN）。
- **全套自动化单测（最终编辑后实跑）**：
  - 命令：`.venv/bin/python -m unittest Tests.test_anime_head_3d Tests.test_anime_head_3d_web_033 Tests.test_live_zoetrope_032 Tests.test_turntable_and_multi_action_web -v`
  - 结果：**Ran 32 tests in 1.773s — OK**（`0` 失败、`0` 跳过）。
- **真实浏览器 Live 舞台全角度 & 全表情实测（`http://127.0.0.1:18090/`）**：
  - 控制台错误：**0**；应用资源请求失败：**0**；稳定 **120 FPS**（24 FPS 动作节奏）。
  - 全 5 角度（`正面 0° / 3/4 45° / 侧面 90° / 微俯拍 Yaw 25° · Pitch +28° / 背面 180°`）验证通过：立体白短发紧贴头骨与脸颊（彻底消除 2D 头发悬浮）、单层狐耳干净无重影、颈部衔接平滑无缝。
  - 全部 5 组动态表情（`平静 / 微笑 / 惊讶 / 微醺害羞 / 冷冽女王`）+ `眨眼一次` 在 3D 脸上实时响应准确，零双影、零错位、零 UV 框缝。

### 2. 交付追踪（Delivery Trace）
- 核心脚本与前端改动：`garments/graft_hunyuan_head_3d.py`、`web/live_gbuffer.js`、`web/player.js`
- 资产与索引更新：`assets/live_parts/live_parts_index.json`、`assets/live_parts/xiaoan_full/{anime_head_3d.glb,anime_head_sheet.png,anime_head_face_base.png,anime_head_surf.png,ao/anime_head_3d_ao.png}`
- 预览舞台 `http://127.0.0.1:18090/` 已定格在 `小安 3/4 45° · 平静` 待验收（`in_review`）。

### 3. 精修复验记录（头颈零缝 + 2D 比例表情锐化）
- **修复内容**：
  1. `garments/graft_hunyuan_head_3d.py`：实测 `body_base` 三层颈椭圆（`z=1.365/1.375/1.385`），将 3D 颈柱向下平滑延展至 `z=1.355m`，在切口处过缝 `+1.8%` 贴合包覆、下缘内潜 `5mm`（`0.875×`）埋入 `body_base` 硬件深度中，彻底消除头颈间隙与下缘横切锁墨线；同步将 3D 表情眼眶放大至 `[0.345, 0.268]`、虹膜 `[0.165, 0.194]`、嘴宽 `0.198`（对齐 2D 小安 1:1 比例）并拓宽眉毛擦除区。
  2. `web/shaders.js`：为 `anime_head_3d`（`isHeadNeck && u_isBodyBase < 0.5`）新增 `headFacePure` 保护，削弱红调 SSS 与强阴影对睫毛/绿瞳/唇线的冲淡，保持 2D 级锐利神采。
- **验证结果**：
  - 资产重建：`graft_hunyuan_head_3d.py --preset xiaoan_full --hair-mode 3d_full` 退出码 `0`（`V=28835 F=35999 ao_mean=0.933`），`compare_neck_rings.py` 实测 `z=1.385` 覆盖切口、`z=1.355` 内潜 `body_base` 内。
  - 自动化单测：32/32 OK（`1.855s`）。
  - 浏览器实测（`final_step_322.png`）：控制台 `0` 错误、应用请求 `0` 失败；`0° / 45° / 90° / 微俯拍 +28°` 头颈零间隙零黑线，`平静 / 微笑 / 惊讶 / 微醺害羞` 眉眼与嘴型清晰自然。
