---
id: unified_workbench_hd_expressions_and_closeup_upgrade_023
title: 主工作台深度整合（合入2D动态表情）与 640p 高清精绘五官/双角色升级
status: in_review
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
