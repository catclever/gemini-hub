---
title: 'Slot 4 #041 结案回函与 invoker #054 门控/焦点隔离承接契约'
description: '承接 invoker #054 双世界 + 四零先验世界实证（L1 620/620 + L2 100/100），正式结案 Cartridge
  #041：否决将 bias=-1.5 或 [0.35,0.50) 半透明曲线设为默认门控，维持 hard_gate（100% 陷阱洁净、零 hook、WMT21=1.000）、不向双后端移植注意力偏置钩子，固化
  F1 strict_no_write、无索引 wp>=0.65 守卫、eta=0.0 与上游可选字段向前兼容。'
date: '2026-12-24'
---

# `Cartridge #041` 结案回函：承接 `invoker #054` 双世界原研定案（维持 `hard_gate` + `strict_no_write`）

> **上游原研来源**：`invoker #054`（`~/.gemini/Projects/invoker/kb/slot4_grayzone_translucent_bias_dual_world_findings.md`）  
> **对应本仓诊断单**：`slot4_world_gate_attn_bias_poc_and_invoker_handoff.md`（`Cartridge #041`）  
> **实证基线**：`Qwen/Qwen3-8B`（8-bit MLX，`temp=0.0`）× 三大队列（高先验 IP《哈利·波特》14 卡、零先验原创《雾港秘境》14 卡、`#056` `inner_vision` 4 个零先验世界 × 4 卡），经 L1 `lan_deepseek`（`620/620`，`0` 失败）+ L2 `gemini-4-hydrogen LOW`（`100/100`，`0` 失败）双层独立语义裁判定案。

---

## 1. 正式结案结论（NO-GO 替换默认硬门控）

1. **维持现行 `hard_gate` 双硬门控不变**：`Cartridge` 现行的 `world_prob >= 0.50` 且 `best_pool_sem >= sim_deadzone`（`fade_start_step = None`、零注意力 hook、休眠 `WMT21 ppl_ratio = 1.000`）在 HP + 雾港 + 4 个零先验世界上**全达 `100.0%` 陷阱洁净（`0.0%` 串台泄漏）**，且零先验原创世界的无书名问句天然落在 `wp = 0.624–0.841`，无需打开 `[0.35, 0.50)` 灰区。
2. **严禁将 `#041` PoC 中的 `bias = -1.5` 或 `[0.35, 0.50)` 半透明曲线设为默认门控**：
   - **高先验 IP（《哈利·波特》）**：`-0.75 / -1.50 / -2.25` 虽由预训练托住书名识别（`1.000`），但 L2 **半截幻觉率飙升至 `50% / 50% / 75%`**，且同名现实陷阱（`德怀特·穆迪 wp=0.489`、`黑袍化学老师 wp=0.451`）在 `-1.50` 下仍高达 **`66.7%` L2 / `33.3%` L1 泄漏**（直到 `-3.00` 才清零，但此时细节忠实度归零）。
   - **零先验原创世界（《雾港秘境》+ 4 个 `inner_vision` 世界）**：无预训练记忆托底时，`-0.75` 即在雾港诱发 **75% L2 半截幻觉**，`-1.50` 直接撞上**失明悬崖**（雾港 L2 `unc_rec 1.00->0.50, det_fid 1.00->0.25`；`inner_vision_4` L1 `unc_rec 1.00->0.40, det_fid 0.90->0.30`），且 `inner_vision_4` 在 `-1.50` 下仍有 25% L1 / 50% L2 陷阱泄漏。
3. **不需要向 `Cartridge` 双后端（`mlx_backend.py` / `torch_backend.py`）移植 36 层单步共享 `capsule_attn_bias` 注意力掩码钩子**：默认态 `bias = 0.0` 走零 hook 快路径，避免无谓增加双后端维护面；若未来特定已知 IP 确需显式 opt-in 实验开关，直接复用上游 `invoker/orrery/concepts.py` 的单步共享缓存配方（36 层 97.22% 复用率）。

---

## 2. 强制保留的四项运行时与 Schema 契约

1. **焦点隔离铁律（`F1: strict_no_write`）**：`MultiSlotFocusPolicy.gray_zone_isolation_mode = "strict_no_write"` 为永久默认；仅确认 `full_zone` 轮可写入焦点槽，任何未过 `full_zone` 线的灰区轮严禁写入确认槽或暂定槽（L2 证实 `F0 naive_write` 致 T2 100% 穿帮、`F2 tentative` 仍致 T2 50% 泄漏/跑题，唯有 `F1` 达 `T2_clean=1.00, T2_leak=0.00`）。
2. **无索引兜底红线**：`not pool_ids`（无词面命中）全局兜底分支必须永远死守 `world_prob >= 0.65 and best_all_sem >= sim_deadzone + 0.10`，绝不允许被任何灰区配置放松。
3. **禁用对数长度惩罚（`length_norm_eta = 0.0`）**：胶囊注意力呈峰值键主导，`eta > 0` 过度惩罚 `K=3` 胶囊并伤害细节忠实度。
4. **上游 Schema 向前兼容**：`pipeline/runtime/concept_atlas_v2.py` 在配置解析与落盘时兼容上游新增的可选字段 `gray_zone_policy`（默认 `curve_mode="hard_gate"`）与 `focus_policy.gray_zone_isolation_mode`（默认 `"strict_no_write"`）。

---

## 3. 若后续仍需救回《小王子》`0.45–0.49` 无书名书内题的正确路线

- 严禁在推理期打开 `[0.35, 0.50)` 半透明偏置；治本路径是在制卡编译期（`atlas_assembler.py`）增强线 A Woodbury Fisher 分类器对无专名情节问句与世俗重叠陷阱的判别边际，把真书内题的 `world_prob` 稳定推过 `0.50` 硬线。
