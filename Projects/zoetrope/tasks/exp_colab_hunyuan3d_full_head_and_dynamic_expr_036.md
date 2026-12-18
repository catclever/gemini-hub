---
id: exp_colab_hunyuan3d_full_head_and_dynamic_expr_036
title: Colab Hunyuan3D-2mv 小安完整 3D 精模头（含发+狐耳）与 3D 脸部动态表情系统
status: completed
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

### 4. 头颈彻底焊死与动态锁骨复验（`BVHTree` + `KDTree` 权重直传）
- **根因诊断**：实测 `body_base` 颈柱（`z = 1.35~1.395`）蒙皮权重为 `54% Spine2 + 34% Neck + 5% Head`（且 `partId == 3` 颈部一直延伸至前喉 `z=1.396`），而此前 3D 颈部缺少 `Spine2` 权重且使用椭圆近似外凸 4~5mm，导致呼吸/动作时头颈错位分离。
- **修复实现（`garments/graft_hunyuan_head_3d.py`）**：
  1. `BVHTree.FromPolygons(body_base)` 真实三角面逐点贴合（上缝 `z>=1.385` 平齐 `+0.4mm`，下方至 `z=1.351` 平滑内收 `-2.8mm` 潜入 `body_base` 硬件深度隐藏下缘锁墨）；
  2. `KDTree` 4 近邻直接从 `body_base` 拷贝真实 `Spine2 + Neck + Head + Shoulder` 52 骨骼权重（`z<=1.392` 100% 同步 `body_base`，`1.392~1.406` 平滑过渡到 `Head`）；
  3. 同步拷贝 `body_base` 接缝处真实世界法线。
- **验证结果**：
  - 资产重建退出码 `0`（`V=28835 F=35999 ao_mean=0.934`），`compare_neck_rings.py` 实测前喉误差收敛至 `0.7mm`（`head y=-0.0739` vs `body y=-0.0746`）。
  - 自动化单测：32/32 OK（`1.821s`）。
  - 浏览器 `1.43×` 放大特写动态实测（`final_step_348.png`）：控制台 `0` 错误、应用请求 `0` 失败；实测 `待机 / 走路 / 挥手` 三个动态动作与 `0° / 45° / 90° / 微俯拍 +28°` 四个角度，头颈形变 100% 锁定同步、无任何错位分离或横切黑缝（仅在正面/45° 锁骨上方极细处残留约 1–2px 微弧过渡折影）。

### 5. 极端仰拍裂口、1px 锁墨线与下巴色差彻底根治
- **根因定位**：
  1. 原 `web/shaders.js` 对 `partId == 3` 的屏幕空间水平裁切（`v_cellUv.y < neckY - hScale * 0.068`）在仰拍（`Pitch < 0`）时会横切颈部形成直线裂口；
  2. Pass 0 若直接 `discard` 会使 `body_base` 脖圈出现 `alpha=0` 空洞并触发 `computeInkLockContour` 的 `covEdge` 绘制 1px 细锁墨弧线；
  3. 此前 2D 颈部模式在 `body_base` 颈部强制了 `neckShadeFloor = 0.03` 的无阴影惨白提亮，且 3D 下巴底面带有 Hunyuan 烘焙偏粉暗部，导致仰拍色差。
- **修复实现**：
  1. `web/live_gbuffer.js` + `web/player.js` + `web/shaders.js`：引入真 3D 物体静息高度裁切 `u_bodyHeadCutY`（`1.3886`），在 Pass 0 将 `v_restY > u_bodyHeadCutY` 改标 `partId = 1.0`（保持 `gbuf` `alpha = 1.0` 连续使 `covEdge == 0` 彻底消灭 1px 锁墨弧线），Pass 1 在 `u_head2dNeckMode >= 1.5` 下无条件丢弃 `body_base` `partId == 1.0` 并关闭屏幕空间水平裁刀；
  2. `garments/graft_hunyuan_head_3d.py` + `web/shaders.js`：下巴底面与颈柱统一校准到 `#FDE8D7` 肤色，拉齐 `body_base` 颈部 `neckShadeFloor = 0.36` 受光过渡，颈套过缝 `+1.2mm` 并内潜 `-2.6mm` 隐藏下缘。
- **实测结果**：
  - 资产重建退出码 `0`（`V=28835 F=35999 ao_mean=0.934`）。
  - 自动化单测：32/32 OK（`5.291s`）。
  - 浏览器仰拍实测（`Yaw 18° · Pitch -27°`，[final_step_392_check.png](file:///Users/kael/.gemini/antigravity/brain/bdc605a8-1861-4479-8ab0-eb70c58186f6/scratch/final_step_392_check.png)）：控制台 `0` 错误、请求 `0` 失败；仰拍视角下裂口、1px 锁墨线与色差全部 100% 消除，下巴到锁骨完全连贯顺滑。

### 6. 360° 水平射线 C1 颈粗放样（消除左右颈缘内凹缺口）
- **根因**：此前 `BVHTree.find_nearest` 在颈柱侧面易被上方下颌或前后壁吸偏，导致 `z = 1.380~1.388` 处 3D 上颈比 `body_base` 窄 4~6mm，形成左右外缘粗细缺口。
- **修复实现（`garments/graft_hunyuan_head_3d.py`）**：改为从颈轴 `(0, cy_q, min(pz, neck_z_cut))` 向外发射纯水平 360° `body_bvh.ray_cast` 命中 `body_base` 真实颈壁，并在 `z = 1.3856 ~ 1.406` 平顺延续 `body_base` 颈宽向上过渡至下颌底面（同步对齐 `body_head_cut_y = 1.3856`）。
- **验证结果**：
  - 资产重建退出码 `0`（`V=28835 F=35999 ao_mean=0.933`），自动化单测 32/32 OK（`1.955s`）。
  - 浏览器 `1.24×` 放大特写实测（[final_step_403_check.png](file:///Users/kael/.gemini/antigravity/brain/bdc605a8-1861-4479-8ab0-eb70c58186f6/scratch/final_step_403_check.png)）：控制台 `0` 错误、请求 `0` 失败；`正面 0°`、`3/4 45°` 及 `Yaw 18° · Pitch -27°` 仰拍下左右颈部外缘均呈完整平滑 C1 曲线，粗细缺口、裂口、锁墨细线与色差全部 100% 消除。

### 7. GPU 实时二次元细颈收形（匹配 `hm08` 身体颈粗与动漫头比例）
- **根因**：`hm08` 写实女体颈宽达 `9.6~12.8cm`，较二次元小安颈宽（`~6.2cm`）偏粗。
- **实现**：
  1. `web/live_gbuffer.js`（`LIVE_GBUFFER_VERT_SRC`）：仅在 3D 精模头模式（`u_isBodyBase > 0.5 && u_bodyHeadCutY > 0.05`）下对 `body_base` 颈柱启用平滑收形包络（宽度 `-20%`、前后 `-14%`，径向 `0.058m -> 0.080m` 平滑衰减归零，零改动 `mannequins/*`、零影响 2D 模式与肩带）；
  2. `garments/graft_hunyuan_head_3d.py`：在 360° 水平射线放样中镜像完全一致的收形公式并重建 `xiaoan_full/anime_head_3d.glb`（`V=28835 F=35999 ao_mean=0.934`）。
- **验证**：
  - 自动化单测：32/32 OK（`1.788s`）。
  - 浏览器 `1.24×–1.33×` 特写实测（[final_step_424_check.png](file:///Users/kael/.gemini/antigravity/brain/bdc605a8-1861-4479-8ab0-eb70c58186f6/scratch/final_step_424_check.png)）：控制台 `0` 错误、请求 `0` 失败；`正面 0° / 3/4 45° / 仰拍 Yaw 18° · Pitch -27°` 均呈纤细自然的二次元少女颈线，零缺口、零裂口、零锁墨线、零色差。

### 8. 细颈终版收紧（`-28%` 宽 / `-20%` 深 + 肩带零缝保护）
- **改动**：同步收紧 `web/live_gbuffer.js` 与 `garments/graft_hunyuan_head_3d.py` 收形包络至宽度 `-28%`、深度 `-20%`，起始高度收紧至 `u_bodyHeadCutY - 0.056`、径向衰减 `0.056–0.078m`，重建 `xiaoan_full/anime_head_3d.glb`（`V=28835 F=35999 ao_mean=0.934`）。
- **验证**：32/32 单测 OK（`1.788s`）；浏览器 `1.24×` 实测（[final_step_434_check.png](file:///Users/kael/.gemini/antigravity/brain/bdc605a8-1861-4479-8ab0-eb70c58186f6/scratch/final_step_434_check.png)）控制台 `0` 错误、请求 `0` 失败，`正面 0° / 3/4 45° / 仰拍 Yaw 18° · Pitch -27°` 均呈纤细秀气的二次元少女颈线且双侧绿色吊带完全贴肩无缝。
