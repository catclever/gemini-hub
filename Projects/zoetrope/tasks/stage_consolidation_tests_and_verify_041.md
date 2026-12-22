---
id: stage_consolidation_tests_and_verify_041
title: 舞台整合 Phase 4：全量单测适配、整合专项回归与浏览器实测验收
status: completed
priority: high
tags:
- stage-consolidation
- testing
- verification
session: conversation://38cb688f-3a20-4694-90f0-fc79d0dd7280
---

# 舞台整合 Phase 4：全量单测适配、整合专项回归与浏览器实测验收

## 任务目标与背景
阶段 4 回归测试适配、新增整合专项测试与浏览器实测验收（依赖 Phase 2+3 合并后启动）：
1. 同步更新受默认值（live + 3d_anime）、双选头部模式、UI 去重与 player.js 模块拆分影响的 Tests/ 断言。
2. 新增舞台整合专项回归测试（验证 Live 首屏 0 张 2D .webp 预加载、0 次 anime_hair_3d.glb 请求、XPBD 开关、次级离线灯筒/2D 头懒加载、ZoetropeStage 34 API 完整可用）。
3. 跑通全量 .venv/bin/python -m unittest discover -s Tests，并在本地 127.0.0.1:18090 实测双角色 3D 精模头动态表情、XPBD 布料、连续滑块与次级切换，完成后更新 KB 架构文档。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - 适配并合并 21 个既有 Web 测试文件 + 新增专项 `Tests/test_stage_consolidation.py`（5 项核心不变量）；
   - 沙盒全量非 HTTP 适配测试 `163/163 passed`（16.889s）+ 未受影响后端/数学套件 `135/135 passed`（16.096s）；修复 3 处拆包导入后重跑核心回归（`test_stage_consolidation.py` + `test_turntable_and_multi_action_web.py` + `test_unified_stage_and_stamps.py` + `test_live_zoetrope_032.py`）`31/31 passed`，HTTP 路由套件 `Tests/test_web_player.py` `5/5 passed`；
   - 真实浏览器访问 `http://127.0.0.1:18090/` 验收通过：0 JS 报错、0 非 200 请求、Live 首屏 0 张 2D `.webp`/0 次 `anime_hair_3d.glb` 预加载、XPBD 开关/连续撩起滑块/小安与卡琳娜 3D 精模头动态表情/2D 精绘头与离线灯筒切换全部正常（120 FPS）。
2. **交付与环境流向**：`/Users/kael/Projects/zoetrope/Tests/` 已合并 21 个更新测试并新增 `Tests/test_stage_consolidation.py`（原文件备份于 `/tmp/zoetrope_bak_041/`）；架构文档已沉淀至 KB `zoetrope_stage_consolidation_and_modular_architecture.md`。
