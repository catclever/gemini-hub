# Zoetrope × Xiaoan 服装版型、物理操作轴与覆盖映射规范 (V1.0)

> **状态**：已定稿（公主审定通过，2026-12-11）  
> **关联任务**：`affordance_driven_state_axes_and_graded_stages_021` (`backlog`)  
> **参考源**：`/Users/kael/Projects/xiaoan/xiaoan-tamagotchi/shared/body_topology.json`, `wardrobe_rules.json`, `wardrobe_knowledge/SKILL.md`, `wardrobe.md`

---

## 1. 设计原则

1. **按物理版型能力（Affordance）驱动，不按槽位硬编码**：
   - 状态档位与可执行操作绑定在单品的 **物理版型类型（`archetype`）** 与 **动作轴（`state_axes`）** 上，而非写死在 `top` / `outerwear` / `bottom` 槽位上。
   - 换装时，前端 UI 严格依据 `layered_reel.json` 中该单品声明的 `state_axes` 动态生成按钮/滑块，杜绝“给披风解扣子”或“把套头衫敞怀”等穿帮交互。
2. **星型互斥主轴 + 少量白名单精选组合态（防组合爆炸）**：
   - 物理互斥的动作轴（如短裙的「撩裙」与「褪裙」）围绕 `worn` 构成星型互斥树，状态数线性相加而非笛卡尔积相乘；前端点击另一互斥分支时自动归零原轴。
   - 仅对物理可共存且具高表现力的少量双轴组合（如开衫 `slightly_open + one_shoulder`、短裙 `waist_tilted + hem_lift_1`）在单品配置中显式声明 `allowed_combos` 白名单，利用 Blender Shape Key 线性叠加增量烘焙，将单件复杂服装状态总数稳控在 **6~10 个** 以内。
3. **单 Shape Key 多级程度采样（零额外建模成本）**：
   - 具备连续程度变化的动作（如撩起下摆 `hem_lift`），在 Blender 中只需制作 **1 个** 满幅度 Shape Key（如 `state_hem_lifted`），烘焙器按 `graded_samples: [0.35, 0.65, 1.0]` 自动采样输出 `hem_lift_1`（轻撩 35%）、`hem_lift_2`（中撩 65%）、`hem_lift_3`（高撩 100%）。
4. **与 `xiaoan-tamagotchi` 双向无缝桥接**：
   - 每个 Zoetrope 细粒度状态均声明 `xiaoan_status`（归并到 `worn / half_off / removed / misused`）与 `exposed_grids`（对应 `body_topology.json` 三级部位节点），支持将来与 `xiaoan` 覆盖率/露肤及物理感官系统直接打通。

---

## 2. 九大服装物理版型（Garment Archetypes）+ 配饰类

| 版型代码 (`archetype`) | 中文名称 | 对应 `xiaoan` `#类型-` | 占用的 Zoetrope 3D 壳层 | 支持的物理动作轴 (`state_axes`) | 推荐白名单组合 (`allowed_combos`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `front_open_top` | 前开襟上装/外套 | `上装` / `外套`（衬衫、开衫、夹克、大衣） | `top` 或 `outerwear` | `front_opening`, `shoulder_slip`, `soft_compress` | `slightly_open+right_shoulder`, `wide_open+arm_crook` |
| `clasp_cloak` | 领扣披风/斗篷 | `外套`（披风、斗篷） | `outerwear` | `clasp_drape` | — |
| `pullover_top` | 套头上装/泡泡袖 | `上装` / `打底`（T恤、毛衣、卫衣、泡泡袖） | `top` 或 `inner_top` | `hem_lift` ∥ `shoulder_slip`, `soft_compress` | `collar_loose+compressed` |
| `strapless_band` | 无肩带抹胸 | `内衣` / `打底`（`#无肩带` 抹胸、裹胸） | `underwear_top` 或 `inner_top` | `strapless_drop` | — |
| `strapped_lingerie` | 有肩带内衣/吊带 | `内衣` / `打底`（文胸、细吊带、肚兜） | `underwear_top` 或 `inner_top` | `shoulder_slip` ∥ `front_unclasp_drop` | — |
| `one_piece` | 连衣裙/连体衣/睡裙 | `连体` / `泳装` / `睡衣` / 连衣裙 | `top + bottom` 双壳 | `hem_lift` ∥ `shoulder_slip` ∥ `upper_peel_waist` | `one_shoulder+hem_lift_1` |
| `separates_bottom` | 半身裙/短裤/长裤 | `裙装` / `短裤` / `长裤` | `bottom` | **裙装**：`hem_lift` ∥ `waist_slide`；**裤装**：`waist_unbutton` → `waist_slide` | **裙装**：`waist_tilted+hem_lift_1` |
| `underwear_bottom` | 底裤/安全裤/丁字裤 | `内裤` | `underwear_bottom` | `waist_slide`（含侧系带松开/单侧下滑） | — |
| `paired_limb` | 成对袜/手套/鞋 | `短袜`/`中袜`/`长袜`/`连裤袜`/`鞋`/`配饰` | `legwear` / `gloves_wrist` / `footwear` | `paired_side` × `tube_slide`（或单只脱鞋） | — |
| `accessory_unit` | 软/硬独立饰品 | `配饰` / `道具`（发饰、狐耳、帽、眼镜、项圈、狐尾） | `ear_acc` / `headwear` / `hair_ornament` / `face_acc` / `neckwear` / `tail` | `soft_compress` / `tilt_shift` | — |

---

## 3. 八大物理动作轴与标准档位定义（State Axes）

| 动作轴 ID | 中文名称 | 标准档位序列（均以 `worn` 为原点，末端均可 `removed`） | 烘焙方式 |
| :--- | :--- | :--- | :--- |
| `front_opening` | 前开襟轴 | `worn` (扣紧) → `collar_unbuttoned` (领口解扣) → `slightly_open` (微敞) → `wide_open` (完全敞开) | 独立 Shape Key 或分级采样 |
| `clasp_drape` | 领扣披挂轴 | `worn` (系扣) → `draped_loose` (松扣微敞) → `half_off` (单肩垂坠) | 独立 Shape Key |
| `hem_lift` | 下摆撩起轴 | `worn` → `hem_lift_1` (轻撩 35%) → `hem_lift_2` (中撩 65%) → `hem_lift_3` (高撩 100%) | **单 Shape Key (`state_hem_lifted`) 多级采样 `[0.35, 0.65, 1.0]`** |
| `shoulder_slip` | 肩部滑落轴 | `worn` → `collar_loose` (领口微敞) → `left_shoulder` / `right_shoulder` (左右独立滑肩) → `half_off` (双肩滑落) → `arm_crook` (挂肘) | 独立 Shape Key |
| `strapless_drop` | 抹胸下滑轴 | `worn` → `drop_peek` (微滑露上缘) → `drop_half` (下拉半露) → `drop_waist` (滑落腰间) | 单 Shape Key 多级采样 `[0.35, 0.70, 1.0]` |
| `waist_slide` | 腰头褪下轴 | `worn` → `waist_tilted` (腰头斜滑/单侧下滑) → `mid_thigh` (褪至大腿) → `knee_ankle` (褪至膝弯/脚踝) | 独立 Shape Key 或分级采样 |
| `tube_slide` | 筒状下滑轴 | `worn` (拉直) → `slouch_one` (单只滑落) → `slouch_both` (双只下滑) → `ankle_bunched` (堆叠脚踝/手腕) | 独立 Shape Key |
| `paired_side` | 成对单侧穿脱 | `both_worn` (双侧) → `left_only` (仅左) / `right_only` (仅右) → `removed` (双侧脱除) | 掩码/单侧隐藏或独立左右件 |
| `soft_compress` | 软体受压轴 | `worn` ↔ `compressed`（由 `layer_rules` 外层覆盖自动触发，支持手动覆盖） | 独立 Shape Key + 自动规则 |

---

## 4. 数据契约与 `xiaoan-tamagotchi` 双向映射 Schema

在 `parts/part_spec.py`、`garments/state_engine.py` 及 `layered_reel.json` 中，每件单品的动作轴与状态遵循如下 JSON 契约：

```json
{
  "part_id": "bottom_skirt_a_line",
  "archetype": "separates_bottom",
  "xiaoan_types": ["裙装"],
  "zoetrope_layers": ["bottom"],
  "exclusive_axis_groups": [["hem_lift", "waist_slide"]],
  "state_axes": {
    "hem_lift": {
      "label": "撩裙",
      "shape_key": "state_hem_lifted",
      "states": [
        { "id": "hem_lift_1", "label": "轻撩 35%", "weight": 0.35, "xiaoan_status": "half_off", "exposed_grids": ["膝盖上方(绝对领域)"] },
        { "id": "hem_lift_2", "label": "中撩 65%", "weight": 0.65, "xiaoan_status": "half_off", "exposed_grids": ["大腿"] },
        { "id": "hem_lift_3", "label": "高撩 100%", "weight": 1.00, "xiaoan_status": "half_off", "exposed_grids": ["大腿", "骨盆"] }
      ]
    },
    "waist_slide": {
      "label": "褪下",
      "states": [
        { "id": "waist_tilted", "label": "腰头斜滑", "shape_key": "state_half_off", "weight": 1.0, "xiaoan_status": "half_off", "exposed_grids": ["侧腰(左/右)", "小腹上侧（肚脐下方）"] },
        { "id": "mid_thigh", "label": "褪至大腿", "shape_key": "state_mid_thigh", "weight": 1.0, "xiaoan_status": "half_off", "exposed_grids": ["骨盆", "臀部"] },
        { "id": "knee_ankle", "label": "褪至膝弯", "shape_key": "state_knee_ankle", "weight": 1.0, "xiaoan_status": "half_off", "exposed_grids": ["骨盆", "臀部", "大腿"] }
      ]
    }
  },
  "allowed_combos": [
    {
      "id": "waist_tilted_hem_peek",
      "label": "斜滑+轻撩",
      "combine": { "state_half_off": 0.85, "state_hem_lifted": 0.35 },
      "xiaoan_status": "half_off",
      "exposed_grids": ["侧腰(左/右)", "膝盖上方(绝对领域)"]
    }
  ]
}
```

### 不变式门禁（所有状态与组合态必须满足）
1. **UV 拓扑严格不变**：`basis_uv_sha256 == state_uv_sha256`、`topology_identical == True`；
2. **零穿模**：对素体及直接内层满足 `clipping_vertex_count == 0`；
3. **里衬热替换兼容**：任意半褪/敞开/撩起态均可声明可选 `state_sheet_override` 翻折里衬贴图，未声明时无缝复用基础 Sheet。
