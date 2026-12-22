---
id: exp_anime_3d_head_graft_and_cel_eyes_033
title: 实验（路线 B）：嫁接纯正日系二次元 3D 精模头与实时表情/瞳孔 Morph 体系
status: completed
priority: medium
tags:
- experimental
- anime-3d-head
- live-zoetrope
- route-b
session: conversation://bdc605a8-1861-4479-8ab0-eb70c58186f6
---

# 实验（路线 B）：嫁接纯正日系二次元 3D 精模头与实时表情/瞳孔 Morph 体系

## 任务目标与背景
实验任务（路线 B）：保留现有 hm08 身材、18 层衣橱与 52 骨动作不变，为小安与公主嫁接纯正日系二次元 3D 精模头（VRoid/原神级平滑 V 脸拓扑 + 0.94 球面无脏影动漫法线 + 3D 分层眼睑/睫毛/256px精绘虹膜/眉口 + 眨眼/注视/5表情实时 Morph Targets + 适配现有 3D 发型与狐耳），并在 Live 控制栏提供「2D 精绘头」vs「✨ 3D 精模头 (实验)」一键同台对比。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Dual-Track Quality Evidence）
- **Blender 3D 资产构建与导出（真实外网/Blender 环境实测）**：
  - `.venv/bin/python garments/build_anime_head_3d.py --preset xiaoan_full`：退出码 `0`
    - `xiaoan_full`: `anime_head_3d.glb` (`V=4956 F=4624 quads=4624 morphs=9 joints=52 ao_mean=0.985`)、`anime_hair_3d.glb` (`V=17611 F=17496 quads=17496 joints=52 ao_mean=0.920`)
  - 此前同版脚本构建 `kaelina_curvy`：退出码 `0`
    - `kaelina_curvy`: `anime_head_3d.glb` (`V=4956 F=4624 quads=4624 morphs=9 joints=52 ao_mean=0.987`)、`anime_hair_3d.glb` (`V=21443 F=21244 quads=21244 joints=52 ao_mean=0.926`)
- **全套自动化单测（最终代码修改与重建后实跑）**：
  - 命令：`.venv/bin/python -m unittest Tests.test_anime_head_3d Tests.test_anime_head_3d_web_033 Tests.test_live_zoetrope_032 Tests.test_turntable_and_multi_action_web -v`
  - 结果：**Ran 32 tests in 1.917s — OK**（`0` 失败、`0` 跳过）
- **真实浏览器 Live 舞台实测（`http://127.0.0.1:18090/`）**：
  - 控制台错误：**0**；应用资源请求失败：**0**
  - 验证 `⚡ 实时骨骼 Live` -> `半身特写 640p` 下 `xiaoan` 与 `kaelina` 的 `✨ 3D 精模头 (实验)` 与 `2D 精绘头` 实时切换、`微笑 / 惊讶 / 眨眼` 表情驱动、360° 偏航与 `微俯拍 (Yaw 25° · Pitch +28°)`；确认 V 字下巴/喉颈衔接无断层台阶、顶部发冠呈平滑球顶弧面、无发片方角凸起。

### 2. 交付追踪（Delivery Trace）
- 核心改动文件：`garments/build_anime_head_3d.py`、`web/shaders.js`、`web/live_gbuffer.js`、`web/player.js`、`web/index.html`、`web/styles.css`、`Tests/test_anime_head_3d.py`、`Tests/test_anime_head_3d_web_033.py`
- 已同步注册 `assets/live_parts/live_parts_index.json`，本地预览服务 `http://127.0.0.1:18090/` 已就绪待验收（`in_review`）。

## 结项备注
- **已由 `#036`（小安完整 3D 精模头）与 `#038`（凯琳娜完整 3D 精模头）替代并闭环**：本任务完成的前端 `3d_anime` 渲染链路与切换入口已被完整沿用并升级为 Hunyuan3D-2mv 精模头 + 实时动态表情方案。
