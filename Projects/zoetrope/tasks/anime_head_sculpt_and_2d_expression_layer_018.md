---
id: anime_head_sculpt_and_2d_expression_layer_018
title: 头模动漫化微雕与独立 2D 动态五官表情层
status: completed
priority: high
tags:
- art-pipeline
- face-sculpt
- 2d-expression
- high-priority
session: conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30
---

# 头模动漫化微雕与独立 2D 动态五官表情层

## 任务目标与背景
1. **同拓扑动漫头模微雕（Anime Head Shape Key）**：在严格保持 `hm08` 13,380 顶点拓扑与 `uv_sha256` 100% 不变的前提下，叠加轻度动漫化 Shape Key（柔和眼窝、淡化鼻翼与写实唇沟、略收下颌线），确保零破坏动作、挂点与伤痕坐标。\n2. **独立 2D 高清五官与动态表情层**：将眼睛（含眨眼 3 帧 + 瞳孔追随鼠标）、眉毛、嘴巴（微笑/惊讶/委屈/抿嘴）、腮红拆分为独立透明 2D UV 叠层，告别正交投影模糊并赋予角色动态表情。\n3. **协同服装细节**：与 `#017`（精绘 2D 服装画纸 + 8 材质 `Surface Map` 差异 + 彩色锁墨线/发丝高光）联动，优先提升面部与服饰的清透赛璐璐精致度。\n\n起源对话：`conversation://98eb6dab-9429-4bf9-8b77-070f0ae860cf`。参考：`kb/zoetrope_stage4_actions_watercolor_and_three_layer_spec.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（#018 同拓扑动漫头模微雕与独立 2D 动态五官表情层 · 验收收口）
- **质量与功能验证**：
  1. **Step 1 头模微雕 & 拓扑/UV 不变量**：`.venv/bin/python mannequins/build_mannequins.py --preset all --render-review` 重导出正式 `assets/mannequins/{xiaoan_full,kaelina_curvy}`；`.venv/bin/python -m unittest Tests.test_mannequins -v` -> **5/5 passed (0.007s)**。实测 `13,380` 顶点、`13,378` 面、`face_topology_sha256`、`uv_sha256`、`hair_slot`/`headwear_slot` 及身高体围均与微雕前 `0.0000 mm` 一致。
  2. **Step 2 `body_base` 增量重烘**：`.venv/bin/python garments/bake_layered_reels.py --only-layers body_base` 耗时 `28.33s` 完成增量烘焙，锁死 `z=[3.6717, 4.5229]`，`uv_ok=True`、`zero_clip=True`。
  3. **Step 3 独立 2D 动态五官层 & 浏览器真机验证**：`node --check web/layered_player.js` 及 `.venv/bin/python -m unittest Tests/test_wardrobe_layers.py Tests/test_hd_multistage.py Tests/test_anime_expressions.py -v` -> **17/17 passed (0.658s)**（含 Node ESM 实测）；实机浏览 `http://127.0.0.1:18090/layered.html` 验证「平静/微笑/惊讶/委屈微醺」4 档表情、3 帧自动眨眼、鼠标瞳孔追随及「面部特写」，`0` console errors / `0` page errors（截图 `final_step_27.png`）。
- **机制验证定位与已知局限（转入下一代整合升级任务）**：
  - 当前已在 `web/layered.html` / `web/layered_player.js` 跑通机制闭环；但受限于 `xiaoan_wardrobe_16` 当前单格 `288×288` 分辨率及 JS Canvas2D 简笔矢量五官，放大特写清晰度尚未达到美术立绘级，且未整合到 `#020` 新统一的主工作台 `/`（`web/index.html` + `web/player.js`），后续由新建的高清整合升级任务统筹收口。
- **交付产物**：`mannequins/{body_presets.json,build_mannequins.py}`、`assets/mannequins/`、`assets/layered_reels/xiaoan_wardrobe_16/body_base_worn_{uv,aux,depth}.webp`、`web/{layered.html,layered_player.js}`、`Tests/{test_mannequins.py,test_anime_expressions.py}`。
