---
id: fake_continuous_360_turntable_and_multi_action_640p_024
title: Stage 3：2D 伪连续 360° 转动转盘与 640p 多动作库接入
status: backlog
priority: high
tags:
- turntable
- 360-rotation
- actions
- 640p
session: null
---

## 任务目标与背景（Stage 3）
在 `#023` 完成 Stage 1 V1.2 真人比例、真实胸型 A+B+C、三层帽发夹心与 MRT 层间接触阴影的基础上，突破「固定正面单动作」限制，实现主舞台 2D 精绘画质下的**伪连续 360° 转动转盘**与 **640p 多动作库一键切换**：

### 核心范围
1. **2D 舞台伪连续 360° 转动（Multi-Angle Turntable + 2.5D Parallax）**：
   - **3D 躯干与 18 层衣橱**：烘焙 16 视角均匀水平机位（每 `22.5°` 一格覆盖完整 `360°`）640p 转盘 UV 灯筒（直接复用现有 9 张手绘赛璐璐画纸已画好的 `LOCAL_UV_FRONT_BOX` 与 `LOCAL_UV_BACK_BOX` 背面裁片）；在 WebGL2 中利用每格自带的 16-bit Reverse-Z 深度与 3D 法线实现**深度引导 2.5D 视差微移 + 邻角短区软过渡 + 连续 3D 提灯重光照**，鼠标左右拖拽即可丝滑旋转查看正面、侧面与背面（含狐尾、背带与背部伤痕）。
   - **2D 精绘头模 360° 视差接力（仅需 3 套基准图）**：基于现有正面 `0°`（管 `-35°..+35°`），补齐 **3/4 侧颜 `60°`**（左右镜像复用，管 `±35°..±125°`）与 **背面 `180°`**（后脑勺发型 + 背面狐耳，管 `125°..235°`），通过 Live2D 式多层视差偏移与 `24×24` 网格连续扭转在交界处 `~8°` 平滑接力。
2. **640p 多层衣橱多动作库接入**：
   - 将动作库（`assets/actions/`）中最常用的 3 套标准 52 骨动作（`walk_casual` 日常走路、`wave_hello` 热情挥手、`chin_rest` 托腮思考）按现有统一管线增量烘焙为 640p 多层衣橱灯筒（自动启用 `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1` 与 16 帧 2D 头部锚点导出），在主舞台顶栏提供一键动作切换与丝滑状态继承（切动作保留当前换装、配色、涂鸦与战损）。

### 前置依赖与参考
- 前置依赖：`#023`、`#011`
- 参考规范：`kb/zoetrope_phase22_realistic_bust_hat_sandwich_and_contact_shadow_spec.md`、`kb/zoetrope_hybrid_3d_body_2d_art_head_spec.md`、`kb/graveyard/blender5_macos_metal_binary_archive_uaf_race.md`

### 交付验收清单
- [ ] 小安 16 视角 360° 640p 转盘灯筒烘焙（`uv_ok=True, zero_clip=True`）与 3/4 侧颜 + 背面 2D 头模资产包
- [ ] WebGL2 水平拖拽伪连续 360° 旋转（2.5D 深度视差 + 2D 头模 3 视角 Live2D 接力 + 背面涂鸦/战损同步）
- [ ] `walk_casual` / `wave_hello` / `chin_rest` 三套 640p 多层衣橱动作接入与主舞台无损切换验收
