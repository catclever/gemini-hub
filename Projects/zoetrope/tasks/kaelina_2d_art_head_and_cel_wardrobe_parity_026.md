---
id: kaelina_2d_art_head_and_cel_wardrobe_parity_026
title: Stage 4B：公主 Kaelina 2D 精绘头模双发型与手绘赛璐璐衣橱全量齐平
status: active
priority: medium
tags:
- kaelina
- 2d-head
- cel-wardrobe
- dual-character
session: conversation://98ada367-14e8-46c9-8be2-a4eaa6df5f19
---

## 任务目标与背景（Stage 4B）
将小安在 `#023` 验证成熟的终极混合管线（Stage 1 V1.2 真人比例 + 2D 精绘四层头模 + 真实胸型 A+B+C + 全套手绘赛璐璐多款式衣橱 + 三层帽发夹心 + MRT 层间接触阴影）完整复制同步至**公主（Kaelina, `kaelina_curvy`）**，实现双角色 100% 画质与体验齐平。

### 核心范围
1. **公主 2D 精绘头模双发型资产包（`assets/heads_2d/kaelina/`）**：
   - 严格对齐 `assets/concepts/kaelina_cel_ponytail_turnaround.jpg` 与 `kaelina_cel_long_turnaround.jpg`（清冷女王气质、灰紫发、灰紫瞳、1.723m 高挑沙漏体型）；
   - 生成并提取 **高马尾（`high_ponytail`）** 与 **及腰长发（`waist_long`）** 双套 Straight-Alpha `1024×1024` 2D 头部资产（`hair_back` / `face_base` / `hair_front` + 匹配灰紫瞳精绘五官 + 可选 2D 头饰三层夹心），对接现已导出的 Kaelina 16 帧 640p `head_anchors_2d`。
2. **公主手绘赛璐璐多款式衣橱与 640p 终极重烘**：
   - 将 `assets/sheets_hd/kaelina/` 全部剩余 PIL 程序服饰贴图升级为手绘赛璐璐高清画纸（深炭灰/冷紫/银白主题，含修身长袖/马甲、百褶裙/长裤、披肩、长袜与鞋履，并保留 Plan B 2048px 真实胸型肤质与 Plan C 覆胸剪裁）；
   - 在 `kaelina_curvy` 真人比例下重烘 `kaelina_full_body_idle_breathe` 与 `kaelina_bust_closeup_idle_breathe`（`uv_ok=True, zero_clip=True`），并支持主工作台双发型无缝热切。

### 前置依赖与参考
- 前置依赖：`#023`、`#015`
- 参考规范：`kb/zoetrope_character_concept_art_spec.md`、`kb/zoetrope_hybrid_3d_body_2d_art_head_spec.md`、`kb/zoetrope_phase22_realistic_bust_hat_sandwich_and_contact_shadow_spec.md`

### 交付验收清单
- [ ] 公主 Kaelina 双发型（高马尾 + 及腰长发）2D 精绘头模资产包与 `head_2d_spec.json` 零白边配准通过
- [ ] 公主全套手绘赛璐璐衣橱画纸升级与双机位 640p 多款式灯筒重烘（`uv_ok=True, zero_clip=True`）
- [ ] 主工作台切换小安 ↔ 公主（含双发型切换、真实胸型、换装、舞台直绘与指哪打哪划痕）实机 WebGL2 验收通过

### 2026-12-14 范围修订（衔接 `#028` Live Zoetrope 与 `#024` Plan A 规范）
- **明确裁剪项**：由于后续将通过 `#028`（Live Zoetrope 实时骨骼 G-Buffer）统一解锁零烘焙任意动作与自由凹 Pose，**本任务明确不再为公主离线烘焙额外 640p 多动作灯筒**（`walk_casual` / `wave_hello` / `chin_rest` 等全略，仅保留待机呼吸 `idle_breathe` 双机位重烘 + 360° 全景转盘）。
- **明确升级项（直接继承 `#024` Plan A 成果）**：
  1. 公主 2D 精绘头模（`assets/heads_2d/kaelina/`）直接按 **`kb/zoetrope_head_only_2d_art_and_3d_neck_spec.md`（无颈头模 / 下颌切口 × 100% 3D 连续脖颈）** 生产，声明 `"neck_ownership": "3d_body"` 与公主专属 `skin_base_rgb`（通过 `u_head2dSkinBaseRgb` 自动桥接 3D 脖颈，免人工调 `neck_profile_knots`），同步复用已有的 18 件 `assets/expressions/kaelina/*.png` 灰紫瞳动态五官；
  2. 补齐公主 `kaelina_full_body_turntable_360`（16 视角 640p 全景转盘 + 多款式衣橱 `variants`），并升级 `kaelina_full_body_idle_breathe` / `kaelina_bust_closeup_idle_breathe` 与剩余手绘赛璐璐画纸（含 `bottom_pleated_long / bottom_shorts / top_fitted` 等缺失变体）及双发型热切。

### 2026-12-14 边界确认与启动（`active`）
- **交付范围确认**：双发型（`high_ponytail` 高马尾 + `waist_long` 及腰长发）均按 **Plan A 无颈头模**补齐完整 **4 视角（`front / three_quarter / side_90 / back`）`1024×1024` 直通透明头模包** + 公主 **16 视角 640p `kaelina_full_body_turntable_360`** + 补齐缺失 4 套手绘赛璐璐衣橱画纸与双机位 `idle_breathe` 齐平（不烘额外多动作）。
- **美术审核节奏**：先由 Nano Banana 生成公主双发型 4 视角精绘底图并提取无颈头模预览给用户审风格神态，确认定稿后再触发 Blender Metal 烘焙与前端多发型热切联调。
