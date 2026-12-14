---
id: unified_workbench_hd_expressions_and_closeup_upgrade_023
title: 主工作台深度整合（合入2D动态表情）与 640p 高清精绘五官/双角色升级
status: completed
priority: high
tags:
- ui-unification
- hd-upgrade
- 2d-expression
- art-pipeline
- kaelina
session: conversation://b244d413-f925-4171-8680-a5a2b4349d01
---

# 主工作台深度整合（合入2D动态表情）与 640p 高清精绘五官/双角色升级

## 任务目标与背景
在 #018 跑通「同拓扑头模微雕 + 2D 动态五官机制」与 #020 完成「主舞台合流 + 美术级 PNG 战损印章」的基础上，彻底清理整合多页面混乱的工作台，并集中把人物面部与全局画面精细度拉到美术立绘水准：

### 核心目标与范围
1. **工作台彻底收拢与整洁化（解决目前多入口杂乱问题）**：
   - 将 `#018` 在 `web/layered.html` / `web/layered_player.js` 验证成功的 2D 动态五官与表情叠层（3 帧眨眼、瞳孔追鼠、表情预设、面部特写）整合入统一主工作台 `/`（`web/index.html` + `web/player.js` + `web/shaders.js`），与 `#013` 局部 UV 战损印章（注意设计好 `TEXTURE7` 在皮肤层上与 `#013` 伤痕图层的共存/合并渲染，严守 `<= 8` 纹理单元上限）、`#016/#017` 多层衣橱与多档半褪顺畅并存；
   - 梳理并简化冗余调试入口与旧预览页（如将 `/layered.html` 整理为兼容跳转或清晰分组抽屉，优化主界面信息密度与操作布局，消除杂乱控件）。
2. **灯筒与特写机位高清化（解决 288×288 放大马赛克问题）**：
   - 将多层衣橱灯筒从 `288×288` 升级为 `640×640` 高清档（对齐 `#012` 清晰度），或增加专门的 **半身 / 面部特写高精度机位灯筒**，确保放大看五官、发丝与领口边缘平滑锐利、无大像素块锯齿。
3. **美术级 2D 五官图包与精绘画纸升级（替代 JS 简笔矢量五官）**：
   - 升级动态五官贴图层（`2048×2048` 或独立高精 `eye_socket` / `face` Sprite 图集），用真正精绘赛璐璐质感的多层虹膜、渐变眼影、分根睫毛、唇釉高光替换当前 JS Canvas2D 椭圆曲线；
   - 将 `#015` 归档的 **公主（Kaelina, `kaelina_curvy`）** 赛璐璐皮肤、灰紫瞳发与服饰同步接入主工作台角色切换（与小安 `xiaoan_full` 共用整套升级管线）。

前置依赖：`#018`、`#020`、`#017`。参考：`kb/zoetrope_anime_head_sculpt_and_2d_expression_spec.md`、`kb/zoetrope_stage4_actions_watercolor_and_three_layer_spec.md`、`assets/concepts/concepts_index.json`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 公主拍板定案（2026-12-11）
- **合并交付范围**：`#023` + **`#022`**（彩色锁墨线 + 发丝天使光环 + 屏幕空间纸纹 + 矢量线稿通道预留）一并交付。
- **核心技术破局**：
  1. **Quad-Tile Face-ROI 虚拟表情 Pass**：单张 `1024×1024` 局部高密度图集四象限映射（左/右眼窝 `0.036×0.036 -> 512×512` 像素面积提升 350×；正脸眉/睫/鼻/唇/腮红自动 90° 正立还原至 `512×512`；口腔内侧 `512×512`），`body_base` `TEXTURE7` 专留 `#013` 皮肤伤痕，每 Pass 严格 `<= 8` 纹理单元零冲突。
  2. **双角色双机位 640p 成品灯筒**（快速精悍套）：小安 (`xiaoan_full`) 与公主 (`kaelina_curvy`) 各产出 1 套 `640×640` 全身待机（真实 `idle_breathe` 动作 + 全量 16~18 层衣橱含鞋/手套/颈环/眼镜/茶杯 + 多档半褪）+ 1 套 `640×640` 半身特写待机，支持 `--action` 一键扩烘其他动作。
  3. **混合精绘路线**：`image-generator` 参照定稿立绘生成双角色精绘透明五官 PNG 元件包 + 双角色 2048px 净肤/1024px 赛璐璐服装画纸升级。
  4. **单灯筒全能力合体 & 可用底座**：`#013/#020` 局部战损/湿水/伤痕直接作用于新 640p 多层衣橱、修 `visual_state_presets.json` 键名 bug、640p 纹理按需懒加载、统一 Manifest v3（预留 `#021` `state_axes`）、暴露 `window.ZoetropeStage` 控制 API、收拢 `/layered.html` 并清理历史 `.bak.*`。

## 验证结论（#023 主工作台深度整合 + #022 清透着色器合并交付 · 待公主体验确认）
- **质量与功能验证**：
  - **4 套 `640×640` 成品衣橱灯筒（Metal GPU 全量实烘，全 0 穿模 & 100% UV 不变 & 正 Reverse-Z）**：
    - `xiaoan_bust_closeup_idle_breathe`（11 层, `z=[3.7466, 4.3502]`, `uv_ok=True`, `zero_clip=True`, `481.6s`）
    - `kaelina_bust_closeup_idle_breathe`（10 层含双发型, `z=[3.7530, 4.3568]`, `uv_ok=True`, `zero_clip=True`, `436.56s`）
    - `xiaoan_full_body_idle_breathe`（18 层全量, `z=[3.7165, 4.5334]`, `uv_ok=True`, `zero_clip=True`, `703.16s`）
    - `kaelina_full_body_idle_breathe`（16 层含双发型, `z=[3.7056, 4.5408]`, `uv_ok=True`, `zero_clip=True`, `632.53s`）
  - **混合 AI 精绘资产包**：产出双角色 42+42 张共享高清画纸（`assets/sheets_hd/{xiaoan,kaelina}/`，2048px 纯净素体眼窝 `min RGB >= 234` 零黑瞳渗色）+ 18+18 张 AI 精绘去白边直通透明五官 PNG（`assets/expressions/{xiaoan,kaelina}/` + `expressions_index.json`）。
  - **9 套全量回归单测**：`.venv/bin/python -m unittest Tests/test_unified_workbench_023.py Tests/test_unified_hd_pipeline.py Tests/test_unified_stage_and_stamps.py Tests/test_anime_expressions.py Tests/test_garment_states.py Tests/test_wardrobe_layers.py Tests/test_hd_multistage.py Tests/test_three_layer_damage.py`（**67/67 passed**）+ `.venv/bin/python -m unittest Tests/test_web_player.py -v`（**5/5 passed, 0.528s**）+ 最终微调后 `node --check web/player.js web/expressions.js` & `Tests/test_unified_workbench_023.py`（**12/12 passed, 0.414s**），总计 **72/72 全绿**。
  - **真机 WebGL2 浏览器验收**（`http://127.0.0.1:18090/`，桌面 1440×900）：验证小安 & 公主双角色 × 全身/半身特写 640p 渲染、`Face-ROI HD · 1024px 精绘 PNG` 五官与眨眼/表情切换、公主双发型（女王高马尾/及腰长发）、`#022` 彩色锁墨与发丝天使光环、`#013/#020` 局部战损与伤痕同屏共存及 `/layered.html` 自动重定向，全程 **0 console errors / 0 failed requests**。
- **交付产物与环境清理**：
  - 新增/升级核心代码：`garments/{character_profiles.py,bake_layered_reels.py,hd_sheets.py,state_engine.py}`、`contracts/build_expression_pack.py`、`baker/uv_encoding.py`、`web/{shaders.js,expressions.js,player.js,index.html,styles.css,layered.html,layered_player.js}`、`Tests/{test_unified_workbench_023.py,test_unified_hd_pipeline.py}`；
  - 清理全仓 18 个历史 `.bak.*` 备份文件；本地预览服务已运行于 `http://127.0.0.1:18090/` 供公主验收；规范已沉淀至 `kb/zoetrope_unified_640p_workbench_and_face_roi_spec.md`。

---

### Phase 2 交付升级：回归初心——混合 3D 躯干 × 2D 精绘头模 × 洁净赛璐璐上衣（小安 640p 全身 & 半身特写）

根据用户美术验收反馈（「3D 头模与积木发片精细度远不如 2D 手绘图，回归躯干/动作走 3D、头/发/耳/五官精细部分走 2D 的初心」），完成 Phase 2 混合管线全栈落地并验收：

#### 核心新增/升级产物
1. **小安 2D 精绘头部资产包（`assets/heads_2d/xiaoan/`）**：
   - `hair_back.png` / `face_base.png` / `ears_2d.png` / `hair_front.png`（1024×1024 Straight-Alpha RGBA，与母稿亚像素配准误差 `<= 0.07px`，零白边光晕，22px 颈底羽化）及 `head_2d_spec.json`、`assets/heads_2d/heads_index.json`。
   - 自动化抽取脚本：`contracts/build_2d_head_pack.py`。
   - 洁净赛璐璐泡泡袖衬衫贴图：`assets/sheets_hd/xiaoan/top_sheet_hd.png`（方领翡翠蕾丝、中央绿丝带蝴蝶结、珍珠门襟、44px 暖底色外扩）。
2. **零重烘 16 帧 2D 骨骼锚点导出（`garments/export_head_anchors.py`）**：
   - 直接从全部 4 套 640p 灯筒（小安 + 公主 × 半身特写/全身）12-bit UV & 16-bit 深度帧无损解码 16 帧 `head_anchors_2d`，写入 `layered_reel.json` & `reel.json`；小安 2 套 640p 灯筒已绑定 `head_2d_pack`。
3. **WebGL2 混合合成器与洁净赛璐璐着色器（`web/head2d.js`, `web/shaders.js`, `web/player.js`, `web/index.html`, `web/styles.css`）**：
   - 黄金 FBO 合成顺序：`hair_back` -> 3D 躯干/衣橱（裁除 3D 写实头颅与 3D 头发/兽耳，启用 `u_celCleanMode` 洁净赛璐璐肤色 `#FDE8D7` 对齐，保留 `#013/#020` 战损/湿润/印章/实时涂鸦）-> 2D 精绘脸+动态五官（大虹膜追鼠、3 帧眨眼、表情预设）-> 2D 狐耳（戴帽自动外折 `0.58 rad`）-> 2D 空气刘海前发（8×8 软网格发丝呼吸摆动）-> 可选 3D 前置女巫帽/面饰。
   - 严格维持每 Pass 8/4/1 纹理单元上限（零 `TEXTURE8`）、Straight-Alpha 与 `gl.NEAREST` 不变量；新增 UI 开关 `#hybrid-head2d-toggle`、`#cel-clean-mode-toggle` 与 `window.ZoetropeStage.{setHybridHead2D,setCelCleanMode}`。
4. **知识库沉淀**：`kb/zoetrope_hybrid_3d_body_2d_art_head_spec.md`。

#### ## 验证结论（Dual-Track 双轨验收）
- **Track 1（自动化单测与语法校验）**：
  - `.venv/bin/python -m unittest Tests/test_hybrid_2d_head.py Tests/test_hybrid_2d_head_web.py Tests/test_unified_workbench_023.py Tests/test_unified_hd_pipeline.py Tests/test_unified_stage_and_stamps.py Tests/test_anime_expressions.py` -> **48/48 passed** (`4.932s`)。
  - 修复 `neck_join_xy` / `head_center_xy` 解析与零缝颈部衔接后复测：`node --check web/head2d.js` + `.venv/bin/python -m unittest Tests/test_hybrid_2d_head_web.py Tests/test_hybrid_2d_head.py` -> **13/13 passed** (`0.341s`)。
- **Track 2（端到端实时 WebGL2 浏览器目视验证 & 环境状态）**：
  - 在 `http://127.0.0.1:18090` 完成 1440×900 实时 WebGL2 四场景目视验收（`console_errors=0`, `failed_requests=0`）：
    1. 小安全身 640p（125 FPS）：2D 头模端正贴合颈肩、比例和谐、洁净赛璐璐衬衫清晰；
    2. 小安半身特写中性态：颈部 22px 羽化无缝衔接 3D 项圈与锁骨、零颈缝、日系手绘精绘质感；
    3. 小安半身特写「微笑 + 战损演示」（83 FPS）：单肩滑落 + 湿润透肉 + 胸口咬痕印章与 2D 微笑表情稳定共生；
    4. 小安半身特写「狐耳帽混搭」（118 FPS）：3D 女巫帽稳坐前额发际上方不压眉眼，2D 狐耳自然向两侧外折无穿模。
  - **预览台状态**：已遵照用户要求关闭 `18090` 预览服务，后台零残留进程；仓库已清理全部 `.bak.*` 文件。

---

### Phase 2.1 深度打磨交付：响应用户 4 项实机验收反馈

针对用户实机体验后提出的 4 项精准反馈（体态与服装呆板、换装款式与画线缺失、狐耳与泡泡袖压扁失效、划痕拾取偏移且点上衣破在裙子上），完成全链路重塑与验收：

1. **体态与服装立体化（保持自然 ~6.2 头身比，不放大成大头娃娃）**：
   - 重建窄肩溜肩版 `xiaoan_full`（`mannequins/body_presets.json`、`mannequins/build_mannequins.py`：`UB=67.3cm`、`W=64.7cm`、`Hip=99.5cm`、`WHR=0.650`，`13,380` 顶点与 `uv_sha256` 100% 一致）及松弛 A-pose `idle_breathe`（`actions/library.py`）。
   - 重塑 `parts/build_parts.py` + `garments/state_engine.py` + `garments/bake_layered_reels.py`：上衣收腰束入高腰裙、水滴灯笼袖、18 折立体百褶裙、正面包肩森林短斗篷、16 帧呼吸布料微摆；`u_celCleanMode` 严格限定仅作用于皮肤以恢复衣服 3D 折痕阴影。
   - 生成并自动化映射全套 9 张手绘赛璐璐高清服饰画纸（`contracts/build_cel_wardrobe_sheets.py`），同步根治 Blender 5.0 macOS Metal `path_cache_get()` 启动 UAF 竞态（`baker/bake_action_reels.py` 注入 `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1` 并记入公墓 `kb/graveyard/blender5_macos_metal_binary_archive_uaf_race.md`）。
2. **多款式衣橱换装 + 舞台 60fps 衣服上直绘画线**：
   - 将 `top_fitted`（修身束腰马甲衫）、`bottom_skirt_pleated_long`（学院百褶长裙）、`bottom_shorts`（修身花边短裤）增量烘入小安 640p 灯筒（`layer.variants`），Drawer 01 新增款式换装面板与 4 套 Oklab 配色主题。
   - 舞台下方新增互斥工具栏 `#stage-tool-bar`（`互动观览 / 舞台画笔 / 指哪打哪划痕`），支持直接在主舞台衣服/皮肤上 60fps 拖拽画线（含 UV 跨岛防拉丝保护），并恢复衣橱模式下的 `#uv-guide-overlay`。
3. **真·狐耳压扁与泡泡袖显著受压**：
   - 新增 1024×1024 Straight-Alpha 2D 压扁飞机耳 `ears_2d_compressed.png` 与 2D 森林女巫帽 `headwear_witch_hat_2d.png`，修复 `ear_acc === "compressed"` 联动缺失并升级 `24×24` 软网格；强化 `top_puff_sleeve:compressed` 袖宽收缩 `>= 25%` 并提供 Drawer 01 一键快捷开关。
4. **16-bit 深度指哪打哪划痕 + 逐层独立破损零串裙子**：
   - 提取 CPU `depthImageData` 执行 16-bit Reverse-Z 最近深度拾取（杜绝背部披风劫持正面点击）+ 破口穿透（二次点击破口直达内衣/皮肤）；改为逐层/逐款式独立 `wardrobeLayerDamages` 纹理彻底消除点击上衣克隆破洞到短裙的问题；增强浅色衣物焦墨破口描边。

#### ## 验证结论（Phase 2.1 Dual-Track 双轨验收）
- **Track 1（自动化单测与烘焙门禁）**：
  - 640p 重烘门禁：`xiaoan_full_body_idle_breathe`（`z=[3.7036, 4.4313]`, **`uv_ok=True, zero_clip=True`**）与 `xiaoan_bust_closeup_idle_breathe`（`z=[3.7436, 4.1975]`, **`uv_ok=True, zero_clip=True`**）双双达成零穿模与 UV 比特一致；`export_head_anchors.py` 导出自然比例 16 帧锚点（`scale=0.2650` / `0.6875`）。
  - 单元测试汇总：**86 / 86 PASS（0 失败）**——前端 5 套 `41/41 OK`（`1.696s`，含新增 `Tests/test_workbench_phase21_fixes.py`）+ 后端 5 套 `45/45 OK`（含 `test_mannequins`, `test_actions_and_ik`, `test_garments_phase21`, `test_hybrid_2d_head`, `test_unified_hd_pipeline`）+ `node --check web/player.js` 通过。
- **Track 2（端到端实时 WebGL2 浏览器四场景核验 & 现场修复）**：
  - 在 `http://127.0.0.1:18090/`（1440×900，120 FPS，`console_errors=0`, `failed_requests=0`）完整验收 4 大场景：
    1. 小安全身 640p 窄肩收腰百褶裙 + 自然 ~6.2 头身比例 PASS；
    2. 多款式换装（修身束腰马甲衫 + 修身花边短裤 / 学院百褶长裙热切）PASS；
    3. 舞台画笔在白衬衫上直接画线 + 指哪打哪点击白衬衫仅在 `上衣` UV `(0.26, 0.61)` 出现利刃划口且裙子零串层克隆 PASS；
    4. 半身特写 640p 戴 2D 女巫帽 + 披肩短斗篷 + 狐耳压扁 + 泡泡袖受压——实测发现并立即修复 Pass 5 `gl.depthMask(false)` 跨帧阻断清深度缓存 Bug，硬刷新复测 120 FPS 全身躯干/斗篷/压扁狐耳/女巫帽完整显示 PASS。
  - **知识库沉淀**：`kb/zoetrope_phase21_tailored_wardrobe_and_depth_interaction_spec.md`、`kb/graveyard/blender5_macos_metal_binary_archive_uaf_race.md`；临时核验预览台 `18090` 已关闭待用户指令随时拉起。

---

### Phase 2.2 交付（Stage 1 + Stage 2 合并波次）：真人比例回归、真实胸型 A+B+C、三层帽发夹心、MRT 层间接触阴影与纯净「指哪打哪」划痕

1. **Stage 1 V1.2 真人比例回归 & 纯净「指哪打哪」划痕整合**：
   - 将 `xiaoan_full` 无损恢复为 Stage 1 V1.2 真人比例（`H=1.6044m, Bust=87.1cm, UB=71.1cm (+16.0cm), W=68.2cm, Hip=99.1cm`，`13,380` 顶点与 `uv_sha256` 100% 一致），保留松弛 A-pose、收腰 18 折百褶、多款式衣橱与 2D 精绘头模。
   - 精简抽屉 03 划痕面板，隐藏旧版手动目标层下拉与区域按钮（`#vs-legacy-manual-controls`），全站统一为唯一的 **`⚔️ 指哪打哪划痕`**（16-bit Reverse-Z 深度拾取 + 破口穿透 + 逐层独立破损隔离）。
2. **真实立体胸型 A + B + C 全套实装（覆盖纯素体、内衣、紧身/宽松外衣、半褪与战损透肉）**：
   - **方案 A**：`web/shaders.js` 新增 `u_realisticSkinVolume`（默认 ON），按 `Part_ID` 分区——脸颈维持洁净平涂无缝接 2D 头，躯干胸部恢复 Cycles 真 3D AO（暖桃红暗部）、平滑解剖缠绕漫反射、暖色 3S 次表面散射带与柔和上斜坡高光（零皮肤 Sobel、严守 8 纹理单元）。
   - **方案 B**：`garments/hd_sheets.py` 升级为 `.glb` 3D 三角面 UV 精准投影绘制 2048px 解剖光影素体画纸 + 512px `surface_map`（小安 & 公主双角色同步升级，眼眶零暗色渗漏）。
   - **方案 C**：`parts/build_parts.py` + `garments/bake_layered_reels.py` + `contracts/build_cel_wardrobe_sheets.py` 为内衣/吊带/马甲/泡泡袖注入下胸缘托举轮廓、温和胸谷起伏、加宽披肩前领口、清除压缩上衣灰斑，并加入 16 帧循环无缝的呼吸胸型微动（全状态 `0/0` 穿模）。
3. **三层帽发夹心投影 & MRT 层间深度接触阴影**：
   - 将 2D 女巫帽无损拆分为 `headwear_witch_hat_back_2d.png`（后帽檐）、`headwear_witch_hat_shadow_2d.png`（曲面柔影）与 `headwear_witch_hat_front_2d.png`（前冠），并在 `web/head2d.js` / `web/shaders.js` 新增 `u_hatCrownCompress` 发冠压服与 8-Pass 夹心渲染顺序。
   - `this.layerFbo` 升级 MRT `COLOR_ATTACHMENT1`（`layerMetaTex`），在最终合成 Pass（严格 2 纹理单元）执行 8 方向深度差邻域采样，为领口/裙腰/披肩/肩带/袜口自动投下柔和层间接触阴影（`#contact-shadow-toggle`，默认 ON）。

#### ## 验证结论（Phase 2.2 Dual-Track 双轨验收）
- **Track 1（烘焙门禁 & 全量单测）**：
  - 640p 双机位单波次重烘双双一次通过：`xiaoan_full_body_idle_breathe`（`z=[3.7044, 4.4301]`, **`uv_ok=True, zero_clip=True`**）与 `xiaoan_bust_closeup_idle_breathe`（`z=[3.7436, 4.1965]`, **`uv_ok=True, zero_clip=True`**）；自然 16 帧锚点导出完成（`scale=0.2650 / 0.6875`）。
  - 全量单测 **101 / 101 PASS（0 失败）**：前端 6 套 `48/48 OK`（`1.701s`，含新增 `Tests/test_workbench_phase22.py`）+ 后端 6 套 `53/53 OK`（含新增 `Tests/test_phase22_bust_and_hat_sandwich.py` 及修复 `test_garments_phase21.py` 规范目录读取后的 `11/11 OK`）。
- **Track 2（端到端实时 WebGL2 三场景核验）**：
  - `http://127.0.0.1:18090/`（1440×900，**120 FPS**，`console_errors=0`, `failed_requests=0`）：
    1. 全身 640p V1.2 真人比例 + 精简纯指哪打哪抽屉 + 点白衬衫仅破 `上衣` UV `(0.22, 0.66)` 且短裙零串层 PASS；
    2. 半身特写 640p 独立内衣 & 裸露纯素体下，真实胸型 A+B+C 锁骨/胸谷/下胸柔影与柔光表现自然立体、脸颈零接缝无烟熏 PASS；
    3. 半身特写 640p 戴 2D 女巫帽 + 包肩短斗篷下，三层帽发夹心（刘海自然穿出帽口 + 曲面帽檐投影 + 发冠压服 + 压扁狐耳）与 MRT 层间接触阴影 120 FPS 完整稳定 PASS。
  - **知识库 & 预览台**：已沉淀 `kb/zoetrope_phase22_realistic_bust_hat_sandwich_and_contact_shadow_spec.md`；临时核验服务 `18090` 已停机。

---

### Phase 2.3 终极打磨交付：零吊带穿模、零颈部绿角、戴帽 100% 真塞发、`1:6.5` 头身比、纯净 4 灯筒控制台、款式热切修复与指哪湿哪局部水渍

1. **彻底消除 `inner_top` 穿模与颈部绿色肩带角**：
   - 修正 `garments/state_engine.py` `_deform_puff_sleeve_compressed` 仅对真实袖子顶点收缩（通过 `_measure_torso_outer_x_by_z` 严格隔离胸壁，胸侧受压余量锁定 `>= 10.8mm`），在 `parts/build_parts.py` 中重构四层同心壳层余量（`underwear_bralette +4.4mm` → `inner_top_camisole +5.2..5.6mm` 纤细肩带收于衬衫下 → `top_puff_sleeve +12.0mm` 并下移薄化肩带贴合肩峰 → `outerwear_cloak >= 18mm` 领口包裹），增量补烘小安全身与半身特写四层达成 **`uv_ok=True, zero_clip=True`**。
2. **戴帽 100% 真·塞发（`hair_front_hat_tucked.png` & `hair_back_hat_tucked.png`）**：
   - `contracts/build_cel_wardrobe_sheets.py` 沿帽檐曲线生成精确 Straight-Alpha 塞发贴图（帽冠上方露发像素从 `30,652 px` 降至 `72 px`，下降 `99.76%`）；`web/head2d.js` 与 `web/player.js` 在戴帽时自动热切为塞发版（且关闭冗余顶点挤压，零畸变）。
3. **校准回 `1 : 6.5` 初始头身比 + 实时头身比滑条（`5.5 ~ 7.5`）**：
   - `garments/export_head_anchors.py` 将默认锚点校准回 `1 : 6.47 ~ 6.5` 头身（`full_body=0.2140`、`bust_closeup=0.5736`），并对 `face_base.png` 下巴以下颈底做幂等 `1.14×` 柔展消除衔接阶差；抽屉 02 新增 **`#head-ratio-slider`（`5.5–7.5 头身`，默认 `6.5`）** 及 `window.ZoetropeStage.setHeadBodyRatio(ratio)`。
4. **控制台清理旧模型 + 修复多款式换装切换 Bug**：
   - `assets/reels/reels_index.json` 与 `assets/layered_reels/layered_reels_index.json` 彻底移除全部 7 套旧单层及 2 套 288p 演示灯筒，仅留 4 套正式 640p 多层衣橱灯筒（`bake_layered_reels.py --register-index` 同步屏蔽旧演示回灌，前端 `isProduction640ReelEntry` 严格过滤）。
   - 修复 `web/player.js` `normalizePackSpecs` / `setLayerVariant` 对 `variants[].id` 与对象式 `sheet: {albedo, surf}` 的覆盖解析与跨款式状态自动复位 `"worn"`，并在 `bake_layered_reels.py` 双写 `id` + `variant_id`。
5. **消除干燥内衣/布料误放光 + 「💧 局部水渍」接入指哪打哪**：
   - 将全部 11 张棉质/蕾丝衣物 `surface_map` 统一修正为哑光棉布（`R=48` `FABRIC_COTTON`, `A=0` 零自发光），并在 `web/shaders.js` 中仅允许真正宝石/符文材质（`matId > 52.5`）发射 `surfGlow`，大幅压低干燥衣物反光同时拉高局部湿润透肤与水光对比。
   - 在 **`⚔️ 指哪打哪`** 工具栏与抽屉 03 集成 **`💧 局部水渍（指哪湿哪）`**（直接写入 `TEXTURE7` `G=255, R=0, B=0`，点哪湿哪不破洞，裸肤留水珠光泽）。

#### ## 验证结论（Phase 2.3 Dual-Track 双轨验收）
- **Track 1（增量烘焙 & 自动化单测）**：
  - 增量 4 层烘焙（`underwear_top,inner_top,top,outerwear`）双机位一次通过：`xiaoan_full_body_idle_breathe`（`325.4s`, `uv_ok=True, zero_clip=True`）与 `xiaoan_bust_closeup_idle_breathe`（`337.86s`, `uv_ok=True, zero_clip=True`）；16 帧 `1:6.5` 锚点导出完成。
  - 自动化单测 **117 / 117 PASS（0 失败）**：前端 7 套合入后复测 **`60 / 60 OK`**（`2.183s`，含新增 `Tests/test_workbench_phase23.py`）+ 后端 6 套 **`57 / 57 OK`**（`17.933s`，含新增 `Tests/test_phase23_polish.py`）。
- **Track 2（端到端实时 WebGL2 终极四场景核验）**：
  - `http://127.0.0.1:18090/`（1440×900，**120 FPS**，`console_errors=0`, `failed_requests=0/50`）：
    1. 控制台仅显示 4 套正式 640p 灯筒，默认 `6.5 头身` 且实时滑条 `6.5 ↔ 7.0` 丝滑无错 PASS；
    2. 全身 640p 热切 `修身束腰马甲衫` + `修身花边短裤` / `学院百褶长裙` 实时正确渲染 PASS；
    3. 半身特写 `独立内衣` 干燥时纯哑光零放光，点击 `💧 局部水渍` 在 `独立内衣·上` UV `(0.17, 0.70)` 精准晕开不破洞局部水渍 PASS；
    4. 半身特写 `完整日常` + `🎩 戴女巫帽` + `🧥 披肩短斗篷` 下：**0 处帽顶露白发、0 处吊带竖条纹穿模、0 处颈根绿色肩带角**，120 FPS 清晰稳定 PASS。
  - 临时核验预览台 `18090` 已停机；双域饰品挂点体系已另建 `backlog` 卡片 **`#027` (`dual_domain_accessory_rigging_027`)**。

- **补充热修（移除颈部默认绿色项圈条）**：确认脖子上那条横向绿痕为旧 3D `neckwear`（`颈饰·祖母绿丝带项圈`）默认开启并与披肩/2D 脖颈微穿插所致；已在 [player.js](file:///Users/kael/Projects/zoetrope/web/player.js)、[character_profiles.py](file:///Users/kael/Projects/zoetrope/garments/character_profiles.py) 与小安双机位 `layered_reel.json` 中将 `neckwear` 默认设为 `"removed"`（`#027` 迁移至 2D 语义挂点前默认保持纯净脖颈），复测 `Tests/test_workbench_phase23.py Tests/test_phase23_polish.py` **22/22 PASS**（`1.618s`），并重新拉起 `http://127.0.0.1:18090/` 供用户验收。

- **补充热修（修复脖颈肤色断层与偏红暗影）**：
  - 排查并定位三处肤色阶差：① `web/shaders.js` 中 `u_realisticSkinVolume` 对 `partId == 3`（从下颈/喉部延续至胸部）二次叠加了偏深砖红的 `warmSkinShadow = vec3(0.87, 0.67, 0.63)`，导致下颈相对 2D 颈骤降成深橘褐；② 缺失 `headCutY` 以下从头颈平涂到锁骨/胸型立体光影的平滑过渡带；③ `face_base.png` 下巴下方鲑鱼红阴影过重且下方突然转浅造成横向色带分割。
  - 修复：[shaders.js](file:///Users/kael/Projects/zoetrope/web/shaders.js) 中改用单次柔和暖桃色阴影 `vec3(0.95, 0.80, 0.77)`、正面受光保持中性 `vec3(1.0)`、并沿 `u_head2dCutParams` 添加颈-锁骨垂直平滑过渡桥（`bustVolumeBlend`）；[build_cel_wardrobe_sheets.py](file:///Users/kael/Projects/zoetrope/contracts/build_cel_wardrobe_sheets.py) 幂等柔化 `face_base.png` 下巴阴影过渡；[test_workbench_phase22.py](file:///Users/kael/Projects/zoetrope/Tests/test_workbench_phase22.py) 同步更新校验常量。
  - 验证：4 套核心回归单测 `36/36 PASS`（`2.008s`），`18090` 实机 WebGL2 120 FPS 无项圈常态与戴帽+披肩态脖颈肤色平滑自然、`console_errors=0`。

- **补充热修（脖颈轮廓台阶 & 披肩喉扣蝴蝶结恢复 & 肩部擦边消除）**：
  - [contracts/build_cel_wardrobe_sheets.py](file:///Users/kael/Projects/zoetrope/contracts/build_cel_wardrobe_sheets.py) 幂等展宽 `face_base.png` 颈底对接斜方肌并淡出底层描边，[garments/export_head_anchors.py](file:///Users/kael/Projects/zoetrope/garments/export_head_anchors.py) 微调 `head_cut_y`（`0.5503` / `0.2197`），[web/shaders.js](file:///Users/kael/Projects/zoetrope/web/shaders.js) 在 `headCut` 衔接带内抑制 3D 颈裁切边锁墨（彻底消除左右台阶角）。
  - [parts/build_parts.py](file:///Users/kael/Projects/zoetrope/parts/build_parts.py) 删除悬空小圆球，重构 `_build_outerwear_cloak` 在喉部蝴蝶结区闭合（`phi_gap = 4.5°->6.5°`）并在其下平滑 A 字敞开，同时将肩臂防穿模胶囊余量提升至 `+0.042 * scale_h` 彻底消除肩部擦边隙缝；已增量补烘双机位 `outerwear`（`uv_ok=True, zero_clip=True, time=86.75s`）。
  - 验证：4 套回归单测 `36/36 PASS`（`2.305s`），`18090` 实机 WebGL2 `120 FPS`（`console_errors=0`, `0/50` 请求失败）核验常态裸颈与戴帽披肩态通过。

### 斗篷结构回滚记录（Capelet Rollback to Pre-Throat-Closure Version）
- **变更文件**：`parts/build_parts.py` 中 `_build_outerwear_cloak` 按备份精确回滚至前一版本（保留宽 V 领口 `phi_g = 22..30°` / `phi_gap = 26..44°` 与金色胸扣造型），同时**完整保留**已验证通过的颈部肤色平滑过渡（`web/shaders.js`、`contracts/build_cel_wardrobe_sheets.py`、`assets/heads_2d/xiaoan/face_base.png`、`garments/export_head_anchors.py`）以及默认隐藏绿色颈饰项圈（`neckwear: removed`）等其余修复。
- **增量重烘验证**：仅对 `outerwear` 层执行主机 Metal GPU 增量重烘（`garments/bake_layered_reels.py --character xiaoan --camera {bust_closeup,full_body} --action idle_breathe --only-layers outerwear --register-index`），全部完成（`xiaoan_full_body_idle_breathe` 输出 `uv_ok=True, zero_clip=True, time=84.21s`，两机位总耗时 `2m55s`）。
- **单测与实机验收**：
  - 单测 `.venv/bin/python -m unittest Tests/test_garments_phase21.py Tests/test_phase22_bust_and_hat_sandwich.py Tests/test_phase23_polish.py -v` **29/29 通过**（`2.305s`）。
  - Playwright WebGL2 实机硬刷新 `http://127.0.0.1:18090/` 验证：`0` console errors、`0 / 50` network failures、`114–120 FPS (12 FPS)`，实机截图 `final_step_44.png` 确认回滚后的宽 V 领斗篷与顺滑颈部、零绿色颈饰线共存正常。

### Live2D 级头颈拆层蒙皮与 2.5D 视差微转头升级（Phase 2.3 Neck-Sway Polish）
- **根因消除**：根治了 2D 头模刚体旋转导致的脖子根部「跷跷板打滑」及边缘扫过 3D 颈窝 AO 导致的发暗感，并将纯 2D 钟摆歪头升级为自然 2.5D 立体微转头（零 Blender 3D 重烘、严守 `HEAD_2D_SPRITE_FRAG_SRC` `1 sampler2D` 预算）。
- **核心变更**：
  - `contracts/build_cel_wardrobe_sheets.py`：新增通用幂等拆层 `split_head_and_neck_layers()`（CLI `--split-head-neck`），沿弧形下颌线将 `face_base.png` 自动拆分为 `face_head.png` 与向上延伸 `+44px` 无描边颈柱的 `neck_base.png`（中性姿合成误差 `RGB MAE = 0.042/255`，原 `face_base.png` 完整保留作回退），并在 `assets/heads_2d/xiaoan/head_2d_spec.json` 写入 `layers.neck_base`、`layers.face_head` 与 `anchors.skull_pivot = [0.49902, 0.72805]`。
  - `garments/export_head_anchors.py`：新增 `smooth_and_extract_head_pose_2d()` 对 16 帧循环锚点做 2-pass 周期平滑（收尾无缝衔接），将夸张的 `±5.2°` 钟摆滚转角阻尼收敛至自然幅度（`[-1.81°..+1.78°]`），并新增 `head_yaw` / `head_pitch` 导出至全部 4 条 640p 正式灯筒（耗时 `1.03s`）。
  - `web/shaders.js` + `web/head2d.js` + `web/player.js`：在 `HEAD_2D_SPRITE_VERT_SRC` 新增 `u_neckRigParams` 与 `u_parallaxParams`，实现 `neck_base` 锁骨根部 `0%` 焊死 + 上端颈椎 `35%` 柔和弯曲（含未拆层旧包的 `mode=2.0` 兼容衰减），`face_head` 绕颅底枢轴 `skull_pivot` 转动；Pass 2a 优先绘制 `neck_base`，并与五官 Canvas2D 及前后发/兽耳/巫师帽联动输出反向 2.5D 视差与近大远小透视。
- **验证结论**：
  - 新增后端与前端专属单测 `Tests/test_neck_sway_rig_backend.py`、`Tests/test_neck_sway_rig_frontend.py`，合流后与全套工作台/2D头/表情单测共 11 套一次跑通：**87/87 通过**（`5.870s`）。
  - Playwright WebGL2 硬刷新 `http://127.0.0.1:18090/` 实机验收：`neck_base.png`、`face_head.png`、`head_2d_spec.json`、`layered_reel.json` 均 `200 OK`，`0` console errors、`0` network failures；左右跟鼠微转头实机截图 `final_step_59.png` 确认下颌顺滑滑过颈柱零裂隙、锁骨与斗篷领口接缝纹丝不动且无发暗晕边。

### 颈肩交界「小角角凸起」精细修复
- **根因**：3D `body_base` 原本使用水平直切线 `headCutY` 且横坐标跟随摆动中的 `head_x`，在斜方肌展开处比 2D 脖颈略宽 3–8.7px，形成左右两侧突出的平直小台阶。
- **修复**：
  - `web/shaders.js`：将水平直切改为以颈根为中心的弧形斜方肌切线 `effectiveCutY = headCutY + smoothstep(headCutXHalf * 0.35, headCutXHalf * 0.56, dxNeck) * (headCutXHalf * 0.064)`，自然顺沿斜方肌坡度过渡。
  - `web/head2d.js`：将 `headCutCenterX` 锁定为静止的 `neckX`（替代摆动 `head_x`），确保 16 帧全周期左右对称贴合。
- **验证**：前端 4 套回归单测 **31/31 通过**（`1.485s`）；`http://127.0.0.1:18090/` 硬刷新 `0` 报错/`0` 失败，`final_step_71.png` 300% 像素放大确认颈部到斜方肌呈单一顺滑弧线、左右凸角彻底消除。

### 颈部 C¹ Hermite 连续凹弧圆润化精修
- **根因**：`face_base.png` 原先在 `ny ≈ 810..825` 处存在一段外鼓折角与描边骤断，在 300% 特写下呈现约 2px 的微小外凸。
- **修复**：在 `contracts/build_cel_wardrobe_sheets.py` 新增幂等函数 `smooth_neck_trapezius_c1_curve()`（CLI `--smooth-neck-c1`），采用亚像素 Alpha 积分半宽 + 7-tap 高斯滤波 + C¹ Hermite 样条将下颈段重塑为单调圆润凹弧，并沿弧线延续柔化暖棕赛璐璐细边自然汇入 3D 斜方肌，同步重切 `face_head.png` / `neck_base.png`（`neutral_rgb_mae=0.040`，写入 `qa_metrics.neck_trapezius_c1_smoothed = true`）。
- **验证**：`Tests/test_neck_sway_rig_backend.py` + `Tests/test_hybrid_2d_head.py` **11/11 通过**（`1.940s`）；`http://127.0.0.1:18090/` 硬刷新 `0` 报错/`0` 失败，`final_step_83.png` 300% 颈部特写确认左右颈肩轮廓圆润连续、小凸起彻底消除。

### 露肩场景描边平滑与去毛边精修（兼对齐 #024 并发测试兼容）
- **根因**：露肩状态下可见两处细微瑕疵：1) `face_base.png` 下颈段拉伸时把原图底部羽化拖尾带出轮廓形成两侧淡色毛边；2) `web/shaders.js` 原 `cutEdgeZone` 轮廓抑制区过宽，误把裸露的 3D 斜方肌与肩部赛璐璐描边全部压掉，露出 640p 裸锯齿。
- **修复**：
  - `contracts/build_cel_wardrobe_sheets.py`：在 `smooth_neck_trapezius_c1_curve()` 补齐解析外轮廓裁剪（彻底清除外溢羽化毛边）、清除下方残留半透明行，并沿精确 C¹ 凹弧绘制等宽矢量平滑暖棕细边，重切 `neck_base.png` / `face_head.png`（`neutral_rgb_mae=0.0415`）。
  - `web/shaders.js`：在 `body_base` 裸皮上叠加基于 `smoothCov` 的亚像素抗锯齿暖棕细边，并将 `cutEdgeZone` 抑制严格收窄回被 2D 脖颈覆盖的内侧切口，使裸肩 3D 轮廓与 2D 脖颈细边自然衔接。
  - 兼容对齐：`Tests/test_neck_sway_rig_frontend.py` 与 `Tests/test_hybrid_2d_head_web.py` 适配另一会话 `#024` 新增的 4 采样器双帧转台合成与 `_renderLayeredSceneToFbo`，同时完整保留 `#024` 所有改动与颈部蒙皮/细边功能。
- **验证**：后端 2 套单测 **11/11 通过**（`1.964s`），前端 2 套单测 **12/12 通过**（`0.688s`）；`http://127.0.0.1:18090/` 切换「独立内衣」露肩实机硬刷新 `0` 报错/`0` 失败，`final_step_91.png` 确认从下颌、脖颈到斜方肌与裸肩连成一条平滑连续的暖棕细边，毛边与锯齿彻底消除。

### 颈根交界内侧双层分叉描边消除
- **根因**：400% 颈根放大图显示 `neck_base.png` 下半段（`ny = 823..858`）的描边叠印在 3D 斜方肌皮肤内部，形成左右两条刺入皮肤内的分叉棕线。
- **修复**：
  - `contracts/build_cel_wardrobe_sheets.py`：在 `smooth_neck_trapezius_c1_curve()` 将 2D 描边严格限制在交界点上方，并在 `ny = 806..823` 平滑淡回纯肤色（`stroke_w -> 0`），彻底杜绝在 3D 皮肤内部叠出内侧描边。
  - `web/shaders.js`：将 `inCutX` 轮廓抑制进一步收窄至 `0.28..0.39 * headCutXHalf` 内侧隐藏切口，使 2D 颈边与 3D 斜方肌外缘端对端单线无缝接力。
- **验证**：`Tests/test_neck_sway_rig_backend.py`、`Tests/test_neck_sway_rig_frontend.py`、`Tests/test_hybrid_2d_head.py`、`Tests/test_hybrid_2d_head_web.py` **23/23 通过**（`2.625s`）；`http://127.0.0.1:18090/` 露肩硬刷新 `0` 报错/`0` 失败，`final_step_99.png` 400% 颈根特写确认皮肤内侧双层分叉线彻底消失、左右颈肩呈单一顺滑外轮廓。

### 颈根交界终极平滑精修（400% 特写无缝接力）
- **精修细节**：
  - `contracts/build_cel_wardrobe_sheets.py`：在 `smooth_neck_trapezius_c1_curve()` 将 C¹ 凹弧下颈端宽对齐至 `w1 = 1.595 * w0`（与 3D 斜方肌 1:1 贴合），采用 smoothstep 柔滑外边界，并将 2D 颈边描边提前于 `ny = 795..817` 柔和淡回纯肤色（`neutral_rgb_mae = 0.0385`）。
  - `web/shaders.js`：提高裸皮 `subpixelRim` 亚像素抗锯齿权重至 `0.86`，将内侧隐藏切口抑制进一步收紧至 `0.24..0.34 * headCutXHalf`，让 3D 斜方肌细边与 2D 脖颈边在交接像素点完全无缝融合。
- **验证**：4 套前后端单测 **23/23 通过**（`2.613s`）；`http://127.0.0.1:18090/` 露肩硬刷新 `0` 报错/`0` 失败，400% 颈根放大特写 `neck_body_join_4x_ultra.png` 确认 2D 脖颈与 3D 躯干交界处已完全看不出拼接痕迹。

### 颈肩交界丝滑弧线追加精修
- **变更**：在 `contracts/build_cel_wardrobe_sheets.py` 将 C¹ 凹弧起始点微提至 `ny0 = 768`、端宽 `w1 = 1.615 * w0` 并加宽柔滑外边界至 `2.8px`（`ink_end_y = 812`，`neutral_rgb_mae = 0.0353`）；在 `web/shaders.js` 将 3D 裸皮 `subpixelRim` 亚像素抗锯齿比重提至 `0.94` 并收紧内侧切口抑制至 `0.20..0.30 * headCutXHalf`。
- **验证**：4 套前后端单测 **23/23 通过**（`2.871s`）；`http://127.0.0.1:18090/` 露肩硬刷新 `0` 报错/`0` 失败，`final_step_111.png` 400% 特写确认双侧颈肩弧线圆润连贯、零拐点零锯齿。

### 吸气上浮切口彻底消除（锁骨内收裙摆 + #FDE8D7 1:1 肤色匹配）
- **根因**：此前 `neck_base.png` 底部裁切过浅，16 帧吸气上浮时外缘欠重叠 `-2.5..-3.6px`，导致上浮帧露出切缝。
- **修复**：在 `contracts/build_cel_wardrobe_sheets.py` 的 `smooth_neck_trapezius_c1_curve()` 中，将锁骨裙摆实色覆盖延展至 `ny = 856`、羽化至 `ny = 889`，并在 `ny > 846` 严格向 3D 胸口内部平滑 U 型内收（避免上浮帧外扩突出），同时统一采用 `spec["skin_base_rgb"]`（`#FDE8D7`）与 3D 胸口 1:1 匹配零色差（全 16 帧中心重叠 `+8.4..+9.6px`、外缘重叠 `+2.5..+3.9px`，`neutral_rgb_mae = 0.0379`）。
- **验证**：4 套前后端单测 **23/23 通过**（`2.730s`）；`http://127.0.0.1:18090/` 切换「独立内衣」并定格在最高吸气上浮帧（`第 7/16 帧`）+ 抬头视线实机验证 `0` 报错/`0` 失败，`final_step_136.png` 与 400% 放大图 `neck_peak_inhale_4x_final.png` 确认全周期零切口、零外凸、零色差横带。

### 颈肩交界微小「尖角」根治（清除旧 9px 上移偏移 + 颈根双端焊死 + 全帧零角对齐）
- **根因**：`web/head2d.js` 中 `normalizeHeadAnchors2D` 原残余 `headCutY = rawCutY - headScale * 0.025`，将 3D 截断线上移了 `9.2px`（在 Frame 6 切在较窄的 `339.0px` 位置），同时 `neck_base` 整张随 `neck_y` 上下移动 `8px`，导致 3D 粗颈圆柱上沿或 `neck_base` 转折端在吸气/呼气极端帧各自露出一对小尖角。
- **修复**：
  - `web/head2d.js`：移除 `- headScale * 0.025` 旧偏移，多帧循环稳态锁定 `headCutY = Math.min(rawCutY, meanRawCutY - 0.002)`，并向 `sway.neck_base` 传递 `rootDeltaY = (meanNeckY - neckY) / headScale`（`u_parallaxParams.w`）。
  - `web/shaders.js` + `web/player.js`：在 `neckRigMode == 1.0` 中让 `neck_base` 上端（`cervicalW=1`）紧贴动态下颌零漏缝，而下端斜方肌底座（`cervicalW=0`）通过 `(1.0 - cervicalW) * u_parallaxParams.w` 纵向焊死于静止 3D 肩膀高度，并对齐切线曲率（`drop = 0.044`）。
  - `contracts/build_cel_wardrobe_sheets.py`：在 `smooth_neck_trapezius_c1_curve()` 对齐 `ny1 = 842`、`w1 = 1.500 * w0`（`~125px`）、`slope1 = 0.78`，在 `ny1` 下方延续 10px 切线后再平滑内收至 `864..889` 锁骨羽化裙摆，全帧重叠 `+13.2..+15.9px`（外缘 `+9.1..+11.9px`），`neutral_rgb_mae = 0.0373`。
- **验证**：4 套前后端单测 **23/23 通过**（`2.668s`）；`http://127.0.0.1:18090/` 露肩硬刷新验证最低下沉帧（`第 14/16 帧`）与最高上浮帧（`第 7/16 帧` + 抬头）均 `0` 报错/`0` 失败，`final_step_146.png` 及 400% 颈部特写 `neck_f7_hornless_upper_4x.png` 确认两侧颈肩呈单调顺滑连续凹弧、小尖角与切口彻底消失。
