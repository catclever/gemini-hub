---
id: garment_state_transitions_and_layering_014
title: 衣着状态变化原研：多部件分层穿脱、半褪变形与优先验证
status: completed
priority: high
tags:
- research
- paper-doll
- xiaoan-handoff
session: conversation://9e92b546-bfb3-4871-bd91-3d1c44ac016b
---

# 衣着状态变化原研：多部件分层穿脱、半褪变形与优先验证

## 任务目标与背景
Origin: Cross-project architecture design from xiaoan-tamagotchi V3 (companion avatar garment state transitions).

面向多部件分层纸娃娃的「衣着状态变化（完整穿着 → 半褪/滑落 → 脱除）」专项研究与优先落地（衔接 #009 模块化 3D 部件库、#010 图纸展平管线与 #012 分层纸娃娃）：
1. **无需从头训练专用服装生成模型**：常规廓形复用标准 3D 部件 + 2D 画纸换皮，异形单品复用开源单图转 3D + 重展 UV（沿用 #009/#010 结论）；
2. **衣着形态变化机制原研**：对比并选型实现 `worn -> half_off / slipped -> removed` 穿脱与半褪变形的最优方案（如 Blender Shape Keys 形态键 / 布料 Pin Group 切换 / 少量关键状态变体网格 + UV 灯筒复用），兼顾防皮肤穿模遮挡掩码与布料自然垂坠；
3. **优先验证闭环**：在完整多动作烘焙前，优先跑通单套待机动作下的「分层独立脱衣 + 半褪状态切换」最小原型，为下游小安分身等纸娃娃应用提供无缝接入能力。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 补充架构约束（2026-12-10 拍板）：内衣层支持肩带滑落 / 半褪 / 脱除
- 本任务的 `worn -> strap_slipped / half_off -> removed` 状态迁移同时覆盖 **Layer 1 贴身内衣 3D 薄壳部件**（如上装肩带滑落、胸衣/底裤半褪变形与完全脱除），与 `#013` 内衣战损/湿水半透正交叠加。

- **动态解开 `body_occlusion_mask` 与内衬可见性**：当衣服/内衣切换至 `strap_slipped / half_off` 状态时，需同步放开原本被肩带或腰头覆盖区域的皮肤遮挡掩码（`body_occlusion_mask`），使底层 `Layer 0` 完整皮肤与伤痕自然露出，并确保翻折后的部件内衬不穿帮。

### 架构实施要点（2026-12-11 确认）
- **原研报告**：已归档至 `~/.gemini/Projects/zoetrope/design/2026-12-11_garment_state_transitions_and_soft_compression.md`，定型「物理/解剖引导 Shape Keys（`worn` / `half_off` / `compressed`）+ 100% UV 不变复用 + 分层独立 12-bit 无损 UV/Aux 灯筒」架构。
- **核心模块**：
  - `garments/{__init__.py,state_engine.py,bake_layered_reels.py}`：为 Stage 2 服饰注入 `state_half_off`（上衣滑肩、A字裙半褪、披风挂肘）与 `state_compressed`（泡泡袖受压贴臂），严格校验 `uv_sha256` 跨状态一致与 0 穿模；烘焙 16 帧待机呼吸循环的分层独立 12-bit 无损 `reel_uv.webp` + `reel_aux.webp` 与可涂鸦 `1024×1024` 画纸。
  - `web/{layered.html,layered_player.js}` + `server.py` 路由支持：本机 `localhost:18090/layered.html` 分层纸娃娃 WebGL2 优先验证台（非预乘 Alpha + `NEAREST` + Seam-Aware 4-tap 滤波 + 实时逐层切换 `worn/half_off/compressed/removed` + 右侧画纸涂鸦跨状态同步跟随）。
  - `Tests/test_garment_states.py`：单测覆盖 Shape Key UV 不变性、遮挡掩码收缩、12-bit 编码无损往返、分层灯筒清单与静态资源完整性。

## 验证结论
- **质量与功能验证（单次单测 + Blender 5.0 烘焙与目视实测）**：
  - 单元测试：`/Users/kael/Projects/zoetrope/.venv/bin/python -m unittest Tests/test_garment_states_task_states_014.py -v` → **8/8 PASSED (`0.420s`, 0 errors, 0 failures)**；JS 语法检查 `node --check web/layered_player_task_states_014.js` 退出码 `0`。
  - Shape Key UV 不变性与穿模校验（`assets/layered_reels/xiaoan_idle_layered/state_verification_report.json`）：`uv_invariant_all_passed=true`（`Basis` / `state_half_off` / `state_compressed` 跨状态 `uv_sha256` 100% 比特一致），`all_states_zero_clip=true`（4 件服饰全状态 0 穿模，`top_puff_sleeve` 软受压最大内收 `65.22mm`，最小余量 `+8.05mm`）。
  - 16 帧分层 12-bit 无损 UV/Aux/Depth 灯筒烘焙：`garments/bake_layered_reels.py` 退出码 `0`（`205.73s`，已修复 Blender 5.0 相机空间负 Z 深度反转），4 态对比图 `state_comparison_sheet.jpg` 目视验证正面/半褪/受压/脱除四态遮挡与贴合正确。
- **交付与产物路径**：
  - 原研文档：`~/.gemini/Projects/zoetrope/design/2026-12-11_garment_state_transitions_and_soft_compression.md`
  - 正式代码：`garments/{__init__.py,state_engine.py,bake_layered_reels.py}`、`web/{layered.html,layered_player.js}`、`Tests/test_garment_states.py`（6 份草稿已通过 `merger` 归位并清理）。
  - 烘焙资产：`assets/layered_reels/xiaoan_idle_layered/`（`layered_reel.json`、9 组 `1280×1280` 12-bit 无损 WebP 三通道灯筒、5 套共享 `1024×1024` 画纸与 `512×512` Surface Map、`state_comparison_sheet.jpg`）。
  - 当前状态：`in_review`（待用户确认后标记 `completed` 并沉淀知识库）。
