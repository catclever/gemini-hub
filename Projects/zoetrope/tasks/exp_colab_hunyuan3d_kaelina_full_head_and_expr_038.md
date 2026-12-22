---
id: exp_colab_hunyuan3d_kaelina_full_head_and_expr_038
title: Colab Hunyuan3D-2mv 公主卡琳娜完整 3D 精模头（含高马尾）与 3D 动态表情系统
status: completed
priority: high
tags:
- experimental
- colab
- hunyuan3d
- kaelina
- dynamic-expressions
session: conversation://bdc605a8-1861-4479-8ab0-eb70c58186f6
---

# Colab Hunyuan3D-2mv 公主卡琳娜完整 3D 精模头（含高马尾）与 3D 动态表情系统

## 任务目标与背景
复用已验收的小安 #036 管线（严格对齐三视图 -> kaelina Colab T4 Hunyuan3D-2mv 完整 3D 头模含发 -> Blender 360° 水平射线 C1 细颈放样 + KDTree 52 骨骼权重直传 + 2048x1024 双区动态表情 UV 贴图），为公主卡琳娜（kaelina_curvy）制作完整 3D 精模头与 3D 脸部动态表情系统并完成全角度与全表情浏览器实测验收。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Colab 生成 + Blender 嫁接 + 单元测试 + 实机浏览器核验）
- **Colab `Hunyuan3D-2mv`（`kaelina` T4 账号独享，已停机核验）**：
  - 消耗 `0.47 CU`（账户余额 `854.29 CU`，`Usage rate: 0.00/hr`，`Active assignments: 0`）。
  - 产出 `kaelina_fullhead_textured.glb`（`32,811 V / 50,000 F / 2048×2048`），完整雕塑烟灰薰衣草高马尾、层次刘海与精致人耳。
- **Blender 无缝嫁接（`garments/graft_hunyuan_head_3d.py --preset kaelina_curvy --hair-mode 3d_full`）**：
  - 导出 `assets/live_parts/kaelina_curvy/anime_head_3d.glb`（`V=25703, F=35999, face_polys=3322, scale=0.1474, eyes=(0.255,0.745,y=0.327), mouth_y=0.722, ao_mean=0.962`）。
  - 已配置 `kaelina_curvy` 专属参数：`body_head_cut_y=1.493`、`body_neck_slim=0.38`、`includes_ears=false`、`skin_base_rgb=[252,233,220]`；并完成高马尾内侧暗绿阴影调色统一（烟灰薰衣草）及上眼睑 UV 边界上移至刘海下方（`cz <= 0.045`），`anime_head_face_base.png` 静态眼/眉/唇擦除干净无残留。
- **单元测试**：
  - 执行 `.venv/bin/python -m unittest Tests.test_anime_head_3d Tests.test_anime_head_3d_web_033 Tests.test_live_zoetrope_032 Tests.test_turntable_and_multi_action_web -v` → **`Ran 32 tests in 1.833s — OK`**。
- **浏览器实机核验（`http://127.0.0.1:18090/?mode=live&character=kaelina&camera=bust_closeup&headMode=3d_anime`）**：
  - 控制台错误 `0`，应用资源失败请求 `0`（`anime_head_3d.glb` / `anime_head_sheet.png` / `anime_head_face_base.png` / `anime_head_surf.png` / `anime_head_3d_ao.png` 全 `200 OK`）。
  - **6 视角核验通过**：`正面 0°`、`3/4 45°`、`侧面 90°`、`微俯拍 (+28°)`、`仰拍 (Yaw 18° · Pitch -28°)`（无裂口、无 1px 锁墨线、无色差、纤细颈部过渡自然）、`背面 180°`（高马尾与后颈衔接干净，无旧 3D 头发重影）。
  - **动作锁定与 5 种动态表情核验通过**：`走路` / `挥手` 头颈 100% 锁定；`平静 / 微笑 / 惊讶 / 微醺害羞 / 冷冽女王` + `眨眼一次` 全套紫水晶眼眸手绘表情自然锐利；切回 `小安 Xiaoan` 零回归。

### 2. 交付产物与预览入口
- 修改/生成核心文件：`garments/graft_hunyuan_head_3d.py`、`web/live_gbuffer.js`、`web/player.js`、`assets/live_parts/kaelina_curvy/{anime_head_3d.glb,anime_head_sheet.png,anime_head_face_base.png,anime_head_surf.png,ao/anime_head_3d_ao.png}`、`assets/live_parts/live_parts_index.json`。
- 直达预览链接：`http://127.0.0.1:18090/?mode=live&character=kaelina&camera=bust_closeup&headMode=3d_anime`（本地 `server.py` 已在 `127.0.0.1:18090` 运行）。

### 3. 鼻唇立体感与唇形精修（复核更新）
- **3D 鼻梁/唇部法线与 AO 恢复**（`garments/graft_hunyuan_head_3d.py`）：
  - 将 `eye_feature_mask` 严格收束至眼眶与眉弓区域（不再将整张脸压成平面法线），面部皮肤改用 `skin_blend=0.84` 平滑蛋壳法线；鼻梁/鼻尖/鼻底以平滑余弦窗口保留 `64%–78%` 真实 Hunyuan3D 雕塑法线与 `≥0.84` 雕塑 AO，唇部保留 `48%` 真实唇形法线。
  - 在 `anime_head_face_base.png` 上将鼻底偏冷紫暗斑替换为清透暖桃色手绘鼻影与鼻梁柔光；并将 `mouth_center` 精准对齐至 3D 唇缝（`v_tl ≈ 0.734`，`mouth_width = 0.212`）。
- **头部赛璐璐明暗对比度修复**（`web/shaders.js`）：保持 `headFacePure` 对深色瞳孔/睫毛防泛红保护，同时恢复 `celSkinShadow` 暖桃色赛璐璐暗部与较低平光底噪（`0.14`），让鼻底、唇下与侧颊呈现自然 2.5D 立体层次。
- **重绘清透手绘唇形**（`assets/expressions/kaelina/mouth_neutral.png`、`mouth_regal.png`）：以预乘 Alpha 无黑边工艺重绘 256×128 细幼微扬唇线与透亮玫瑰唇彩，替换原粗糙裁切贴图。
- **回归验证**：32/32 单元测试通过（`1.879s`）；浏览器 1.33× 强刷复核 `正面 0°`、`3/4 45°`、`侧面 90°` 与 `平静 / 冷冽女王 / 微笑` 均自然立体，`0` 报错。

### 4. 3D 鼻梁高挺塑形 + 鹅蛋下颌线柔化 + 2.5D 面部明暗层次升级
- **3D 网格定向微雕**（`garments/graft_hunyuan_head_3d.py`）：
  - **高挺直鼻**：抬升眉间至中段偏凹鼻梁（`+5.2 mm`）并微挺鼻尖（`+2.4 mm`）+ 轻收鼻翼两侧（`-1.2 mm`），四视角素模（`0° / 30° / 45° / 90°`）实测呈现笔直清秀的高挺鼻梁。
  - **柔化下颌线**：适度上提并微圆偏长偏尖的下巴尖（`+4.6 mm` 抬升、`+2.2 mm` 下巴两侧圆润过渡），同时平缓耳下到下巴的陡峭斜度（后下颌 `-3.8 mm` 放缓、微收 `-3.0 mm`），并补充 `+3.0 mm` 苹果肌 3D 弧度，改为端庄柔和的鹅蛋脸轮廓。
  - 同步扩大鼻部真实法线权重窗口（`0.74–0.85`）与唇部真实法线权重（`0.52`），避免法线压平雕塑起伏。
- **2.5D 头部立体明暗阶梯**（`web/shaders.js`）：
  - 解决原 `celSkinStep = smoothstep(0.36, 0.44, ...)` 在正面主光下整张脸 `nDotL > 0.55` 恒为 `1.0` 纯白无层次的问题；为 `headFacePure` 新增 `headMidStep`（`0.56..0.78` 清透暖桃中间调）与 `headDeepStep`（`0.45..0.56` 鼻底/唇下/侧颌赛璐璐暗部），兼顾瞳孔/高光面清透不发灰与立体感。
- **回归验证**：32/32 单元测试通过（`1.846s`）；浏览器强刷 `1.33× / 1.78×` 实机核验 `正面 0°`、`3/4 45°`、`侧面 90°`、`仰拍 (-40°)` 及 `小安 Xiaoan` 均 `0` 报错且立体自然。

### 5. v4 冷艳小 V 下颌线与高挺直鼻精雕（复核更新）
- **回调下颌线避免圆脸**（`garments/graft_hunyuan_head_3d.py`）：
  - 恢复利落尖俏下巴尖（仅微抬 `+1.4 mm` 并前挺 `+0.8 mm`，取消下巴两侧外扩改为轻收 `-1.2 mm`，中后下颌仅轻收 `-2.2 mm` / `-1.2 mm` 平滑转折），彻底消除 v3 的圆钝感，呈现精致锐利的冷艳小 V 轮廓。
- **进一步拔高拉直鼻梁**（`garments/graft_hunyuan_head_3d.py`）：
  - 将窄鼻梁中上段前挺提升至 `+7.8 mm`、鼻尖再挺 `+5.6 mm`（配合 `+1.4 mm` 轻提防垂与 `-2.0 mm` 窄鼻侧立面），并在 `anime_head_face_base.png` 同步补齐细长鼻梁高光与微弱鼻侧明暗转折。
- **回归验证**：四视角素模（`0°/30°/45°/90°`）与 `32/32` 单元测试全通过（`2.611s`）；浏览器 `1.33×` 强刷实机核验 `正面 0°`、`3/4 45°`、`侧面 90°` 均高挺锐利、零报错。

### 6. v5 高山根高鼻梁 + 精致短俏鼻尖精修（复核更新）
- **区分“高鼻子”与“长鼻子”**（`garments/graft_hunyuan_head_3d.py`）：
  - 彻底收回 v4 鼻尖前戳过长问题（鼻尖微收 `-1.2 mm` 并轻提 `+2.2 mm` 保持精致短翘），将雕塑峰区精准上移至**眉间山根与上段鼻梁**（`zh = -0.06` 前挺 `+7.6 mm`、`sigma_x = 0.056` 细窄直脊 + 鼻侧 `-2.0 mm` 收窄立面），并同步将 `anime_head_face_base.png` 鼻梁高光与鼻侧明暗上移至 `v_tl = 0.36..0.52`、微抬鼻底小阴影至 `0.552`。
  - 保留 v4 利落锐利的小 V 下颌线不变。
- **回归验证**：`32/32` 单元测试通过（`2.373s`）；浏览器 `1.33×` 强刷复核 `正面 0°`、`3/4 45°`、`侧面 90°` 均呈高山根高直鼻 + 精致短俏鼻尖 + 利落小 V 轮廓，`0` 报错。

### 7. v6 鼻梁再拔高 + 鼻翼收窄与小巧鼻尖精修（复核更新）
- **细窄高鼻梁 + 小巧精致鼻翼/鼻尖**（`garments/graft_hunyuan_head_3d.py`）：
  - 将细窄山根与中上段鼻梁前挺进一步抬升至 `+10.2 mm`（`sigma_x = 0.048` 保持极细直脊），同时横向收窄鼻翼 `-2.8 mm`（兼微收鼻翼厚度 `+1.8 mm`）并缩小鼻尖（横向微收 `-1.6 mm`、后收 `+2.2 mm`、轻提 `+2.6 mm`）；同步将 `anime_head_face_base.png` 的鼻底小阴影收小为更精巧的 `0.014 × 0.010` 并强化细窄鼻梁柔光。
- **回归验证**：四视角素模（`0°/30°/45°/90°`）与 `32/32` 单元测试全通过（`2.386s`）；浏览器 `1.33×` 强刷核验 `正面 0°`、`3/4 45°`、`侧面 90°` 均无挤压瑕疵、`0` 报错。

### 8. v7 鼻翼比例自然回调（复核更新）
- **放宽鼻翼内收避免过紧**（`garments/graft_hunyuan_head_3d.py`）：
  - 将鼻翼横向收窄从 `-2.8 mm` 回调至自然柔和的 `-1.0 mm`、鼻翼翼缘后收从 `+1.8 mm` 回调至 `+0.5 mm`，鼻尖横向微收回调至 `-1.0 mm`；同步将 `anime_head_face_base.png` 鼻底阴影宽度放宽至 `0.017`。保留细窄高挺的山根鼻梁（`+10.2 mm`）、精致小鼻尖与利落小 V 下颌线不变。
- **回归验证**：四视角素模（`0°/30°/45°/90°`）与 `32/32` 单元测试全通过（`2.699s`）；浏览器 `1.30×` 强刷复核 `正面 0°`、`3/4 45°`、`侧面 90°` 鼻翼自然协调、`0` 报错。
