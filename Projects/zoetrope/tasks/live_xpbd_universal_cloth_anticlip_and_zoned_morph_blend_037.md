---
id: live_xpbd_universal_cloth_anticlip_and_zoned_morph_blend_037
title: Live 2.0 全动作通用防穿模、60Hz 实时 XPBD 悬垂布料与分区互斥/叠加体系（方案 B × 方案 C）
status: completed
priority: high
tags:
- live-2.0
- cloth-physics
- xpbd
- anti-clipping
- morph-blending
session: conversation://98ada367-14e8-46c9-8be2-a4eaa6df5f19
---

## 任务目标与背景（接续 `#034`）
在 `#034` 完成版型原型驱动的双方向撩起与多向褪下后，针对实测反馈的两大核心体验瓶颈，建设 Live 2.0 **全动作通用防穿模与实时 XPBD 悬垂布料体系**，并实现 **方案 B（分区权重叠加 + 智能互斥）与方案 C（60Hz 实时 XPBD 悬垂布料）的协同共存**：

1. **全动作通用防穿模（解决坐姿 `sit_idle` 手穿裙子、披风穿模与自由凹造型穿模）**：
   - **Phase 1（常驻全身 14 胶囊 SDF + 服装表面感知手部 IK + 方案 B 分区互斥）**：
     - 取消 GPU 碰撞外推的 `u_morphActivity > 0.01` 限制，使其在 `worn` 正常穿着态（坐/走/转身/自由凹造型）也常驻生效；
     - 将碰撞体从 10 椭球升级为 **14 胶囊/椭球全身人体 SDF**（补齐 `LeftHand` / `RightHand` 双手掌、双小腿与坐姿椅面平面约束）；
     - 升级 Live 2.0 手部防穿模 IK（`antiPenetrationEnabled`）：感知当前所穿裙摆/披风表面包络，使坐姿双手自然落在裙面上方 `+8mm` 而不捅穿裙面；
     - 针对大弯折关节（坐姿屈膝/弯腰）按衣层顺序补动态壳层法向保护，防止内衣/打底裤反穿外层。
   - **Phase 2（60Hz 实时 XPBD 悬垂布料引擎 · 方案 C）**：
     - 为裙摆（`bottom_skirt_*`、`dress_camisole_mini` 下摆）与披风（`outerwear_cloak`）构建浏览器端 60Hz 轻量 **XPBD 位置动力学代理网格解算器**（每件约 400–800 粒子，单帧 ~1ms），基于 Phase 1 的 14 胶囊全身 SDF 与坐面约束实时解算重力垂坠、坐姿平铺、摆臂拨开披风与自由凹造型防穿模；
     - 零离线逐动作重烘，新款式只需标注自由悬垂区即可通用生效。

2. **方案 B × 方案 C 协同共存（解决「下褪」与「撩起」同时触发畸变）**：
   - **方案 B（结构区与手势意图层）**：
     - 普通半裙 / 抹胸：`hem_lift` 与 `half_off` 严格遵循 `exclusive_axis_groups` 平滑互斥（拉动一方另一方自动平滑归零，绝不线性向量打架）；
     - 上衣（`pullover_top`）：轻度单肩滑落（`0–35%`，仅作用于肩/上胸）允许与轻度下摆撩起按上下半身空间权重平滑分区共存；超过 `35%` 进入腰间半褪后自动让位清零撩起；
     - 连衣裙（`one_piece`）：腰线以上脱肩与腰线以下撩裙摆按空间分区独立共存，互不拉扯；
   - **方案 B 驱动方案 C（无缝衔接）**：方案 B 决定衣服的穿脱锚点、单肩状态与手捏提拉目标（动态 Pin / Tether 引导约束），方案 C 实时解算悬垂裙摆与披风在当前姿态和穿脱状态下的真实折叠与防穿模，两者长期共存、互补增效。

## 架构边界与依赖
- 前置依赖：`#028`、`#030`、`#032`、`#034`
- 并发隔离红线：严格不触碰 `#033` / `#035` / `#036` 任何 3D/2D 头部与头发模块。
- 参考规范：`kb/zoetrope_organic_dual_lift_cloth_and_wardrobe_sliders_spec.md`、`kb/zoetrope_live_gbuffer_and_per_preset_cloth_morphs_spec.md`、`kb/zoetrope_cascade_interlayer_shell_clearance_spec.md`。

## 交付验收清单
- [ ] Phase 1：Live 2.0 方案 B（分区权重叠加：连衣裙上下自由叠加、上衣轻度单肩+轻撩共存、超阈值与半裙平滑互斥）上线并同步 UI 状态
- [ ] Phase 1：全姿态常驻 14 胶囊全身 SDF（含双手掌 + 坐面）与裙面感知手部防穿模 IK，验收 `sit_idle` 坐姿双手落于裙面上方不穿裙
- [ ] Phase 2：60Hz 实时 XPBD 悬垂布料解算器接入裙摆（A 字裙/百褶长裙/铅笔裙/连衣裙）与披风（`outerwear_cloak`），验收站/坐/走/自由凹造型全动作零穿模且稳定 60 FPS
- [ ] 方案 B 动态 Pin 锚点与方案 C XPBD 协同联调验收，全套单元测试回归通过并归档规范至 KB

## 验证结论（Phase 1 + Phase 2 合并验收）
- **1. 质量验证（实证命令、真实皮肤零穿模与实机浏览器验收）**：
  - 全量合并后回归套件：`.venv/bin/python -m unittest Tests/test_live_xpbd_cloth_037.py Tests/test_live_xpbd_integration_037.py Tests/test_live_zoetrope_028.py Tests/test_live_zoetrope_032.py Tests/test_live_dual_lift_ui_034.py -v` -> **39/39 OK**（其中 `test_live_xpbd_cloth_037` 6/6、`test_live_xpbd_integration_037` 6/6、`test_live_zoetrope_028` 9/9、`test_live_zoetrope_032` 8/8、`test_live_dual_lift_ui_034` 10/10，零失败零跳过）。
  - 真实 `body_base.glb`（14,517 顶点）+ `legwear_overknee_socks.glb` 坐姿 `sit_idle` 实测层级堆叠：
    - `xiaoan_full`：拟合锥形胶囊皮肤覆盖 `99.4%–100%`；大腿顶 `0.6144m` < 过膝袜顶 `0.6187m` < `bottom_skirt_a_line` 前摆 `0.6245m`（`+5.7mm` 过膝袜余量，0 大腿穿模）< 抬起后双手（`0.6761–0.6880m`）；`outerwear_cloak` 距真实上臂/肩头皮肤 `0` 穿模（`+22.47mm` 余量）。
    - `kaelina_curvy`：拟合锥形胶囊皮肤覆盖 `99.5%–100%`；过膝袜顶 `0.6473m` < `bottom_skirt_a_line` 前摆 `0.6547m`（`+7.4mm` 余量，0 大腿穿模）< 抬起后双手（`0.7134–0.7301m`）；`outerwear_cloak` 距上臂/肩头 `0` 穿模（`+22.29mm` 余量）。
  - 真实 WebGL2 浏览器实机验收（`http://127.0.0.1:18090/`，`sit_idle` 60 FPS，零 JS/WebGL2 报错）：
    - 确认 `bottom` 方案 B 互斥联动（拉起 `70%` 后拉褪下 `50%`，拉起自动归 `0%`）；
    - 实机截屏复核（`final_step_28.png`）：公主与小安在 `sit_idle` 3/4 视角下，双手稳落于裙面上方、裙摆干净覆盖坐姿大腿与过膝袜顶缘、披风流畅披垂于肩臂后侧无穿模。
  - 并发隔离：`diff -u` 自动化守卫确认严格零触碰 `#033/#035/#036` 3D/2D 头部、头发与表情代码。
- **2. 交付留痕与知识沉淀**：
  - 新增核心模块与测试：`web/live_cloth_xpbd.js`、`Tests/test_live_xpbd_cloth_037.py`、`Tests/test_live_xpbd_integration_037.py`；
  - 无损合入主干：`web/live_gbuffer.js`、`web/player.js`、`Tests/test_live_zoetrope_032.py`、`Tests/test_live_dual_lift_ui_034.py`（所有 `_task_037` 草稿与临时备份已清理）；
  - 知识库规范已入库：`kb/zoetrope_live_xpbd_universal_cloth_anticlip_and_zoned_morph_blend_spec.md`；
  - 预览服务 `http://127.0.0.1:18090/` 持续在线，待用户终验确认后流转 `completed`。
