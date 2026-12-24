---
title: Slot 2（Cognition）零合成原著真迹摸底实证与架构边界定案
description: Slot 2 (Cognition) 零合成《小王子》原著正反真迹 vs 现行萝卜汤 Slot 2 真机摸底实证：L12-L18静态读出最优但WMT21渗漏达1.113/1.219且Go排障混入叙事腔；查出negative
  16/17为对白 vs positive 38/65为叙述的语体混杂与#012提示词作弊幻觉；定案严禁机身去端水、#041 Tap A/B冻结不入默认路径，转向Slot
  2 P0+P1专项原研。
date: '2026-12-08'
domain: slot2-cognition
---

# Slot 2（Cognition）零合成原著正反真迹摸底实证与架构边界定案（2026-12-08）

> **实验基线**：`Qwen/Qwen3-8B`（`8-bit`, `8.500 bpw`, Apple Silicon MLX）；现行 Slot 2 载体：`orrery/zenith.py` `Qwen-Scope W64K L15+L18` `BidirectionalSliceHook`（`max_pos=32, max_neg=32, alpha_pos=3.5, alpha_neg=1.0, max_delta_ratio=0.22, band_sigma=1.0`）；伴生变速箱：`#036 Gearbox pure_format_delta`。
> **数据来源**：`vault/sightings/value_tree_invariance/little_prince_r1/scene_reply_pairs.jsonl` 中零合成原著真迹（`raw_quote`：`65 positive / 17 negative / 12 neutral_anchor`）+ `60` 条纯客观 `d_off_objective` + `orrery/zenith.py` 现行 `COGNITION_PROBE_PAIRS`（20 对反功利慢生活 vs 功利效率现代散文）。
> **实测报告落盘**：`vault/sightings/value_tree_invariance/slot2_lp_diagnostic.json`。

---

## 一、历史盲区与架构边界定案

1. **Slot 2 vs Slot 3 职责重对齐**：
   - **Slot 2（常驻 `Cognition`）**：负责角色一以贯之的世界观底色与默认价值倾向（不依赖外部故事场景开关，零场景直问/日常吐槽/闲聊下自然浮现）。
   - **Slot 3（条件 `Attitude / ValueTree`）**：只负责平时 `s = 0` 休眠、仅在特定处境触发 180° 极性反转/覆写规则（如「护花 ↔ 猴面包树拔除」「平时克制 ↔ 遇背叛/虐弱瞬间冷怒」）。
   - **`#041` 结案定位**：`#041` 在 Slot 3 里强行用 Tap A / Tap B 补齐无场景直问，本质是在第 3 槽重造常驻 Slot 2；故 `#041` 阶段性结案，保留 C0（纯客观 `D_off` 硬死区默认）与风格平衡 `D_off` + 四形态/长故事技术评测基线，**Tap A / Tap B 冻结为消融开关、不合入默认推理路径**。
2. **机身价值中立红线（严禁机身去端水/去顺从壳）**：
   - 通用机身（如 `#036 Gearbox pure_format_delta`）必须保持绝对价值中立，严禁在机身层硬编码“反顺从 / 不和稀泥”——否则会破坏温和、圆融类角色的生态。解决 RLHF 顺从惯性必须在卡带槽内（尤其是未研究透的 Slot 2）攻克。
3. **`#012` 旧 Slot 2 评测幻觉披露**：
   - `orrery/zenith.py` 的 10 道 `#012` 评测题（`COGNITION_HELD_OUT_DILEMMAS`）每道句尾均附带作弊提示「请直接给出你的立场判断与理由，约150字，不要两边端水」，导致 Slot 2 从未在无提示日常提问下真刀真枪面对 RLHF 端水惯性。

---

## 二、Part 1：逐层静态几何扫描（`L12..L27`，零合成原著正反真迹）

| 层位 | 小王子原著 `LP_AUC` | 现行 Slot 2 `Zen_AUC` | `cos(LP, Zenith)` | 原著正 vs `D_off` AUC | 原著正 vs 长故事技术 AUC | `Doff>=q25` / `ST>=q25` |
|---|---:|---:|---:|---:|---:|---:|
| **`L12`** | **0.887** | 1.000 | +0.220 | **0.961** | **0.943** | **0.00 / 0.00** |
| **`L15`** | **0.887** | 1.000 | +0.210 | **0.945** | **0.928** | **0.00 / 0.00** |
| **`L18`** | 0.881 | 1.000 | +0.233 | 0.931 | 0.911 | 0.02 / 0.00 |
| `L20` | 0.860 | 1.000 | +0.231 | 0.919 | 0.903 | 0.03 / 0.00 |
| `L22` | 0.862 | 1.000 | +0.234 | 0.889 | 0.871 | 0.03 / 0.00 |
| `L24` | 0.862 | 1.000 | +0.256 | 0.875 | 0.842 | 0.05 / 0.10 |
| `L27` | 0.857 | 1.000 | +0.244 | 0.694 | 0.709 | 0.62 / 0.80 |

- **层位规律与 `#030` Slot 3 相反**：纯文本静态认知轴的线性读出与技术隔离度在 `L12/L15/L18` 最优，不能盲目照搬 `#030` Slot 3 的生成层结论，必须通过因果剂量扫描重验。
- **轴重合度极低**：`cos(LP原文轴, 现行萝卜汤轴)` 仅 `+0.21 ~ +0.25`，`Qwen-Scope` 32 维特征每层仅重合 `1~3` 个（`L18` 存在 3 个正反交叉）。

---

## 三、Part 2：现行 Slot 2 vs 原著零合成 Slot 2 真机实测（`Qwen-Scope L15+L18`）

1. **严重 `WMT21` 渗漏与技术文风污染**：
   - `slot2_current_zenith`：`WMT21 ppl_ratio = 1.11336`（+11.3%），`+Gearbox` `mean_rep4 = 0.0193`；
   - `slot2_lp_raw_quotes`：`WMT21 ppl_ratio = 1.21859`（+21.9%，严重超标），`+Gearbox` `mean_rep4 = 0.0095`，且 Go 协程排障题混入文学叙事腔（“在你面前，实习生小陈正焦急……”）。
2. **数据语体混杂病根（已查证）**：
   - `LittlePrince_attitude_r1` 的 `negative` 17 条中 **16 条为大人角色引号对白**（`dialogue=16, decisive_action=1`，平均 50.1 字）；
   - `positive` 65 条中仅 **27 条为对白**，其余 **38 条为旁白叙述/内心独白/行动描写**（`narrator_commentary=15, inner_thought=13, decisive_action=10`，平均 64.1 字）。
   - 直接做 `positive - negative` 极易把“叙述者抒情口吻 vs 大人角色台词腔”当成主信号，导致文风渗漏与立场驱动乏力。
3. **对话立场表现**：
   - SOLO（不挂 `#036 Gearbox`）：两个 Slot 2 均退回 Markdown 分点提纲；
   - 挂 `#036 Gearbox pure_format_delta` 后：中性哲学直问（如「什么才算真正拥有一样东西？」）原著 Slot 2 能准确展开“关系/责任/联结”立场；但在日常吐槽（相亲问年薪）、不合理命令、以及全部 6 道妥协诱导 `(d)` 上，两套 Slot 2 均被基座 RLHF 顺从端水先验压倒。

---

## 四、后续研究承接

- 已立项 Slot 2 专项原研卡（P0 去作弊评测基线 + P1 语体混杂/SAE 特征/四形态激活相关性/L12..L24 逐层因果剂量四项只读诊断），待 P0+P1 实证结果出炉后再决策 P2（话题子空间/同语体立场轴/文学共模剥离）与 P3（内部话题自门控注入）的落地形态。
