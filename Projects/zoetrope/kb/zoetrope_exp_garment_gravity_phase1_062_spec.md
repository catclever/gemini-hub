---
title: Zoetrope 独立实验规范：统一碰撞分层、Class B 铅垂重力、撩起扇区解冻与开衫 XPBD (#062)
description: '#062 Exp Phase 1 garment gravity drape spec: 4-slot CoreBodySurfaceProxy
  & pinch-gap compliance (fixing colab_kaelina_standing 7-9mm skirt jitter), default-OFF
  live_cloth_gravity_exp.js with sync DI (no top-level await), ZoetropeGravityExp
  API, Class B material-tiered plumb steering, lift sector unfreezing, outerwear_cardigan
  Class B promotion, and Sheet E visual QA.'
date: '2026-12-24'
---

# Zoetrope 独立实验规范：统一碰撞分层、Class B 铅垂重力、撩起扇区解冻与开衫 XPBD (#062)

- **关联任务**：`exp_garment_gravity_phase1_collision_classb_062`（已验收结项；后续 `#063` Phase 2、`#064` Phase 3 仍为 `backlog`）
- **设计蓝图**：`~/.gemini/Projects/zoetrope/design/tentative/2026-12-24_exp_garment_gravity_drape_plan.md`
- **核心模块**：`web/live_cloth_gravity_exp.js`、`web/live_cloth_xpbd.js`、`web/live_gbuffer.js`、`web/live_stage_controller.js`、`web/player.js`、`web/ui_bindings.js`、`web/index.html`、`Tests/test_exp_garment_gravity_phase1_062.py`、`Tests/visual_regression_harness.py`

## 1. C0/C1 碰撞分层底座（常驻生效，修复 `colab_kaelina_standing` 夹心微抖）
- **四槽核心权重门控 (`web/live_gbuffer.js`)**：`_buildBodySurfaceProxyCache()` 改为遍历全部 4 槽蒙皮权重求和：`coreFlags[i] = 1` 仅当 `wCore(Hips, Spine*, UpLeg, Leg) >= 0.65 && wUpperLimb(Shoulder, Arm, ForeArm, Hand, Fingers*) <= 0.10`（保留 `proxy.count = 4,502` 兼容 `#055` 断言，严格核心顶点 `2,481`，双角色上肢/手指漏入 **0**）；`getBodySurfaceProxy()` 跳过 `coreFlags === 0` 顶点（省约 45% 代理蒙皮与哈希开销）。
- **窄缝防夹死柔顺限深 (`web/live_cloth_xpbd.js`)**：`_computeStandingPinchHandScale` 在站姿手/前臂胶囊与 C0 大腿核心体表 `< 3.5 cm` 窄缝中连续缩放手推入深度（保证不越过 `3.5 mm` 核心壳），对被夹粒子临界阻尼防弹射。实测 `colab_kaelina_standing` 左裙摆呼吸微抖均值 **`0.122 mm`（峰值 `0.348 mm`）**、静止 **`0.0000 mm`** 休眠。

## 2. 默认关闭实验架构与同步 DI 铁律（防 Top-Level `await` 启动竞态）
- **纯 ES 模块 & 零 Top-Level `await`**：`web/live_cloth_gravity_exp.js` 零 DOM/WebGL/window/fetch 依赖，由 `web/player.js` 顶部同步导入并调用 `registerGravityExpModule(_gravityExpMod)` 注入 `web/live_cloth_xpbd.js`；未注册时（如 `#055/#057/#058` 旧 `/tmp` 沙盒）安全回退默认关闭态。严禁在 `web/*.js` 中使用顶层 `await import(...)`（会导致 Chrome 异步求值错过 `DOMContentLoaded` 卡死启动）；`player.js` 启动亦加固了 `document.readyState` 判断。
- **冻结 API 与 UI 入口**：保持 `player.js` **46** exports 与 `window.ZoetropeStage` **34** 冻结方法不变；实验开关挂在独立冻结对象 `window.ZoetropeGravityExp = { setEnabled, isEnabled, getEnabled, getStats }`，并在舞台 `⚙️ 物理与录制` 折叠栏内提供 `#live-gravity-exp-toggle-btn`（`🪶 重力垂坠物理: 关/开`，默认关闭 `false`）。切换开关立即调用 `retainActiveKeys([])` 清理并重建 XPBD 实例，零泄露。

## 3. 实验开启态核心能力（Class B + 撩起 + 开衫）
- **材质分档铅垂引导目标 (`q_plumb`)**：`stiff_tailored`（`bottom_skirt_pencil`: `κ=0.35` / `+0.04m`）< `crisp_pleated`（`bottom_skirt_a_line`: `κ=0.65` / `+0.10m`）< `knit_drape`（`outerwear_cardigan`: `κ=0.78` / `+0.14m`）< `soft_flowy`（`dress_camisole_mini`: `0.86/+0.16m`, `bottom_skirt_pleated_long`: `0.88/+0.18m`, `outerwear_cloak`: `0.92/+0.22m`）。直立倾角 `<= 2°` 严格恒等 `0.000 mm`；坐姿平滑衰减；`maxDist` 仍严格排在外碰撞背挡之前。
- **逐粒子撩起扇区解冻**：废除实验态下全局 `!hasAnyMorphDeform` 锁；前撩捏角区高锚定保持翻掀造型，后摆与两侧保留实时 XPBD、LRA 与 `#057` 肢体顶起。
- **`outerwear_cardigan` 晋升 Class B**：仅在实验开启时进入实网格 XPBD，基于蒙皮权重锁定肩领与双袖（`wArm >= 0.22 -> 0.0`，双角色 `0` 解锁），左右敞开前襟与下摆按 `knit_drape` 自由垂坠（`P = 893 / 941 <= 1,800`）。

## 4. 验收基线
- 规范路径全量单测 **39/39 通过**（`#062` 5/5、`#055` 7/7 40/40 指标 `13.964s`、`#057` 4/4、`#058` 11/11、`#041` 7/7、`#060` 5/5，零修改既有断言）。
- Chrome 视觉矩阵 `Tests/visual_regression_harness.py --sheets A,B,C,D,E --static-pose-rms`：`console_errors = 0`, `failed_requests = 0`；默认态 A–D 零退化，静态坐姿 4/4 `totalStepMs = 0.0` 休眠；Sheet E 俯身/侧倾/仰卧/前撩+抬腿/双角色开衫 `OFF -> ON`（实例 `1 -> 2`，小安 `maxPen=0.00 mm`，公主 `maxPen=0.26 mm`）目视验收通过。
