---
id: kaelina_2d_art_head_and_cel_wardrobe_parity_026
title: Stage 4B：公主 Kaelina 2D 精绘头模双发型与手绘赛璐璐衣橱全量齐平
status: backlog
priority: medium
tags:
- kaelina
- 2d-head
- cel-wardrobe
- dual-character
session: null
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
