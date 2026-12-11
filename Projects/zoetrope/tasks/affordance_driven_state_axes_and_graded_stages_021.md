---
id: affordance_driven_state_axes_and_graded_stages_021
title: 版型能力驱动动态状态轴与全品类多级渐进档位体系
status: backlog
priority: medium
tags:
- zoetrope
- wardrobe
- garment-states
- affordance
session: null
---

# 版型能力驱动动态状态轴与全品类多级渐进档位体系

## 任务目标与背景
将衣着状态系统从“按槽位硬编码”升级为 **「版型能力驱动（Affordance / 动作轴）+ 单 Shape Key 多级程度采样」**，使不同物理版型的衣服自动呈现各自合理的精细档位与渐变程度，同时扩展内搭、内衣、过膝袜、鞋/手套/头饰等全品类精细档位。

### 1. 版型能力轴体系（Affordance-Driven State Axes）
每件 3D 单品在 `parts/part_spec.py` 与 `garments/state_engine.py` 中声明自身支持的物理动作轴（`affordances` / `state_axes`），而非由槽位写死：
- **`front_opening`（前开襟轴）**：适用于开衫、夹克、衬衫、大衣（新增 1 件前开襟外套原型如 `outerwear_cardigan` 以验证与披风的差异）→ `closed`（扣紧）→ `collar_unbuttoned`（领口解扣）→ `slightly_open`（微敞）→ `wide_open`（完全敞开）。
- **`clasp_drape`（领扣披挂轴）**：适用于斗篷、披风（`outerwear_cloak`）→ `clasped`（系扣）→ `draped_loose`（松扣微敞）→ `one_shoulder`（单肩垂坠）→ `removed`（不出现前襟解扣）。
- **`hem_lift`（下摆撩起轴 · 多级程度采样）**：适用于套头衫、A字裙/百褶裙、吊带等 → 单一满幅度 `state_hem_lifted` Shape Key 按 `graded_samples: [0.35, 0.65, 1.0]` 自动烘焙出 `hem_lift_1`（轻撩 35%）、`hem_lift_2`（中撩 65%）、`hem_lift_3`（高撩 100%）三档渐变。
- **`shoulder_slip`（肩部滑落轴）**：适用于泡泡袖、吊带、文胸、开衫 → `worn` → `left_shoulder` / `right_shoulder`（左右独立单肩滑落）→ `both_off_shoulder`（双肩滑落）→ `arm_crook`（挂肘）。
- **`waist_slide`（腰头褪下轴）**：适用于短裙、短裤、长裤、底裤 → `worn` → `waist_tilted`（腰头斜滑）→ `mid_thigh`（褪至大腿）→ `knee_ankle`（褪至膝弯/脚踝）。
- **`tube_slide`（筒状下滑轴）**：适用于过膝袜、长手套 → `pulled_up`（拉直）→ `slouch_one`（单只滑落）→ `slouch_both`（双只堆叠）→ `ankle_bunched`（堆叠脚踝/手腕）。
- **`soft_compress`（软体受压轴）**：保留泡泡袖在披风下压扁与狐耳在帽檐下压伏，并支持扩展狐耳羞怯飞机耳等情绪形态。

### 2. 烘焙与前端动态 UI 升级
- `garments/bake_layered_reels.py`：支持按 `graded_samples` 单 Shape Key 多采样点增量烘焙，并在 `layered_reel.json` 写入每件单品的 `state_axes` 元数据，严格维持全态 `uv_identical=True`、`clipping_vertex_count=0` 与锁定 Reverse-Z 深度范围。
- `web/layered.html` & `web/layered_player.js`：前端根据 `manifest.layers[id].state_axes` 动态生成对应档位按钮组与程度滑块（例如外套切换披风 vs 开衫时自动切换可用状态集），零硬编码。

### 3. 验收标准
- 新增前开襟外套原型与全品类多轴 Shape Key 烘焙验证报告（全态 `uv_identical=True`、`clipping_vertex_count=0`）。
- 生成多轴/多程度对比审片图（重点展示：开衫微敞/完全敞开 vs 披风松扣、裙摆/上衣 35%/65%/100% 渐进撩起、内衣/过膝袜多档下滑）。
- 单元测试覆盖全量 `affordances` 解析、单 Shape Key 多采样点与前后端兼容。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 4. 状态空间防爆炸约束（公主评审确认）
- **星型互斥主轴（Mutually Exclusive Axes）**：围绕 `worn` 展开互斥分支（如短裙的 `撩裙分支` 与 `褪裙分支` 互斥，状态数线性相加而非笛卡尔积相乘），前端点击另一分支时自动归零原互斥轴。
- **白名单精选组合态（`allowed_combos`）**：仅对物理可共存且具高表现力的少量双轴组合（如开衫 `slightly_open + one_shoulder`、`wide_open + arm_crook`、短裙 `waist_tilted + hem_lift_1`）显式声明白名单，利用 Blender Shape Key 线性叠加增量烘焙，将单件复杂服装状态总数稳控在 6~10 个以内。
- **前置定稿步骤**：在编写新 Shape Key 与烘焙代码前，先完成「服装版型类型 × 物理操作轴 × 档位与互斥/组合契约」的正式规范定稿（可对齐 `xiaoan` 项目的服装分类与部位覆盖词表）。

### 5. 定稿规范文档（权威契约）
- 完整版型、操作轴、白名单组合与 `xiaoan-tamagotchi` 双向覆盖映射规范已落盘：
  - 设计文档：`~/.gemini/Projects/zoetrope/design/2026-12-11_garment_affordance_and_taxonomy_spec.md`
  - 知识库索引：`kb/zoetrope_garment_affordance_and_taxonomy_spec.md`
- 后续启动 `#021` 编码与增量烘焙时，严格以该 V1.0 规范为唯一 Schema 基准。
