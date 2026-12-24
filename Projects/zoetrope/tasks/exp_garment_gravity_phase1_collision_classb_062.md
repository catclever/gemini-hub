---
id: exp_garment_gravity_phase1_collision_classb_062
title: 实验 Phase 1：统一碰撞分层、Class B 铅垂重力、撩起扇区解冻与开衫 XPBD
status: completed
priority: high
tags:
- experiment
- garment-gravity
- xpbd
- collision
- live-2.0
session: conversation://2124a5fe-07b6-4aba-8f93-8e28dd71771a
---

# 实验 Phase 1：统一碰撞分层、Class B 铅垂重力、撩起扇区解冻与开衫 XPBD

## 任务目标与背景
独立实验 Phase 1（默认关闭开关，零侵入 #053–#058 生产链路）：
1. C0/C1 碰撞分层底座：修复 web/live_gbuffer.js _buildBodySurfaceProxyCache() 仅读 slot 0 导致未排序手指顶点漏入 coreFlags=1 的根因，改为 4 槽权重求和门控（核心躯干/骨盆/腿部 >= 0.65 且上肢肩臂手/指 <= 0.10）并在 web/live_cloth_xpbd.js 加入垂手窄缝防夹死柔顺限深，根除 colab_kaelina_standing 左裙摆 7–9 mm 微抖。
2. 独立纯 ES 实验核心 web/live_cloth_gravity_exp.js + 双轨实验开关（默认 false，暴露 window.ZoetropeStage.setGarmentGravityExpEnabled / getGarmentGravityExpEnabled 及舞台轻量切换，严守 math3d -> live_cloth_gravity_exp -> live_cloth_xpbd -> live_gbuffer DAG）。
3. Class B 重力铅垂引导目标（按材质档位 stiff_tailored/crisp_pleated/knit_drape/soft_flowy 绕腰头/领口枢轴向世界 -Y 球面插值旋转 targetPos）+ 撩起逐粒子扇区解冻（前撩时后摆与两侧继续实时 XPBD/LRA/#057 肢体顶起）。
4. outerwear_cardigan 在实验开启时晋升 Class B 实网格 XPBD（肩背与袖筒高锚定、左右前襟与下摆高自由度铅垂 XPBD + 静止 1.5s 休眠）。
5. 完整单测 + Chrome 视觉矩阵（Sheets A/B/C/D 零退化 + 新增 Sheet E 重力/微抖 A/B 对比矩阵目视验收）。设计蓝图：~/.gemini/Projects/zoetrope/design/tentative/2026-12-24_exp_garment_gravity_drape_plan.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（Exp Phase 1 · 实测双轨证据）
### 1. 质量与功能验证
- **全量自动化单测（零修改既有断言）**：
  - 规范路径联合回归 + 独立 P2 性能门禁：`Tests/test_exp_garment_gravity_phase1_062.py` (**5/5**)、`Tests/test_garment_overhaul_p2_055.py` (**7/7, 40/40 指标, 13.964s**)、`Tests/test_pose_agnostic_limb_lifting_057.py` (**4/4**)、`Tests/test_interactive_pose_engine_058.py` (**11/11**)、`Tests/test_stage_consolidation.py` (**7/7**, 46 exports / 34 frozen API)、`Tests/test_stage_ui_slim_060.py` (**5/5**) —— **39/39 全部通过**。
  - `bodySurfaceProxy` 4 槽权重门控确认 `xiaoan_full` / `kaelina_curvy` 上肢与手指漏入数为 **0**，`colab_kaelina_standing` 左裙摆呼吸微抖均值压降至 **`0.122 mm`（峰值 `0.348 mm`）**、静止姿态 **`0.0000 mm`** 休眠；`outerwear_cardigan` 锁袖率 `100%`（`0/5098` & `0/5124` 解锁），粒子数 `893 / 941 <= 1,800`。
- **无头 Chrome WebGL2 视觉回归（主代理逐张目视审查）**：
  - 命令：`.venv/bin/python Tests/visual_regression_harness.py --out-dir .../p62_visual_qa --sheets A,B,C,D,E --static-pose-rms`（及 Sheet E 补拍）
  - 实测指标：`console_errors = 0`, `failed_requests = 0`；默认关闭态 Sheets A/B/C/D 零穿模零退化，静态坐姿 4/4 `totalStepMs = 0.0` 休眠；Sheet E 开衫 `OFF -> ON` 实例计数精确 `1 -> 2`（小安 `1,593` 粒子 `maxPen = 0.00 mm`，公主 `1,649` 粒子 `maxPen = 0.26 mm`），俯身 `60°` 长裙/披风/开衫、侧倾 `45°` 长裙、仰卧 `75°` 连衣裙及前撩+抬腿均呈现清晰的材质分档世界 `-Y` 重力垂坠。

### 2. 交付与产物路径
- 新增独立纯 ES 实验模块：`web/live_cloth_gravity_exp.js`、专项单测：`Tests/test_exp_garment_gravity_phase1_062.py`
- 合并改动文件：`web/live_cloth_xpbd.js`, `web/live_gbuffer.js`, `web/live_stage_controller.js`, `web/player.js`, `web/ui_bindings.js`, `web/index.html`, `Tests/visual_regression_harness.py`（默认关闭 `drapeExpEnabled = false`，保留 7 份 `.bak.*` 原件备份待验收后清理）
- Chrome 视觉审图输出：`/Users/kael/.gemini/antigravity/brain/2124a5fe-07b6-4aba-8f93-8e28dd71771a/scratch/p62_visual_qa/` 与 `p62_visual_qa_e/sheet_gravity_exp_ab.jpg`
