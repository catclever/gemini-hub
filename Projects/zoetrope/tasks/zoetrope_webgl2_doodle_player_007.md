---
id: zoetrope_webgl2_doodle_player_007
title: 搭建纯 2D WebGL2 走马灯交互播放器与实时涂鸦画纸预览台
status: completed
completed_at: 2026-12-09T04:40:05.643Z
priority: high
tags:
- mvp
- webgl2
- player
- frontend
session: conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30
---

# 搭建纯 2D WebGL2 走马灯交互播放器与实时涂鸦画纸预览台

## 任务目标与背景
Phase 1 MVP 拆分任务 B（依赖任务 A 产物）：在 `/Users/kael/Projects/zoetrope/web/` 构建纯 2D WebGL2 走马灯交互播放器与本地预览服务（`localhost:18090`），严格遵循 `modern-web-guidance`（`accessibility`、`color`、`css`）与 `kb/zoetrope_uv_reel_architecture_and_mvp.md`：
1. `UNPACK_PREMULTIPLY_ALPHA_WEBGL = false` + `createImageBitmap(..., { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })` 无损加载 `reel_uv.webp`、`reel_aux.webp` 与 `*_surf.webp`。
2. Shader 内执行 `NEAREST` 4-tap Seam-Aware 双线性过滤与手工梯度采样，杜绝 UV 接缝撕裂；结合 `reel_aux`（3D AO + 3D 法线 + 部位 ID）与 `Surface Map` 实现鼠标提灯打光、Oklab 槽位换色、锁墨护线、灵魂微光与纸纹叠加。
3. 右侧提供 0ms 切换双套画纸、可切换裁剪参考线与实时水彩/微光涂鸦画板（笔刷涂鸦即时更新 WebGL 纹理并在左侧摆动人物身上同步飘动），支持一拍二（12 FPS）/ 丝滑（24 FPS）切换与单帧步进。

前置依赖：`baker_stylized_6h_uv_reel` 合并完成。父任务：`zoetrope_mvp_uv_reel_prototype_002`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- 质量与功能验证：`/Users/kael/Projects/zoetrope/.venv/bin/python -m unittest Tests/test_web_player.py -v` 合并后执行通过（`Ran 5 tests in 0.528s — OK`）；启动本地服务 `http://127.0.0.1:18090/` 并通过浏览器实测完成 `13` 项资源请求全部 HTTP `200`、控制台 `0` 报错，验证了 Seam-Aware 4-tap 12-bit UV 解码、右侧棉麻/朱砂双画纸 `0ms` 切换、实时涂鸦同步弯折贴合摆动裙摆、12/24 FPS 节拍切换与鼠标提灯 3D 光照。
- 交付与环境流向：已合并正式代码 `server.py`、`web/{index.html,styles.css,shaders.js,doodle.js,player.js}`、`Tests/test_web_player.py`，服务进程运行于 `http://127.0.0.1:18090/` 待用户亲测验收。
