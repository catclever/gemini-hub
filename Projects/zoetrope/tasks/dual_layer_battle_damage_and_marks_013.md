---
id: dual_layer_battle_damage_and_marks_013
title: 双层渲染原研：皮肤伤痕层 × 衣物破损穿透与湿水半透层
status: completed
priority: high
tags:
- research
- rendering
- xiaoan-handoff
session: conversation://98eb6dab-9429-4bf9-8b77-070f0ae860cf
---

# 双层渲染原研：皮肤伤痕层 × 衣物破损穿透与湿水半透层

## 任务目标与背景
Origin: Cross-project architecture design from xiaoan-tamagotchi V3 (companion avatar visual contract).

研究并实现 Zoetrope 纯 2D WebGL2 走马灯引擎的「皮肤 × 衣物双层动态状态叠加」渲染架构：
1. **底层皮肤层（Body Base Sheet · Marks Layer）**：支持基于身体拓扑 UV 锚点动态绘制与叠合多级伤痕/红痕/淤青，并支持随愈合等级（如 16 级 / 4 阶段）平滑退色与淡出；
2. **上层衣物层（Garment Sheet · Damage & Wetness Layer）**：支持动态战损破损蒙版（Alpha 撕裂穿透露出底层素体皮肤与对应位置伤痕）及湿水半透效果（动态调制 Surface Map B 透光通道与贴肤贴合度）；
3. **统一视觉状态契约**：定义与下游业务解耦的 JSON Visual State Payload，确保两层叠加在 60 FPS 运动中严格跟随 3D 褶皱、法线与锁墨描边，零撕裂杂线。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 补充架构约束（2026-12-10 拍板）：三层分离叠合（皮肤 × 3D 内衣薄壳 × 外衣）
- 渲染叠层扩展为三层：**Layer 0 纯皮肤 + 伤痕层** → **Layer 1 贴身内衣 3D 部件** → **Layer 2 外衣 3D 部件**。
- 内衣层独立拥有 `#013` 的 **Alpha 撕裂破损穿透蒙版** 与 **湿水半透通道**，破洞/半透处直接透出 Layer 0 完整皮肤与对应部位伤痕；外衣破损时先透出 Layer 1 内衣（若内衣完整）或叠加穿透至 Layer 0。

## 验证结论（三层战损穿透与皮肤伤痕原研 · #013 交付验收）
- **质量与功能验证**：
  - Blender Metal GPU 三层烘焙：`.venv/bin/python baker/bake_three_layer_reel.py` 退出码 `0`（耗时 `1m19s`），烘出共享深度域 `[z_near=-4.9426, z_far=-4.1156]` 的 `xiaoan_three_layer_damage`（`layer0_skin`、`layer1_innerwear`、`layer2_outerwear`）及 6 张配套画纸（`Layer 0` 严格无内衣）。
  - 合并后契约与三层单测：`.venv/bin/python -m unittest Tests/test_three_layer_damage.py -v` -> **6/6 passed (0.223s)**。
  - 合并后 WebGL2 播放器单测：`node --check` + `.venv/bin/python -m unittest Tests/test_web_player.py -v` -> **5/5 passed (0.519s)**。
- **交付产物**：`contracts/{__init__.py,visual_state.py,visual_state_v1.schema.json}`、`assets/contracts/visual_state_presets.json`、`baker/bake_three_layer_reel.py`、`assets/reels/xiaoan_three_layer_damage/`、`assets/sheets/xiaoan_layer{0_skin,1_innerwear,2_outerwear}_{albedo,surf}.webp`、`web/{shaders,player}.js`、`web/{index.html,styles.css}`、`Tests/test_three_layer_damage.py`。

- **修复日志（2026-12-11）**：修复 [player.js](file:///Users/kael/Projects/zoetrope/web/player.js) 两处问题：1) 单层非三层灯筒不再误用 `tearAmount`/`wetness`，且点击 `#013` 战损/伤痕预设与滑块时自动切至 `xiaoan_three_layer_damage`；2) 新增 `_ensureSheetLoaded` 动态加载并绑定 `reel.json` 各层专属 `default_sheet`（`xiaoan_layer0_skin`、`xiaoan_layer1_innerwear`、`xiaoan_layer2_outerwear` 等）。`node --check` 与 `.venv/bin/python -m unittest Tests/test_web_player.py -v` **5/5 passed**。

- **二次增强日志（2026-12-11）**：
  - `xiaoan_three_layer_damage` 接入同深度域 `hair_bob` 图层（`layer_id=4`，`xiaoan_hair_bob` 默认画纸），确保战损版带完整发型与 3D 遮挡。
  - [player.js](file:///Users/kael/Projects/zoetrope/web/player.js) / [index.html](file:///Users/kael/Projects/zoetrope/web/index.html) 新增 **「点击人物/画纸放置伤痕」** 模式（`#vs-place-mark-mode`）：支持直接点击左侧动态人物反查 `layer0_skin` 12-bit UV 场落点，或点击右侧展开画纸任意位置放置伤痕，支持大小/角度滑块与单条删除。
  - 实测：[test_three_layer_damage.py](file:///Users/kael/Projects/zoetrope/Tests/test_three_layer_damage.py) **6/6 passed (0.276s)**；[test_web_player.py](file:///Users/kael/Projects/zoetrope/Tests/test_web_player.py) **5/5 passed (0.525s)**；`node --check` 退出码 `0`。

- **脸部烟熏感修复（2026-12-11）**：在 [shaders.js](file:///Users/kael/Projects/zoetrope/web/shaders.js#L274-L276) 中对 `HEAD_FACE`（`Part_ID == 1`）关闭内部 3D 法线/AO 折痕描边（仅保留干净的外轮廓与部件边界描边），并提亮眼窝/鼻翼凹陷处 AO（`mix(rawAo, 1.0, 0.68)`），消除面部烟熏感；`node --check` 与 `.venv/bin/python -m unittest Tests/test_web_player.py -v` **5/5 passed (0.522s)**。

- **NPR 三支柱彻底升级（2026-12-11 · 方案 B）**：
  - **支柱 1（[shaders.js](file:///Users/kael/Projects/zoetrope/web/shaders.js)）**：彻底移除原始法线/AO Sobel 折痕（`creaseEdge`），改用视角余弦补偿的 **16-bit 深度跳变轮廓（`depthEdge`）+ 外轮廓 + Part_ID** 干净锁墨线；恢复脸部 3D 水彩立体色带与柔和阴影过渡。
  - **支柱 2 & 3（[bake_three_layer_reel.py](file:///Users/kael/Projects/zoetrope/baker/bake_three_layer_reel.py)）**：为 `HEAD_FACE` 挂载 Blender `Data Transfer` 动漫鹅蛋代理法线传递（`mix_factor=0.82`，随 `mixamorig:Head` 同步运动），对内外衣启用平滑细分（`SUBSURF` level 1）与皮肤柔和 AO 底限，并完成 Metal GPU 全量重烘（耗时 `2m3s`，退出码 `0`）。
  - **实测**：`test_three_layer_damage.py` **6/6 passed (0.262s)**，`test_web_player.py` **5/5 passed (0.519s)**。

- **截图精准定位修复（2026-12-11）**：根据实拍截图查明手臂、脚踝与下巴上的锯齿折线并非法线折痕，而是 `Part_ID` 将连续皮肤网格拆分为 `1(脸)/3(躯干)/4(臂)/5(腿)` 后，8 邻域 `partEdge` 在多边形交界处画出的粗锯齿黑边。已在 [shaders.js](file:///Users/kael/Projects/zoetrope/web/shaders.js#L259-L280) 中将连续皮肤组（`1/3/4/5`）合并为同一描边分组并改用 4 邻域细线；`node --check` 与 `test_web_player.py` **5/5 passed (0.523s)**。

### 撕裂与湿水架构修订要求（2026-12-11 用户拍板）
- **废弃全局随机噪声溶蚀（`fbmTear` 整件衣模碎裂感）**：不再用全局噪声阈值把整件衣服随机挖碎。
- **改用与 Layer 0 伤痕一致的「局部 UV 贴花/印章蒙版（Localized Tear & Wetness Stamps）」机制**：
  - `layer1_innerwear` 与 `layer2_outerwear` 各自维护独立的 `tears[]`（如利刃划口 `slash`、撕扯破洞 `rip_hole`、下摆撕裂 `frayed_hem`、灼洞 `burn_hole`）与 `wet_zones[]`（局部水渍/湿透区域），每条记录携带 `(u, v, radius_uv, angle_rad, intensity)`；
  - 支持与伤痕完全一致的纸娃娃交互（点击动态人物反查该层 12-bit UV 落点或点击衣物画纸任意位置放置破口/水渍），其余未受损衣面保持 100% 完整平整。

- **局部 UV 印章撕裂与水渍改造（2026-12-11）**：
  - 彻底移除 [shaders.js](file:///Users/kael/Projects/zoetrope/web/shaders.js) 中的全局碎裂噪声 `fbmTear` / `u_tearAmount`，复用 `TEXTURE7`（总纹理单元仍 `<= 8`）承载 `Layer 1` / `Layer 2` 局部 `R=tear_hole, G=wet_zone, B=fray_rim` 印章蒙版；未受损衣面保持 100% 完整。
  - [visual_state.py](file:///Users/kael/Projects/zoetrope/contracts/visual_state.py) / [visual_state_v1.schema.json](file:///Users/kael/Projects/zoetrope/contracts/visual_state_v1.schema.json) 与 [player.js](file:///Users/kael/Projects/zoetrope/web/player.js) 新增 `tears[]`（`slash` 利刃划口、`rip_hole` 扯破洞、`frayed_hem` 下摆撕裂、`burn_hole` 灼洞）与 `wet_zones[]`（局部水渍），并支持点击动态人物反查各层 12-bit UV 或点击画纸在任意位置放置/单条删除。
  - 实测：[test_three_layer_damage.py](file:///Users/kael/Projects/zoetrope/Tests/test_three_layer_damage.py) **8/8 passed (0.425s)**；[test_web_player.py](file:///Users/kael/Projects/zoetrope/Tests/test_web_player.py) **5/5 passed**；`node --check` 退出码 `0`。

- **印章注册表、UI 联动与伤痕/破口比例精调（2026-12-11）**：
  - 新增数据驱动印章注册表 [stamps_index.json](file:///Users/kael/Projects/zoetrope/assets/stamps/stamps_index.json) 与 `assets/stamps/{marks,tears}/` 扩展目录，并在 [visual_state.py](file:///Users/kael/Projects/zoetrope/contracts/visual_state.py) 与 [player.js](file:///Users/kael/Projects/zoetrope/web/player.js) 接入 PNG 印章动态加载与校验（后续新增伤口/破损只需丢入透明 PNG 并在 JSON 注册一行，零代码改动）。
  - 实现 `#vs-place-target` 与 `#vs-mark-controls` / `#vs-tear-controls` 条件显隐联动（皮肤伤痕与服装破口完全隔离）。
  - 将服装破口默认半径收紧至 `2.0%`（滑块 `0.5%–7%`，绘制 `baseScale=0.62`）防止多处叠加穿空，并拉开 5 种皮肤伤痕的形状对比度（加粗抓痕、双排齿痕、缝线旧痕、多叶淤青、二次元斜线潮红）。
  - 实测：[test_three_layer_damage.py](file:///Users/kael/Projects/zoetrope/Tests/test_three_layer_damage.py) **9/9 passed (0.252s)**；[test_web_player.py](file:///Users/kael/Projects/zoetrope/Tests/test_web_player.py) **5/5 passed (0.525s)**；`node --check` 退出码 `0`。

- **裙摆 UV 塌缩与极小破口模糊修复（2026-12-11）**：
  - 修复 [bake_three_layer_reel.py](file:///Users/kael/Projects/zoetrope/baker/bake_three_layer_reel.py#L302-L355) 中 `skirt_obj` 与 `bodice_obj` 合并（`join`）前 UV 层名称不一致导致裙摆 UV 塌缩为 `(0.0, 1.0)`（点一下整条裙子消失）的问题，并完成 Metal GPU 重烘（`2m0s`）。
  - 修复 [player.js](file:///Users/kael/Projects/zoetrope/web/player.js#L296-L316) 战损蒙版禁用 Mipmap 模糊（`mipmap: false`）并保底 `slash` 最小像素尺寸，确保 `0.5%` 划口在上衣也能清晰划开。
  - 在 [test_three_layer_damage.py](file:///Users/kael/Projects/zoetrope/Tests/test_three_layer_damage.py#L419-L427) 增加裙摆 UV 分布防回归断言；全量实测 **9/9 + 5/5 passed**。
