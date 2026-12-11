---
id: unified_stage_and_art_grade_stamps_020
title: 主舞台大合流与美术级透明 PNG 战损印章包
status: completed
priority: medium
tags:
- ui-unification
- stamps
- battle-damage
- stage-4
session: conversation://98eb6dab-9429-4bf9-8b77-070f0ae860cf
---

# 主舞台大合流与美术级透明 PNG 战损印章包

## 任务目标与背景
1. **主舞台大合流**：统一 `/` 与 `/layered.html` 两套入口，将 `#016`（16 层独立分级换装与多态受压）、`#012`（640×640 多动作灯筒）、`#013`（局部 UV 破口/水渍/伤痕）与 `#017`（精绘画纸与多档半褪）收口到同一套播放器与 `reel.json` 规范。\n2. **美术级手绘透明 PNG 战损印章包**：基于 `assets/stamps/stamps_index.json` 扩展接口，制作高质量手绘透明 PNG 印章资产（带毛边丝线裂口、细腻齿痕、创可贴、纱布、蕾丝抽丝、水彩渍），替代当前程序化 Canvas 线条，并完成 `#013` 最终视觉验收。\n\n起源对话：`conversation://98eb6dab-9429-4bf9-8b77-070f0ae860cf`。参考：`kb/zoetrope_stage4_actions_watercolor_and_three_layer_spec.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（主舞台大合流与美术级 PNG 印章包 · #020 交付验收）
- **质量与功能验证**：
  - 印章生成：`.venv/bin/python contracts/generate_stamps.py` 退出码 `0`，产出 12 张超采样 `512×512` 直通 RGBA 透明 PNG 印章（7 款皮肤层：`blush`/`scratch`/`bruise`/`bite`/`scar`/`bandage`/`gauze`；5 款服装破损蒙版：`slash`/`rip_hole`/`frayed_hem`/`burn_hole`/`lace_snag`，全量满足 `G≡0` 通道纯度）并自动注册至 `assets/stamps/stamps_index.json`。
  - 合并后 5 套契约/分层/统一舞台回归：`node --check web/shaders.js && node --check web/player.js` + `.venv/bin/python -m unittest Tests/test_unified_stage_and_stamps.py Tests/test_three_layer_damage.py Tests/test_garment_states.py Tests/test_wardrobe_layers.py Tests/test_hd_multistage.py -v` -> **41/41 passed (1.284s)**。
  - 合并后主播放器 HTTP 与不变量单测：`.venv/bin/python -m unittest Tests/test_web_player.py -v` -> **5/5 passed (0.523s)**。
- **交付产物**：`contracts/{generate_stamps.py,visual_state.py,visual_state_v1.schema.json}`、`assets/stamps/{stamps_index.json,marks/*.png,tears/*.png}`、`web/{shaders.js,player.js,index.html,styles.css}`、`Tests/{test_unified_stage_and_stamps.py,test_web_player.py,test_three_layer_damage.py}`（`web/layered.html`、`web/layered_player.js` 与 `#018` 目录零碰撞）。
