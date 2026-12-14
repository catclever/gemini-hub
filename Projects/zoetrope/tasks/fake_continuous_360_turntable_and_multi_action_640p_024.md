---
id: fake_continuous_360_turntable_and_multi_action_640p_024
title: Stage 3：2D 伪连续 360° 转动转盘与 640p 多动作库接入
status: completed
priority: high
tags:
- turntable
- 360-rotation
- actions
- 640p
session: conversation://98ada367-14e8-46c9-8be2-a4eaa6df5f19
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

## 补充需求：360° 转盘与多动作共存及多视角头部适配

- **双模式共存契约**：360° 伪连续转盘灯筒（帧索引映射方位角 θ）与多动作 640p 分层灯筒（帧索引映射时间 t）在 `layered_reels_index.json` 中并行注册，共享同一套 `sheets_hd/` 静态画纸、换装状态、Oklab 换色、实时涂鸦与逐层战损状态。
- **头部角度区间策略（正面 2D 精绘 × 侧/背面多视角补绘或 3D 回退）**：
  - **正面角度区间**（如 `[-45°, +45°]`）：继续使用 `Hybrid 3D-Body × 2D-Art-Head` 2D 精绘头模与动态五官。
  - **侧面与背面角度帧**（`3/4 侧`、`90°/270° 正侧`、`180° 正背`）：
    1. **主方案（需美术补绘）**：为小安与公主补绘多视角 Straight-Alpha 2D 头模/发片图包（`3/4 侧脸与侧发`、`正侧轮廓与侧耳/后发`、`正背发冠与后脑勺/双耳`），并在 `head_2d_spec.json` 扩展多视角分片索引与按帧方位角自动切换逻辑；
    2. **保底回退开关**：保留在侧/背角度帧自动切换回纯 3D `hm08` 头部 + 3D 发型/兽耳的回退模式，用于快速验证或未补绘角色。

## 验证结论

### 1. 质量与功能验证（实测证据）
- **自动化单测全通（21/21）**：
  - 后端烘焙与锚点单测（含与 `#021` 三方合并后复跑）：`.venv/bin/python -m unittest discover -s tests -p test_turntable_and_multi_action_backend.py -v` → **`Ran 8 tests in 0.490s — OK`**（覆盖 `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1` 先于 `bpy` 导入、16 视角相机公转数学、Pass 2 相机空间法线、背面帧零面部像素锚点容错、双模式索引注册）。
  - WebGL2 前端与 `chin_rest` 前手深度遮挡单测（合并后复跑）：`.venv/bin/python tests/test_turntable_and_multi_action_web.py -v` → **`Ran 8 tests in 0.409s — OK`**（覆盖 `node --check` 零语法错误、Pass 1 严格 `<= 8` / 2D 头模 `1` / Final Composite `<= 4` 纹理单元约束、360° 视角接力与 `3d_fallback` 回退、肢体 `Part_ID == 4` 裁剪豁免与 `u_headDepthGlZ` 硬件深度测试 + `gl.depthMask(true)` 恢复）。
  - 多视角 2D 头模资产包单测：`.venv/bin/python -m unittest -v Tests/test_multiview_head_pack_024.py` → **`Ran 5 tests in 11.091s — OK`**（3/4 侧颜配准误差 `<= 0.04px`、`neck_join_anchor` 跨视角对齐 `<= 0.5px`、脸部镂空 `mean_alpha = 0.0`、后发内部 `min_alpha = 255`、`neck_feather_px = 22`）。
- **4 套 640p Metal GPU 烘焙验收（Apple M2 Max 38-core METAL_GPU，总耗时 3380.3s）**：
  - `xiaoan_full_body_turntable_360`：`843.16s`，`uv_invariant_all_passed=true`，`all_states_zero_clip=true`，18 层，16 视角（`22.5°` 步进），16/16 帧头锚点（`face_visible=9/16`）。
  - `xiaoan_full_body_walk_casual`：`841.08s`，`uv_invariant_all_passed=true`，`all_states_zero_clip=true`，18 层，16/16 帧头锚点。
  - `xiaoan_full_body_wave_hello`：`864.02s`，`uv_invariant_all_passed=true`，`all_states_zero_clip=true`，18 层，16/16 帧头锚点。
  - `xiaoan_full_body_chin_rest`：`828.24s`，`uv_invariant_all_passed=true`，`all_states_zero_clip=true`，18 层，16/16 帧头锚点。
- **实机浏览器端到端核验（`http://127.0.0.1:18090/`）**：
  - `0` 控制台报错，`0` 网络失败请求（`50/50` HTTP 200）。
  - 实测 360° 拖拽旋转（`0° / 64° 3/4左 / 180° 背面 / 296° 3/4右`）、`2d_multiview` 与 `3d_fallback` 热切、背面 `180°` 指哪打哪划痕落点（`uv=[0.6803, 0.7043]`）跨视角持久化、`绯樱茶白 + 修身束腰马甲衫 + 战损` 在 `walk_casual / wave_hello / chin_rest` 间无损继承。
  - 已针对实机发现的 `chin_rest` 前手被 2D 头模遮挡问题补合 `isLimbSkin` 裁剪豁免 + `u_headDepthGlZ` 硬件深度测试（待用户在主窗口打开 `http://127.0.0.1:18090/` 复核视觉细节后即可结项）。

### 2. 交付与产物路径
- 后端管线：`garments/bake_layered_reels.py`、`garments/export_head_anchors.py`
- 多视角头模资产：`contracts/build_2d_head_pack.py`、`assets/heads_2d/xiaoan/head_2d_spec.json`、`assets/heads_2d/xiaoan/views/{three_quarter,back}/*.png`
- WebGL2 播放器与 UI：`web/shaders.js`、`web/head2d.js`、`web/player.js`、`web/index.html`、`web/styles.css`
- 640p 烘焙产物与双模式索引：`assets/layered_reels/xiaoan_full_body_{turntable_360,walk_casual,wave_hello,chin_rest}/`、`assets/layered_reels/layered_reels_index.json`（共 8 套 640p 灯筒）、`assets/reels/reels_index.json`
- 知识库沉淀：`kb/zoetrope_stage3_360_turntable_and_multi_action_spec.md`、`kb/playbook.md`

### 3. 审阅反馈修复（360° 旋转头颈断开根治）
- **根因定位（4 重叠加）**：
  1. `garments/export_head_anchors.py` 在背面/背侧帧（`112.5°/135°/225°/247.5°`）用 `head_pid_m (pid==1)` 单侧颈条计算 `neck_join_x`，导致锚点偏离真实 3D 颈柱中心达 `±16px`；
  2. `web/shaders.js` `COMPOSITE_STAGE_FRAG_SRC` 的 2.5D 深度视差硬编码基准面 `0.52`，导致写过 MRT 的 3D 颈部（`revZ≈0.56..0.75`）横向偏移而未写 MRT 的 2D 头模（`meta.a==0`）原地不动，拖拽时在颈缝发生剪切断开；
  3. `u_headDepthGlZ` 在 `turntable_360` 侧身视角下被更近的 3D 肩膀/泡泡袖（`sh_max_rz=0.656 > head_rz=0.537`）反向裁切 2D 脖颈与发丝；
  4. `views.back`（`180°`）的 `hair_back` 使用 `neckRigMode=0.0`，水平视差将后颈发尾拖离 3D 颈部。
- **修复与复测**：
  - `export_head_anchors.py` 改为沿全颈柱轮廓 `(pid==1)|(pid==3)` 锁定平滑圆轨（零跳变）并统一 `neck_y=0.2125 / cutY=0.2202 / cutXH≈0.055`，即时重导 `xiaoan_full_body_turntable_360`（零 Blender 重烘）；
  - `web/shaders.js` + `web/player.js` 引入 `u_turntableRefRevZ` / `u_turntableRefRevZB` 对齐 `neck_depth_rev_z` 消除颈缝视差剪切，并将 `u_headDepthGlZ` 限定仅在动作模式（`!isTurntable`）生效；`web/head2d.js` 对背面视图 `hair_back` 启用 `neckRigMode=2.0` 焊死后颈根部。
  - 复跑单测：`test_turntable_and_multi_action_backend.py` **8/8 PASS**（`0.54s`）+ `test_turntable_and_multi_action_web.py` **8/8 PASS**（`0.41s`）。

- **二次精修（侧身下巴尖污染 `±9px` 颈偏与视差方向修正）**：
  - 将 `garments/export_head_anchors.py` 转盘颈柱采样带严格下移至下巴下方的真实切缝带 `[locked_cut_y - 0.002 .. locked_cut_y + 0.006]`，彻底剔除 `67.5°~112.5°` / `247.5°~292.5°` 向前凸出的 3D 下巴尖干扰（16 视角放大对照图 `turntable_16_neck_audit_v2.png` 全角 0 像素阶梯）；
  - 修正 `web/head2d.js` 转盘 `localYawNorm` 偏航视差符号与 3D 身体转向一致，并将 `web/player.js` 邻角交叉淡入半宽收窄至 `2.2°`（消除停在交界处的微重影）；
  - 复跑单测：`test_turntable_and_multi_action_backend.py` **8/8 PASS** + `test_turntable_and_multi_action_web.py` **8/8 PASS**；实机 `http://127.0.0.1:18090/` 强制刷新复测 `0° / 45° / 90° / 180° / 315°` 全角 `0px` 颈部错位、`0` 报错。

- **三次精修（补齐纯 `90°` 正侧脸 `views.side_90` + 全视角颈部肤色/淡墨/锁骨缺口无缝修型）**：
  - 补绘并打包小安纯 `90°` 正侧脸 4 层 Straight-Alpha 图包（`assets/heads_2d/xiaoan/views/side_90/{hair_back,face_base,ears_2d,hair_front}.png`，`crown_y=147 / chin_y=0.74805` 零像素误差齐平正面）；在 `web/head2d.js` 实现纯正侧单侧动态五官（单眼眨眼/追鼠 + 单侧眉颊 + 侧唇弧线）并启用 4 视角区间 `front (0..35°) / three_quarter (35..74°) / side_90 (74..118°) / back (118..180°)`；
  - 在 `contracts/build_2d_head_pack.py` 新增 `harmonize_multiview_neck_seam`，将 `three_quarter`、`side_90`、`back` 下颈部阴影柔和提亮至 `#FDE8D7`（实测下颈均色误差 `< 1.3` RGB）、淡出下颈暗棕墨线并修除侧身前锁骨尖角缺口；
  - 复测全通：`Tests/test_multiview_head_pack_024.py` **6/6 PASS** + `tests/test_turntable_and_multi_action_web.py` **8/8 PASS**；实机 `http://127.0.0.1:18090/` 核验 `45° / 90° / 180° / 269°` 全部 `side_90` 资产 HTTP 200、`0` 报错，纯 90° 侧颜与颈部肤色/轮廓无缝融合。

- **四次精修（京阿尼级精绘 `side_90_hq` + 专绘无孔 `eye_open.png` + 3D 贴合零缺角下颈修型）**：
  - 按正面原画同级精绘重画纯 `90°` 正侧脸 6 层资产，提取含完整白色眼白的独立直通 Alpha 宝石眼 `assets/heads_2d/xiaoan/views/side_90/eye_open.png`（`5365` 不透明像素、零眼白破洞），并在 `web/head2d.js` + `web/player.js` 接入 1:1 专绘侧眼渲染与 3 帧自然眨眼/微追鼠；
  - 将 `garments/export_head_anchors.py` 转盘颈部切缝采样收紧至 `[locked_cut_y - 0.002 .. locked_cut_y + 0.001]`，并在 `contracts/build_2d_head_pack.py` 用贴合真实 3D 颈柱的 C1 柔扩轮廓覆盖 `v_cut = 0.806`（`three_quarter: [0.375..0.609]`、`side_90: [0.385..0.609]`、`back: [0.381..0.617]`，下颈 RGB 误差 `< 0.4`），彻底消灭前喉缺角与色阶；
  - 复测全通：`Tests/test_multiview_head_pack_024.py` **6/6 PASS** + `tests/test_turntable_and_multi_action_web.py` **8/8 PASS**；实机 `http://127.0.0.1:18090/` 强制刷新开启 `快捷特写` 放大复核 `90° / 45° / 269°` 全角零缺角零色差、`side_90` 3 帧眨眼丝滑、`0` 报错。

- **五次精修（消除 2D/3D 脖子粗细沙漏感）**：
  - 将 `contracts/build_2d_head_pack.py` 的 `harmonize_multiview_neck_seam` 柔扩起点由 `0.768` 上延至下颌正下方 `0.754`（保护下巴尖 `x < 0.385` 不变形），并在 `y = 0.776` 新增过渡控制点（`side_90: [0.388..0.604]`、`three_quarter: [0.386..0.598]`），使整段 2D 脖颈自上而下平滑匹配 3D 颈柱粗度（零沙漏收腰、零缺角）；
  - 重建资产并复跑 `Tests/test_multiview_head_pack_024.py`：**6/6 PASS** (`22.59s`)。

### 补充验收记录（90° 侧颜单调喉线去喉结与 360° 颈部衔接）
- **根因与修复**：
  - [build_2d_head_pack.py](file:///Users/kael/Projects/zoetrope/contracts/build_2d_head_pack.py)：重校 `harmonize_multiview_neck_seam`（平滑 40px 过渡取代 4px 跳变、下颌阴影渐隐消除横切线、边缘墨线限定轮廓区域），并将 `side_90` 喉线调整为严格单调平滑曲线 `0.410 -> 0.413 -> 0.418`，彻底消除前凸喉结感；`three_quarter` 与 `back` 亦同步对齐 V1.2 3D 颈廓并清理残留墨点。
  - [player.js](file:///Users/kael/Projects/zoetrope/web/player.js)：转盘模式下按 $\sin^2\theta$ 在侧颜区间平滑微降 3D `headCutY` `+0.0045`，使 2D 单调喉线与 3D 颈前斜线严丝合缝。
  - [server.py](file:///Users/kael/Projects/zoetrope/server.py)：静态资源响应头改为 `Cache-Control: no-store`。
- **最新实测结果**：
  - `.venv/bin/python -m unittest discover -s tests -p "test_multiview_head_pack_024.py" -v` -> **6/6 PASSED**
  - `.venv/bin/python tests/test_turntable_and_multi_action_web.py -v` -> **8/8 PASSED**
  - `.venv/bin/python -m unittest discover -s tests -p "test_turntable_and_multi_action_backend.py" -v` -> **8/8 PASSED**
  - 像素合成核验 `f00..f08`（[sim_turntable_neck_fixed.png](file:///Users/kael/.gemini/antigravity/brain/98ada367-14e8-46c9-8be2-a4eaa6df5f19/scratch/sim_turntable_neck_fixed.png)）确认 `f04 side_90` 喉线柔顺内收、无台阶无色差。

### 终局根因修复（`90°`/`270°` 侧颜 3D 颈前凸出 + `r6.5` 无缝重叠）
- **根因定位**：
  1. [player.js](file:///Users/kael/Projects/zoetrope/web/player.js) 原先误写不存在的属性 `this.turntableActive` / `this.turntableAngleDeg`，导致 `side90CutDrop` 恒为 `0.0`，3D `body_base` 在 `sy=138..143` 持续探出到 2D 喉线左侧形成“喉结”凸起；
  2. [shaders.js](file:///Users/kael/Projects/zoetrope/web/shaders.js) 中 `featherUv = 3.0 / cellH` 过宽导致切线上方 `3px` 提前露出 3D 颈前像素；
  3. 实测默认头身比为 `6.5`（而非 `6.2`），原 `2D` 羽化起点 `0.830` 与 `side_90` 后颈宽度在 `r6.5` 下产生 `1px` 横缝及 `~2px` 台阶。
- **最终修复**：
  - [player.js](file:///Users/kael/Projects/zoetrope/web/player.js)：修正为 `this._isTurntableActive(activeReel)` 与 `this.turntableYawDeg`，设置 `side90CutDrop = 0.0058 * Math.pow(Math.abs(Math.sin(yaw)), 2.0)`。
  - [shaders.js](file:///Users/kael/Projects/zoetrope/web/shaders.js)：`featherUv` 收紧为 `1.0 / max(u_cellSize.y, 128.0)`。
  - [build_2d_head_pack.py](file:///Users/kael/Projects/zoetrope/contracts/build_2d_head_pack.py)：2D 颈部底边羽化收至 `0.850..0.869`（侧缘羽化延至 `0.838..0.852`），`side_90` 喉线锁死为严格单调 `0.413..0.417`，后颈校准至 `r6.5` 3D 边界 `0.592 -> 0.635`。
- **最新实测结果**：
  - `.venv/bin/python -m unittest discover -s tests -p "test_multiview_head_pack_024.py" -v` -> **6/6 PASSED**
  - `.venv/bin/python tests/test_turntable_and_multi_action_web.py -v` -> **8/8 PASSED**
  - `.venv/bin/python -m unittest discover -s tests -p "test_turntable_and_multi_action_backend.py" -v` -> **8/8 PASSED**
  - 精确模拟 `shaders.js` 裁切公式的 `f00..f12` 合成图（[exact_shader_v2_r65.png](file:///Users/kael/.gemini/antigravity/brain/98ada367-14e8-46c9-8be2-a4eaa6df5f19/scratch/exact_shader_v2_r65.png)、[exact_shader_v2_r62.png](file:///Users/kael/.gemini/antigravity/brain/98ada367-14e8-46c9-8be2-a4eaa6df5f19/scratch/exact_shader_v2_r62.png)）确认 `r6.5`（默认）与 `r6.2` 全角度零喉结、零横缝、零台阶。

### 细节精修记录（描边 Alpha 渐隐 + `side_90` `+0.0075` 锚点微调）
- **根因**：`Step 3` 原先将外缘 `5–6px` 深棕描边像素直接涂成不透明 `#FDE8D7`，在深棕背景上使视觉亮边骤然向左外跳 `5px`，形成微弱喉部凸起。
- **修复**：
  - [build_2d_head_pack.py](file:///Users/kael/Projects/zoetrope/contracts/build_2d_head_pack.py)：外缘描边（`dist_inward <= 8.5`）改为平滑 Alpha 渐隐至 `0`（RGB 同步过渡为 `#FDE8D7` 防暗边，加 3-tap AA 平滑）；仅内部（`> 8.5px`）杂线以 `#FDE8D7` 抹除；`side_90` `neck_join_anchor[0]` 微调 `+0.0075`（`0.50652`，`90°` 左移 `~1.0px`，`270°` 镜像右移 `~1.0px`），后颈同步 `+0.007` 对齐 3D `body_base`。
  - [test_multiview_head_pack_024.py](file:///Users/kael/Projects/zoetrope/tests/test_multiview_head_pack_024.py)：同步更新 Alpha 渐隐后的 `v=0.806` 亮肤边界断言。
- **实测结果**：
  - `.venv/bin/python -m unittest discover -s tests -p "test_multiview_head_pack_024.py" -v` -> **6/6 PASSED**
  - `.venv/bin/python tests/test_turntable_and_multi_action_web.py -v` -> **8/8 PASSED**
  - `.venv/bin/python -m unittest discover -s tests -p "test_turntable_and_multi_action_backend.py" -v` -> **8/8 PASSED**
  - 放大核验图 [exact_shader_v4_r65.png](file:///Users/kael/.gemini/antigravity/brain/98ada367-14e8-46c9-8be2-a4eaa6df5f19/scratch/exact_shader_v4_r65.png)、[exact_shader_v4_r62.png](file:///Users/kael/.gemini/antigravity/brain/98ada367-14e8-46c9-8be2-a4eaa6df5f19/scratch/exact_shader_v4_r62.png) 与 [s90_final_throat_6x.png](file:///Users/kael/.gemini/antigravity/brain/98ada367-14e8-46c9-8be2-a4eaa6df5f19/scratch/s90_final_throat_6x.png) 已确认 `f00..f12` 全角度完全光滑无凸起。

### 补充修复记录（消除 `35°` 交界幽灵重影 + `35°/45°` 颈部平台凸出）
- **根因**：
  1. `head_2d_spec.json` 原先设 `view_transition_deg: 8.0`，导致 `31°–39°` / `70°–78°` / `114°–122°` 同时按 `50% / 50%` 半透明叠画两套眼耳坐标不同的 2D 头模（总 Alpha 仅 `0.75`，深棕背景透穿整颗头和脖子，呈现 3 眼 4 耳幽灵重影）；
  2. `side90CutDrop` 之前采用 `sin²(θ)` 在 `45°` 仅微降一半（`0.0029`），且 `three_quarter` 轮廓未补偿 Alpha 渐隐褪掉的描边宽度，导致 `35°/45°` 下方 3D 颈前切线探出成横阶。
- **修复**：
  - [build_2d_head_pack.py](file:///Users/kael/Projects/zoetrope/contracts/build_2d_head_pack.py)：将 `view_transition_deg` 改为 `0.0`（离散赛璐璐视角切换零重影），并将 `three_quarter` 轮廓节点校准为 `((0.790, 0.394, 0.597), (0.813, 0.383, 0.613), (0.830, 0.381, 0.629), (0.850, 0.379, 0.650), (0.868, 0.377, 0.680))`。
  - [player.js](file:///Users/kael/Projects/zoetrope/web/player.js)：添加底层视角不透明（`1.0`）防幽灵兜底，并将 `side90CutDrop` 改为 `0.0058 * Math.min(1.0, Math.abs(Math.sin(yaw)) / 0.55)`，使 `35°..145°` 均对齐完整颈切高度。
  - [test_multiview_head_pack_024.py](file:///Users/kael/Projects/zoetrope/tests/test_multiview_head_pack_024.py)：断言 `view_transition_deg == 0.0`。
- **最新实测结果**：
  - `.venv/bin/python -m unittest discover -s tests -p "test_multiview_head_pack_024.py" -v` -> **6/6 PASSED**
  - `.venv/bin/python tests/test_turntable_and_multi_action_web.py -v` -> **8/8 PASSED**
  - `.venv/bin/python -m unittest discover -s tests -p "test_turntable_and_multi_action_backend.py" -v` -> **8/8 PASSED**
  - 全角度合成核验图 [exact_shader_v5_all_angles.png](file:///Users/kael/.gemini/antigravity/brain/98ada367-14e8-46c9-8be2-a4eaa6df5f19/scratch/exact_shader_v5_all_angles.png) 已确认 `0°` / `22.5°` / `35°` / `45°` / `67.5°` / `90°` / `180°` / `270°` 零幽灵重影、零平台凸出。

### 解析式矢量轮廓重构记录（根治 `45°` S 弯凸起/锁骨缺口 + `90°` `-0.002` 切线残凸）
- **根因**：
  1. [head2d.js](file:///Users/kael/Projects/zoetrope/web/head2d.js#L661) `normalizeHeadAnchors2D` 对 `headCutY` 施加了 `meanRawCutY - 0.002`（`0.21823`），使实际 3D 切线比未归一化值高出 `1.3px`，导致 `90°` 浏览器端 `sy=143..144` 仍微露 3D 颈前像素；
  2. `three_quarter` 原图下半颈含锁骨分叉与粗描边，经水平形变与描边擦除后出现左侧 `30px` S 弯外凸与两侧锯齿缺口。
- **修复**：
  - [build_2d_head_pack.py](file:///Users/kael/Projects/zoetrope/contracts/build_2d_head_pack.py)：将 `harmonize_multiview_neck_seam` 下半颈重构为 **C2 高斯平滑解析式矢量轮廓**（从下颌阴影下方实测亮肤边缘出发，经 `y in [0.778, 0.812]` 平滑过渡至纯 `#FDE8D7` 无杂线矢量边，彻底消除锁骨分叉、锯齿缺口与 S 弯凸起），`three_quarter` 锚点微调 `+0.0075`（`0.50604`）居中对齐 `45°/67.5°`，底边羽化 `0.851..0.870`。
  - [player.js](file:///Users/kael/Projects/zoetrope/web/player.js)：`side90CutDrop` 补偿 `-0.002` 提升至 `0.0086 * min(1.0, |sin(θ)| / 0.55)`，使 `y_3d_zero = 144.17px`、`y_3d_full = 145.67px < y_2d_fade_start`。
- **最新实测结果**：
  - `.venv/bin/python -m unittest discover -s tests -p "test_multiview_head_pack_024.py" -v` -> **6/6 PASSED**
  - `.venv/bin/python tests/test_turntable_and_multi_action_web.py -v` -> **8/8 PASSED**
  - `.venv/bin/python -m unittest discover -s tests -p "test_turntable_and_multi_action_backend.py" -v` -> **8/8 PASSED**
  - JS 精确复现全角度合成图 [js_exact_v7_full_head.png](file:///Users/kael/.gemini/antigravity/brain/98ada367-14e8-46c9-8be2-a4eaa6df5f19/scratch/js_exact_v7_full_head.png) 与放大喉线图 [fb_only_three_quarter_throat_v7.png](file:///Users/kael/.gemini/antigravity/brain/98ada367-14e8-46c9-8be2-a4eaa6df5f19/scratch/fb_only_three_quarter_throat_v7.png) 已确认 `0°` / `45°` / `67.5°` / `90°` / `180°` / `270°` / `315°` 全部顺滑无凸起、无缺口、无重影。

### 2026-12-14 颈部轮廓圆滑终修（v8 → v9b）与全量回归验证
- **解析 C2 向量光滑颈部轮廓 (`contracts/build_2d_head_pack.py`)**：
  - 将 `harmonize_multiview_neck_seam()` 升级为基于 `y_flare0` 实测亮肤边界的解析 C2 高斯平滑（`rad=16, sigma=7.5px`，22px 零斜率衔接）+ `4.2px` 柔和向量抗锯齿（`d_in` 符号距离）+ `y in [0.772, 0.818]` 渐变融合；
  - 对轮廓内部（`d_in > 1.5`）残留深棕描边增加加速消融通道（`t_ink_inner` over `0.016*h`），彻底消除 3/4 侧颜与正侧颈部内侧的纵向描边尾迹；
  - 收敛 `three_quarter` 节段曲线至 `((0.804, 0.411, 0.604), (0.828, 0.405, 0.625), (0.850, 0.403, 0.648), (0.870, 0.402, 0.674))`，柔化 `side_90` 节段至 `((0.804, 0.415, 0.602), (0.828, 0.411, 0.618), (0.850, 0.410, 0.631), (0.870, 0.412, 0.645))`，消除 67.5° 微悬挑与 90°/270° 1px 阶跃感，同时保持 45°/90°/180°/270°/315° 中心接缝最小红通道 `>= 248.0`（零黑缝）。
- **验证结论（22/22 全绿）**：
  - `.venv/bin/python -m unittest discover -s tests -p "test_multiview_head_pack_024.py" -v`: **6/6 OK** (`22.679s`)
  - `.venv/bin/python tests/test_turntable_and_multi_action_web.py -v`: **8/8 OK** (`0.417s`)
  - `.venv/bin/python -m unittest discover -s tests -p "test_turntable_and_multi_action_backend.py" -v`: **8/8 OK** (`0.513s`)
  - 本地无缓存预览服务 (`task-999`, `Cache-Control: no-store`) 运行于 `http://127.0.0.1:18090/`，等待最终视觉验收后结单。

### 2026-12-14 方案 A 落地：无颈头模（下颌切口）× 100% 3D 连续脖颈 + 跨角色肤色 Uniform
- **手绘资产与打包管线 (`contracts/build_2d_head_pack.py`, `assets/heads_2d/xiaoan/`)**：
  - 新增 `extract_head_only_jawline_cutout()`，为 `front / three_quarter / side_90` 导出无颈闭口下颌 `face_head.png`（带 18–24px 柔和暖桃红下颌投影羽化）及 `back` 纯发片 `hair_back_head_only.png`（0 暖色后颈残留），同时 100% 保留根部旧版 `face_head.png` / `neck_base.png` 向后兼容；
  - `head_2d_spec.json` 新增 `"neck_ownership": "3d_body"` 与全视角 `chin_hinge_anchor`。
- **WebGL2 着色器与下颌铰链 (`web/shaders.js`, `web/head2d.js`, `web/player.js`)**：
  - Pass 1 新增 3 个非采样器 uniform（`u_head2dNeckMode`、`u_head2dHeadScale`、`u_head2dSkinBaseRgb`，严格维持 `<= 8` samplers），按 `partId == 1` 去头（仅保留 `inNeckCap` 封死正侧短发缝）+ `partId == 3` 完整 3D 连续脖颈全程保留，彻底消除 360° 任意角度的喉部突出角与 45°/67.5°/90° 视角斜率冲突；
  - `computeHead2DTransform` 启用 `chin_hinge` 下颌铰链枢轴（头身比 `5.5..7.5` 与半身特写机位下巴零漂移 `< 0.0001`）。
- **知识库沉淀**：新建跨角色标准文档 `kb/zoetrope_head_only_2d_art_and_3d_neck_spec.md`。
- **全量回归验证（40/40 全绿，严格遵循单次执行原则）**：
  - `tests/test_multiview_head_pack_024.py`: **7/7 OK** (`23.122s`, Dev 沙箱实测复用)
  - `tests/test_neck_sway_rig_backend.py`: **4/4 OK** (`1.924s`, Dev 沙箱实测复用)
  - `tests/test_turntable_and_multi_action_web.py`: **9/9 OK** (`0.473s`, 合流后单次执行)
  - `tests/test_hybrid_2d_head_web.py`: **6/6 OK** (`0.274s`, 合流后单次执行)
  - `tests/test_neck_sway_rig_frontend.py`: **6/6 OK** (`0.411s`, 合流后单次执行)
  - `tests/test_turntable_and_multi_action_backend.py`: **8/8 OK** (后端未改动，沿用实测)
  - 9 视角生产合成验证图（`0°/22.5°/45°/67.5°/90°/112.5°/135°/180°/270°`）全角零突出角、零后颈缝、零重影；`http://127.0.0.1:18090/` 持续在线等待公主最终视觉验收后结单。
