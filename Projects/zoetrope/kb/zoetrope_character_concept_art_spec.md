---
title: Zoetrope 角色清透赛璐璐 2D 基准立绘规范
description: 归档 Zoetrope 公主与小安清透赛璐璐立绘路径及体型基模绑定关系，并明确内衣独立为 Layer 1 3D 薄壳部件以支持战损穿透与肩带滑落/半褪。
date: '2026-12-10'
---

# Zoetrope 角色清透赛璐璐 2D 基准立绘规范

## 1. 选定画风与用途
- **选定主风格**：`anime_cel_shaded`（清透日系赛璐璐，清晰细墨线 + 二阶明暗，纯白背景、正背双面站立 A-pose）。
- **核心作用**：作为 `Stage 2/3 (#009/#010)` 3D 发型/服饰部件拆解与图纸转 3D 管线、以及 `Stage 4 (#011/#012)` 纸娃娃贴图与 3D→2D 风格化映射的标准参考基准。

## 2. 角色归档目录与参数映射
索引文件：[`assets/concepts/concepts_index.json`](assets/concepts/concepts_index.json)  
合集预览：[`assets/concepts/cel_concepts_review_sheet.jpg`](assets/concepts/cel_concepts_review_sheet.jpg)

| 角色 | 绑定基模 (`mannequins_index.json`) | 外观与配色要点 | 初始打底 | 归档文件 |
| :--- | :--- | :--- | :--- | :--- |
| **公主 (Kaelina)** · 高马尾 | `kaelina_curvy` (`~1.72m`) | 女王冷冽气质；灰紫发、灰紫瞳；高挑紧致体型 | 深炭灰简洁两件式打底 | `assets/concepts/kaelina_cel_ponytail_turnaround.jpg` (`1152×864`) |
| **公主 (Kaelina)** · 及腰长发 | `kaelina_curvy` (`~1.72m`) | 同上脸型与体型；灰紫长发自然垂至腰线且保留腰臀可读性 | 深炭灰简洁两件式打底 | `assets/concepts/kaelina_cel_long_turnaround.jpg` (`1152×864`) |
| **小安 (Xiaoan)** · 齐耳外翘短发 | `xiaoan_full` (`~1.60m`) | 柔和圆润体型；银白齐耳外翘短发、深祖母绿瞳；同色系狐耳与蓬松狐尾 | 奶白简洁两件式打底 | `assets/concepts/xiaoan_cel_turnaround.jpg` (`1248×832`) |

## 3. 内衣分层与战损 / 半褪架构约束（Layer 0 / Layer 1 / Layer 2）
- **严禁将内衣烤死在素体皮肤底图上**：`#008` 素体网格在贴图投影时，只承载 **Layer 0 纯净皮肤底图（含五官与 `#013` 伤痕锚点）**。
- **内衣独立为 Layer 1 贴身 3D 薄壳部件**：立绘中的初始两件式打底内衣在 `#009`/`#010` 中需拆分为独立 3D 薄壳部件（上装/下装可分件），以便同时支持：
  1. **`#013` 战损与湿水**：独立 Alpha 撕裂破损穿透 + 湿水半透，破洞处直接透出 Layer 0 完整皮肤与伤痕；
  2. **`#014` 形态变化**：支持 `worn -> strap_slipped / half_off -> removed`（肩带滑落、半褪变形与脱除）。
- **Layer 2 外衣层**：外衣破损或半褪时优先透出 Layer 1 内衣（若内衣亦破损/半褪/脱除，则直接透出 Layer 0 皮肤）。
