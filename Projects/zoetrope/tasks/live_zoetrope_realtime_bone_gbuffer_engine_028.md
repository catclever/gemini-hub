---
id: live_zoetrope_realtime_bone_gbuffer_engine_028
title: Live Zoetrope：实时轻量 WebGL2 骨骼 G-Buffer 与自由凹动作引擎（零烘焙方案）
status: backlog
priority: high
tags:
- live-zoetrope
- webgl2-gbuffer
- realtime-rigging
- free-posing
- head-only-2d
session: null
---

## 任务目标与背景（Live Zoetrope · 实时骨骼自由摆姿引擎）
彻底突破离线 16 格灯筒烘焙「动作 × 视角 × 衣着状态组合爆炸、每加一个动作需烘焙数十分钟、单动作多视角体积达 70MB+」的瓶颈，引入 **Pass 0 实时轻量 WebGL2 52 骨蒙皮 G-Buffer 管线**：
- 直接读取现有轻量化 52 骨素体 `.glb`（`~914 KB`）、18 层模块化服装 `.glb`（合计 `~2.5 MB`）与纯骨骼动作 JSON（每套仅 `~250 KB`），在浏览器 WebGL2 中实时光栅化输出与离线烘焙完全同格式的 `(UV, Normal+AO+PartID, Reverse-Z Depth)` 离屏 G-Buffer；
- **100% 保留现有赛璐璐精绘画质与交互特性**：零修改复用 `web/shaders.js` Pass 1~5（`2048×2048` 手绘 `sheets_hd/`、Oklab 换色、UV 实时涂鸦、逐层破洞战损、MRT 层间接触阴影、3D 提灯重光照），并通过实时 `neck / head` 骨骼投影驱动 `#024` 落地的 **「无颈头模（下颌切口）」4 视角 2D 精绘头模**压合在 100% 连续的实时 3D 脖颈之上。

### 核心范围
1. **Pass 0 WebGL2 实时骨骼 G-Buffer 渲染器**：
   - 加载并缓存素体与 18 层服饰 `.glb`（52 骨标准蒙皮矩阵 + `half_off` Shape Key 连续形态键插值 0%→100%）；
   - 输出与离线灯筒等价的多目标离屏缓冲：`u_reelUv`（正背可读 UV + `Part_ID`）、`u_reelAux`（实时视角空间法线 + 预烘焙静态 AO）、`u_reelDepth`（16-bit 精度等价 Reverse-Z），严格保持 Pass 1 `<= 8 samplers`、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false` 与 `gl.depthMask(true)` 红线。
2. **静态 AO 预烘焙与衣橱防穿模适配**：
   - 为素体与模块化服装 `.glb` 预烘焙单张静态 UV AO 贴图（一次烘焙、所有动作终身复用），与 MRT 实时层间接触阴影叠加保持 1:1 体积感；
   - 验证极端大幅度动作下的权重传递与径向壳层余量防穿模（必要时对裙摆/发尾/狐尾配轻量实时弹簧链）。
3. **自由视角 × 任意动作 × 实时凹 Pose 与 2D 无颈头模联调**：
   - 任意标准 52 骨动作 JSON（`idle_breathe / walk_casual / wave_hello / chin_rest / sip_tea / sit_idle / twirl_spin` 等）与自由轨道 360° 旋转/俯仰机位 **60fps 同时生效**；
   - 支持舞台直接拖拽关键关节（手/肘/腰/膝/头）IK/FK 实时凹造型 + 一键导入/导出单帧或循环 Pose JSON；
   - 实时投影 3D `neck / head` 骨骼锚点与 `yaw / pitch / roll` 自动切换 `front / three_quarter / side_90 / back` 无颈 2D 头模，实现全姿势零烘焙 60fps 精绘演出。

### 前置依赖与参考
- 前置依赖：`#024`（Plan A 无颈 2D 头模规范）、`#008`（52 骨标准）、`#009`/`#016`（18 层模块化 `.glb` 部件）
- 参考规范：`kb/zoetrope_head_only_2d_art_and_3d_neck_spec.md`、`kb/zoetrope_stage1_mannequin_and_rig_spec.md`、`kb/zoetrope_full_18layer_wardrobe_and_soft_compression_spec.md`、`kb/graveyard/zoetrope_stage4_animation_and_shader_pitfalls.md`

### 交付验收清单
- [ ] Pass 0 WebGL2 52 骨 `.glb` 实时 G-Buffer 渲染器与现有 Pass 1~5 着色器/涂鸦/战损/换装全链路打通（`<= 8 samplers`）
- [ ] 7 套 52 骨标准动作 JSON × 连续 360° 自由相机（旋转 + 俯仰）60fps 同时生效且 2D 无颈头模贴合无断缝
- [ ] 舞台自由拖拽关节凹 Pose（IK/FK）与无极 Shape Key 半褪（0%→100%）交互验收通过
- [ ] 启动阶段仅先做极简 POC（素体 + 上衣/下裙 + 1 动作/拖拽 + 2D 无颈头模）实机拍板后再全面切主舞台
