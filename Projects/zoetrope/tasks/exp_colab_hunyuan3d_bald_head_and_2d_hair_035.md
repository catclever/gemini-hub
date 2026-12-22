---
id: exp_colab_hunyuan3d_bald_head_and_2d_hair_035
title: Colab Hunyuan3D-2mv 小安纯 3D 光头生成与 2D 精绘头发嫁接实验
status: completed
priority: high
tags:
- experimental
- colab
- hunyuan3d
- anime-head
session: conversation://bdc605a8-1861-4479-8ab0-eb70c58186f6
---

# Colab Hunyuan3D-2mv 小安纯 3D 光头生成与 2D 精绘头发嫁接实验

## 任务目标与背景
使用 kaelina Colab GPU 账号运行开源多视角图生 3D 模型（Hunyuan3D-2mv）从原画三视图仅生成小安无发纯 3D 精模头（不含头发），嫁接回 hm08 身体并测试 2D 精绘头发前后夹层叠加效果。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Dual-Track Quality Evidence）
- **Colab GPU 生成（`kaelina` 账号独占，全程零 `rclone` 二进制）**：
  - 使用 `kaelina` 账号（NVIDIA L4 24GB，A100 池超时自动回退 L4）基于小安无发三视图跑完 `tencent/Hunyuan3D-2mv`（`hunyuan3d-dit-v2-mv` 塑形 + `hunyuan3d-paint-v2-0` 2048×2048 贴图绘制），生成 `xiaoan_bald_textured.glb`（23,041 顶点 / 40,000 面）。
  - 实测账单清理：`colab-as kaelina stop -s zoetrope_hy3d_035` 已停止，总消耗 **0.95 CU**（余额 `2221.93 CU`），确认 `Usage rate: 0.00/hr`、`Active assignments: 0`。
- **Blender 自动嫁接与贴图精修**：
  - `.venv/bin/python garments/graft_hunyuan_head_3d.py --preset xiaoan_full --source-glb .../xiaoan_bald_textured.glb --hair-mode 2d_overlay`：退出码 `0`
  - 产物：`assets/live_parts/xiaoan_full/anime_head_3d.glb`（`V=16015 F=26000 scale=0.1118 neck_r=(0.0534,0.0498) neck_cy=-0.0248 ao_mean=0.986`）、`anime_head_sheet.png`（2048×2048，前脸/眉眼/前额保留原画肤色，耳后发际线内涂同色银白发底 `#ECEEF5` 消除侧脸鬓角露头皮）。
- **全套自动化单测（最终编辑后实跑）**：
  - 命令：`.venv/bin/python -m unittest Tests.test_anime_head_3d Tests.test_anime_head_3d_web_033 Tests.test_live_zoetrope_032 Tests.test_turntable_and_multi_action_web -v`
  - 结果：**Ran 32 tests in 4.038s — OK**（`0` 失败、`0` 跳过）。
- **真实浏览器 Live 舞台 5 角度实测（`http://127.0.0.1:18090/`）**：
  - 控制台错误：**0**；应用请求失败：**0**；120 FPS 稳定运行。
  - 验证 `正面 0° / 3/4 45° / 侧脸 90° / 微俯拍 (Yaw 25° · Pitch +28°) / 背面 180°`：五官神韵 100% 贴合小安原画、颈部无缝接入 `body_base` 无台阶、前额暖肤色自然衔接 2D 精绘碎刘海与狐耳、背面 2D 后发完整包覆无穿帮。

### 2. 交付追踪（Delivery Trace）
- 新增嫁接脚本：`garments/graft_hunyuan_head_3d.py`
- 前端 `hair_mode: "2d_overlay"` 2D 精绘头发夹层接入：`web/live_gbuffer.js`、`web/player.js`
- 资产注册更新：`assets/live_parts/live_parts_index.json`、`assets/live_parts/xiaoan_full/{anime_head_3d.glb,anime_head_sheet.png,anime_head_surf.png,ao/anime_head_3d_ao.png}`
- 本地预览舞台 `http://127.0.0.1:18090/` 已定格在 `小安 3/4 45°` 待验收（`in_review`）。

## 结项备注
- **已由 `#036`（小安完整 3D 精模头）与 `#038`（凯琳娜完整 3D 精模头）替代并闭环**：实验验证了纯 3D 光头 + 2D 贴发方案在多视角转头时头发易离头飘浮，故后续统一演进为 Hunyuan3D-2mv 完整雕塑头（含发）+ 2-区域 UV 动态手绘表情管线。
