---
id: live_zoetrope_realtime_bone_gbuffer_engine_028
title: Live Zoetrope：实时轻量 WebGL2 骨骼 G-Buffer 与自由凹动作引擎（零烘焙方案）
status: completed
priority: high
tags:
- live-zoetrope
- webgl2-gbuffer
- realtime-rigging
- free-posing
- head-only-2d
session: conversation://bdc605a8-1861-4479-8ab0-eb70c58186f6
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

## 验证结论（Live Zoetrope 实时骨骼 G-Buffer 引擎全链路落地）

1. **分体型 `.glb` + 静态 BVH AO + GPU Morph Target 导出（`garments/export_live_assets.py`）**：
   - 纯 Python 单测：`.venv/bin/python -m unittest discover -s tests -p "test_live_assets_exporter.py" -v` → **12/12 PASSED (0.032s)**（覆盖 48 射线余弦半球采样、4px 扩边 UV AO 光栅化、贴身薄壳外向法线对齐与掠射过滤、GLB v2 `COLOR_0`/`targetNames` 校验与增量索引合并）。
   - 实机 Blender 导出：`.venv/bin/python garments/export_live_assets.py --preset all`（29s）及联调 `#031` 后的 `--preset kaelina_curvy`（18.63s），完整产出 `assets/live_parts/xiaoan_full/`（素体 + 26 件部件）、`assets/live_parts/kaelina_curvy/`（素体 + 25 件部件，全部 11 件物理布料服装已达 `cloth=True`）及 `assets/live_parts/live_parts_index.json`，贴身部件 `ao_mean` 正常通透（`underwear_brief=0.890`, `top_fitted=0.965`, `top_puff_sleeve=0.898`）。
2. **WebGL2 Pass 0 实时骨骼 G-Buffer、自由凹 Pose 与既有回归（`web/live_gbuffer.js`, `web/gltf_loader.js`, `web/player.js`, `web/index.html`, `web/styles.css`）**：
   - 专项单测：`PYTHONPATH=. .venv/bin/python -m unittest discover -s tests -p test_live_zoetrope_028.py -v` → **9/9 PASSED (0.622s)**（覆盖 `node --check` 语法、Pass 1 `<= 8 samplers`/`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`/`gl.depthMask(true)` 红线、12-bit UV / 16-bit Reverse-Z / `ANATOMICAL_UV_REGIONS` `Part_ID` 逐位一致性、0%→100% 分段 Morph 插值、解析 2-Bone IK 收敛、5 视角无颈头模投影与 `zoetrope_live_pose_v1` JSON 往返）。
   - 既有前端回归：`.venv/bin/python -m unittest Tests.test_turntable_and_multi_action_web Tests.test_hybrid_2d_head_web Tests.test_kaelina_dual_hair_web_026 -v && node --check web/player.js` → **18/18 PASSED (0 failures)**，离线 640p 灯筒零回退。
3. **浏览器实机端到端验收（`http://127.0.0.1:18090/`）**：
   - WebGL2 浏览器实测 `⚡ 实时骨骼 Live` 模式：**0 Console Errors、0 网络 404**；小安与公主均在 60 FPS 下完成待机/`chin_rest`/`walk_casual` 切换、`3/4 45°`/`背面 180°`/`正面 0°` 2D 无颈头模 5 视角无缝切换、`hem_lift=80%` GPU 实时撩裙与 `🖐️ 拖拽凹造型` 关节点手柄渲染，且已同步补齐镜头按钮 `aria-pressed` 与退出凹造型自动恢复播放体验。
4. **交付追踪**：
   - 新增/修改模块已合并至主干工作区 `/Users/kael/Projects/zoetrope` 并清理全部 `.bak` 与 `_task_028` 草稿文件；架构契约已沉淀至 `kb/zoetrope_live_gbuffer_and_per_preset_cloth_morphs_spec.md`。
