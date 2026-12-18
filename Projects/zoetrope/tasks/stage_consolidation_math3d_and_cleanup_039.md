---
id: stage_consolidation_math3d_and_cleanup_039
title: 舞台整合 Phase 1：公共 3D 数学库去重、下线 /preview3d 与历史残余清理
status: completed
priority: high
tags:
- stage-consolidation
- math3d
- cleanup
session: conversation://38cb688f-3a20-4694-90f0-fc79d0dd7280
---

# 舞台整合 Phase 1：公共 3D 数学库去重、下线 /preview3d 与历史残余清理

## 任务目标与背景
阶段 1 底座去重与下线清理：
1. 抽离共享 3D 数学库 web/math3d.js，统一收口 web/live_gbuffer.js、web/live_cloth_xpbd.js、web/gltf_loader.js、web/head2d.js 中重复的 mat4/quat/vec3/angle 工具函数（各原模块保留兼容 re-export）。
2. 下线 /preview3d：删除 web/preview3d.html、web/preview3d.js、web/preview3d.css、web/shaders3d.js、Tests/test_preview3d.py，移除 server.py 中 /preview3d 路由与 web/index.html 隐藏入口，更新 test_live_zoetrope_032.py & test_unified_workbench_023.py 对 /preview3d 的旧断言。
3. 清理 #033 anime_hair_3d 冗余加载分支（web/live_gbuffer.js）及磁盘孤儿资产（xiaoan_full/kaelina_curvy 的 anime_hair_3d.glb 与 ao/anime_hair_3d_ao.png），并删除零引用备份/残余文件（web/index.bak.html、contracts/build_2d_head_pack.bak.py、assets/heads_2d/xiaoan/head_2d_spec.bak.json、根目录 1.32）。
参考 KB：kb/zoetrope_live_gbuffer_and_per_preset_cloth_morphs_spec.md、kb/zoetrope_live_xpbd_universal_cloth_anticlip_and_zoned_morph_blend_spec.md、kb/zoetrope_hunyuan3d_fullhead_dynamic_expr_036.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - JS/Python 语法与数学等价校验：`node --check` + `py_compile` + `verify_039.mjs` 通过（`{"ok":true,"math3dExports":24}`）；
   - 合并后单测实测（唯一一次运行）：`.venv/bin/python -m unittest Tests/test_live_zoetrope_032.py Tests/test_unified_workbench_023.py Tests/test_anime_head_3d_web_033.py Tests/test_live_dual_lift_ui_034.py Tests/test_live_xpbd_integration_037.py Tests/test_live_xpbd_cloth_037.py Tests/test_live_zoetrope_028.py Tests/test_anime_head_3d.py -v`（66/66 passed）与 `.venv/bin/python -m unittest Tests/test_web_player.py -v`（5/5 passed），合计 **71/71 passed**。
2. **交付与环境流向**：本地主工作区 `/Users/kael/Projects/zoetrope` 已合并 `web/math3d.js`、更新 `live_gbuffer.js`/`live_cloth_xpbd.js`/`gltf_loader.js`/`head2d.js`/`server.py`/`web/index.html` 与 5 个测试文件，并下线删除 `/preview3d` 全套文件、零引用 `.bak` 文件、`1.32` 及两角色孤儿 `anime_hair_3d` 资产（共 13 个文件，原文件备份于 `/tmp/zoetrope_bak_039/`）。
