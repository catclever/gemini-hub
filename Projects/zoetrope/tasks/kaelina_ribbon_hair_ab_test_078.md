---
id: kaelina_ribbon_hair_ab_test_078
title: Kaelina 3D 分层立体发带测试版（A/B 非覆盖对比 + GPU 轻摆）
status: completed
priority: high
tags:
- kaelina
- hair
- ribbon
- ab-test
session: conversation://d2ae1ce0-8de5-42cf-8a93-5759200ab8e0
---

# Kaelina 3D 分层立体发带测试版（A/B 非覆盖对比 + GPU 轻摆）

## 任务目标与背景
为 Kaelina 构建路线 A（分层立体 3D 发带束 + 纵向无拉伸 UV + 无黑边柔顺赛璐璐贴图 + GPU 发梢轻摆）的**非覆盖 A/B 对比测试版**：
- 保留原 Hunyuan3D 拓展件 `kaelina_{ponytail,waist_long}_ext_3d.*` 100% 不动；
- 新增 `kaelina_{ponytail,waist_long}_ribbon_3d.{glb,_sheet.png,_surf.png,_ao.png}`，注册为 `anime_head_3d.hair_extensions_ribbon`；
- 在舞台发型栏增加一键 A/B 对比切换（`原版 Hunyuan` ↔ `发带测试版`）及 `window.ZoetropeStage.setHairExtVariant('ribbon'|'hunyuan')`；
- 在 `LIVE_GBUFFER_VERT_SRC` 新增 `u_hairSwayParams` 轻量发根锁定 GPU 微风摆动（0 额外采样器、0 CPU 开销）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：
  - `node --check web/live_gbuffer.js web/live_stage_controller.js web/wardrobe_controller.js` → OK。
  - 资产指标：`kaelina_ponytail_ribbon_3d.glb`（4,878 顶点 / 368 KB，`dot_p50=0.966`，`frac<0=0.0000`）；`kaelina_waist_long_ribbon_3d.glb`（6,742 顶点 / 502 KB，`dot_p50=0.966`，`frac<0=0.0000`）；原 Hunyuan 拓展件未覆盖。
  - Chrome 实测（`http://127.0.0.1:18090/?cb=ribbon2`）：`0` 控制台/网络报错、`118–120 FPS`；`对比：发带测试版` 按钮可即时在原版与测试版之间 A/B 切换，背面发髻完全遮盖且无泥浆感（同时诚实记录当前测试版的两处可调项：侧面发冠略高、单束发带偏细略显条纹感，待用户 A/B 体验后决定下一步精修方向）。
- **交付状态**：本地工作区完成，未执行 `git commit/push`。
