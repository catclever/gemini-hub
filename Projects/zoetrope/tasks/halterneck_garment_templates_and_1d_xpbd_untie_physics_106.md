---
id: halterneck_garment_templates_and_1d_xpbd_untie_physics_106
title: 挂脖装 3D 参数化双模板（上衣+文胸）与后颈解扣 1D XPBD 垂落物理
status: backlog
priority: high
tags:
- garment-physics
- xpbd
- halterneck
- 3d-templates
session: null
---

# 挂脖装 3D 参数化双模板（上衣+文胸）与后颈解扣 1D XPBD 垂落物理

## 任务目标与背景
在 #080 1D 细肩带 XPBD 底座之上，为 Zoetrope 补齐真实参数化 3D 挂脖装（Halterneck）基座与后颈解扣 1D XPBD 垂落物理，分两步交付：

- **Step 1（首款挂脖模板 + 挂脖 1D XPBD 核心引擎）**：
  - 在本地参数化建模管线（`parts/part_spec.py`、`parts/build_parts.py`、`garments/cloth_sim.py`、`garments/export_live_assets.py`、`contracts/build_cel_wardrobe_sheets.py`）产出双角色（`xiaoan_full` + `kaelina_curvy`）首款挂脖露背短上衣 `top_halter`（挂脖带做独立开放管带分量，在后颈正中自然分为左右两段对接，前端紧贴前胸上缘，衣身保留 `state_half_off` / `state_hem_lift_1..5` 目标层形态键）；
  - 扩展 `web/live_cloth_xpbd.js` `LiveStrapXpbdSolver`：新增 `neck_head` 颈部贴肤碰撞胶囊与 **后颈解扣自由末端（`openEnd: invMass[N-1] = 1`）模式**，零新增前端 UI，复用现有 `0%–100%` 滑块实现：`0%–20%` 后颈微松、`20%–65%` 后颈解扣沿颈侧滑向锁骨、`65%–100%` 两条自由系带在胸前自然垂荡 + 前襟/罩杯下褪（全链路零穿颈/零穿胸 + `#069` 防闪动休眠 + `< 0.1 ms`）。
- **Step 2（复用求解器扩展第二款挂脖模板 + 衔接 `#051`）**：
  - 产出双角色第二款挂脖文胸 `underwear_halter_bralette`（直接复用同一套挂脖带 1D XPBD 求解器，支持与 `top_halter` 多层叠穿隔离），并评估/支持将 `#051` AI 生衣「紫蕾丝黄边挂脖文胸」等挂脖变体平滑升级绑定至真·挂脖 3D 模板网格。
- **验收**：双角色专项 Node.js 实模单测 + Chrome WebGL2 视觉拼图逐张目视审查。

*（由 `#080` 实机验收讨论派生，待 `#080` 闪烁修复合入验收后立即启动。）*

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
