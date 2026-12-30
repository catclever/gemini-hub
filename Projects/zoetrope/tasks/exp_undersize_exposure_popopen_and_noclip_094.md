---
id: exp_undersize_exposure_popopen_and_noclip_094
title: 升级实验性原尺码拟合：0 穿底裤 + 小码真实露出与扣不上/撑开物理联动
status: completed
priority: high
tags:
- wardrobe
- experimental
- sizing
- noclip
session: conversation://ffdf8c26-ef7a-4429-8cf3-ff69658ac786
---

# 升级实验性原尺码拟合：0 穿底裤 + 小码真实露出与扣不上/撑开物理联动

## 任务目标与背景
升级 `#092` 实验性「🧪 原尺码拟合」物理机制，彻底消除公主穿小安绿裙子时底裤穿模（Charcoal Brief 透出）并让小码「露出 + 扣不上/撑开」与大码「垂长松弛」在视觉上清晰可辨：

### 核心需求
1. **彻底清零小码裙装穿底裤（Real-GLB 实证验证）**：
   - 修复 Pass 0 `u_crossSizeFitParams` 对锥形裙装/上衣做 Y 轴缩短时向内凹陷穿透 `underwear_brief` 的缺陷：增加锥形径向外扩防穿模补偿（`radialGuardM` / 锥形随 `|dy|` 补偿，对 Class B XPBD 裙装保持与 `body_base` / `underwear_brief` 零穿模），并用真实 `kaelina_curvy` `.glb`（`bottom_skirt_a_line.glb` vs `underwear_brief.glb`、`top_puff_sleeve.glb` vs `body_base.glb` & `underwear_bralette.glb`）实测验证 `0` 底裤穿透、`0` 皮肤穿透。
2. **小码真实「露出 + 扣不上 / 撑开」物理机制（复用现有形态键、零重烘）**：
   - **明显露出**：小码上衣/内搭缩短幅度提升至视觉清晰可辨（`lengthScale ≈ 0.84`，衣摆明显上提露腰腹/肚脐），小码短裙/连衣裙明显变短露更多绝对领域/大腿；
   - **自动撑开 / 扣不上底线形态键**（与用户手动滑条取 `max` 融合，不抢占手动操作）：
     - 前开襟款（如 `outerwear_cardigan`）：穿小码自动注入「扣不上微敞」底线（`slightly_open` / `front_open ~ 0.60`）；
     - 带领口形态键上衣（如 `top_puff_sleeve` / `top_fitted`）：穿小码自动注入「领口撑开」底线（`state_collar_loose ~ 0.55`）；
     - 抹胸/裙装：联动强 `#067` 束口勒肉（`1.55×–1.75×`，严守 `<= 3.5mm` 硬护栏）与 `#065` 弹力束缚。
3. **大码（小安穿公主衣）视觉同步更清晰**：
   - `lengthScale = 1.11`、`radialLooseM = +0.0045m`（肩/腰挂点锁定，下摆与袖口明显垂长宽松）。
4. **严格保持生效边界与红线**：
   - 仅在实验开关开启且单品有明确 `xiaoan` / `kaelina` 归属并穿在另一角色身上时生效（无角色标签/通用衣绝对不触发）；
   - 保留 100% 软体抖动与 `#089` 法线贴图、Pass 0 `15/16` 属性、Pass 1 `<= 8` 采样器、`46 / 34 / 11 / 8` 冻结 API。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **真实 `kaelina_curvy` `.glb` 穿模与变短实测**：
  - `bottom_skirt_a_line`（`anc=0.50, ls=0.72, rad=+6.5mm`）：裙摆真实缩短 **`56.7mm`**，对 `underwear_brief.glb` **`0` 穿模（`0.00mm`）**、对 `body_base.glb` **`0` 穿模**；
  - `bottom_skirt_pleated_long`（`anc=0.50, ls=0.84, rad=+5.5mm`）：裙摆真实缩短 **`91.5mm`**，对 `underwear_brief` & `body_base` **`0` 穿模**；
  - `top_puff_sleeve`（`anc=0.68, ls=0.62, rad=+3.5mm`）：衣摆真实缩短 **`41.6mm`**（清晰露腰），对 `underwear_bralette` & `body_base` **`0` 新增穿模**，自动注入 `state_collar_loose: 0.58` 领口撑开底线；
  - `outerwear_cardigan`：自动注入 `state_front_open: 0.62` + `state_collar_unbuttoned: 0.45` 扣不上微敞底线；
  - 大码（小安穿公主衣）：升级至 `lengthScale=1.11` / `radialLooseM=+4.5mm`；通用/无标签衣严格保持 `mode: "auto"` 不受开关影响。
- **合并后核心回归**：
  - `Tests/test_exp_undersize_exposure_and_noclip_094.py` **3/3 OK**、`Tests/test_per_item_colorway_and_exp_sizing_092.py` **3/3 OK**、`Tests/test_stacking_morph_decouple_and_depth_086.py` **6/6 OK**（`#083` 2 处失败已核实为并行会话新增第 2 个 Pass 0 采样器及重建 `kaelina_curvy` `inner_top_tube_top` 胸围净空扩大至 `9.38mm` 所致，零 `#094` 回归）。
  - 全红线守恒：Pass 0 `15/16` 属性、0 新增采样器、`46 / 34 / 11 / 8` 冻结 API、100% 保留并行会话的软体抖动与 `#089` 法线贴图代码。

### 2. 交付追踪（Delivery Trace）
- 新增文件：`Tests/test_exp_undersize_exposure_and_noclip_094.py`。
- 合并落盘：`web/wardrobe_stack_engine.js`、`web/live_gbuffer.js`、`web/live_stage_controller.js`、`Tests/test_per_item_colorway_and_exp_sizing_092.py`（原件备份于 `/tmp/zoetrope_bak_094/`，草稿已清）。
- 状态：`in_review`（待公主强刷实机复看效果）。
