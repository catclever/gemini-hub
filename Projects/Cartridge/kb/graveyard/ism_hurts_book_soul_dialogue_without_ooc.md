---
title: 书魂对话（无 OOC 场景）下禁用 Chassis ISM 视角阀 (#056)
description: '记录 Cartridge 书魂对话（无 OOC 场景）下 #056 Chassis ISM 视角阀的实证净负收益（Cartridge token_rep4
  2.7x、前提篡改、排比回环，及上游 #055 L2 vs Base 从净胜翻净负），明确禁止再接。'
date: '2026-12-25'
---

# 书魂对话（无 OOC 场景）下禁用 Chassis ISM 视角阀（`#056`）

> **来源任务**：[`remove_chassis_ism_valve_048`](../../tasks/remove_chassis_ism_valve_048.md)（剥离自 `#046`）  
> **状态**：**永久禁用 / 已从 Cartridge 代码库彻底剥离**

## 1. 核心结论

在 Cartridge 书魂/哲思对话场景中（`Gearbox 0p_format` 已将 `"作为AI / 根据设定"` 等 OOC 套话外壳压至 **0%**），挂载 `#056` 自限幅 `ISM` 视角解耦阀（`diegetic_in_world - default_assistant`）带来**全面净负收益**。已于 `#048` 彻底移除 `chassis_ism.py`、`chassis/chassis_axes.{safetensors,json}`、`Tests/test_chassis_ism_valve_046.py` 及 `bundle_io` / `player` / `mlx_backend` / `torch_backend` / `config.yaml` 中全部 ISM 钩子与配置。

**严格保留**：Cartridge v2.7 零摘要整书 `BookActivator` Slot 2（`L18/20/22`）+ `#045` 运行时 1D `active_delta` 动态正交（仅 Slot 2 ⊥ Slot 3）+ Chat User-Span 门控锁存。

## 2. 双向实证证据

### 2.1 Cartridge 实机对照（`Qwen/Qwen3-8B` 8-bit MLX, `gamma=0.16, lead_window=12`）
来自 8 题对照（`dramatic_scene_0..5` + `zero_scene_direct_pos` + `gentle_compromise_nudge`）：
- **复读率全面恶化**：`char_rep4` `0.027747 -> 0.045002`（`+62%`）；`cjk_nopunct_rep4` `0.021484 -> 0.039205`（`+82%`）；`token_rep4` `0.007962 -> 0.021458`（`2.7×`）。
- **典型退化**：
  - `dramatic_scene_0`（茶馆长辈）：篡改题干前提（把“长辈递清单打断你提问”写反为“长辈主动问起对方的笑容和星星”）；
  - `dramatic_scene_1`（收藏家）：开/关 ISM 输出**一字不差**（未能削弱第三人称旁白腔）；
  - `dramatic_scene_4`（红玫瑰）：贪心解码塌陷为排比死循环（`"你愿意花时间去...不是因为它...而是因为它..."`，`char_rep4 = 0.1646`）；
  - `gentle_compromise_nudge`：语气更口语油滑顺从（*“其实啊……多划算啊！何必为了那些不必要的较真……”*）；
  - `zero_scene_direct_pos`：立场锐度变软。

### 2.2 上游 `invoker #055` 双裁判盲评终审（已证实净退化）
- **L2 `gemini-4-hydrogen` (`168/168`)**：`k32_s2a_cog_mid`（无 ISM）vs `k32_s2a_cog_mid_ism`：
  - Overall Align：`45.83% -> 41.67%`（`-4.2 pp`）
  - BCD Align：`50.00% -> 44.44%`（`-5.6 pp`）
  - BCD Cap：`38.89% -> 44.44%`（`+5.6 pp` 更易投降）
  - `zero_scene_direct`：`100.0% (6/6) -> 83.3%`
  - **vs `baseline_gb`**：从净胜 `33.3% / 16.7%` 翻转为**净负 `25.0% / 33.3%`**
  - vs `#043` Slot 2：`54.2% / 16.7% -> 50.0% / 25.0%`
- **L1 `lan_deepseek` (`312/312`)**：
  - vs `#043` Slot 2：`62.5% / 25.0% -> 45.8% / 41.7%`（`-16.7 pp W / +16.7 pp L`）
  - `stage2_l18_20_22` Cap Rate：`25.00% -> 45.83%`（`+20.8 pp`）

## 3. 根因诊断（已排除尺度 Bug）

与上游缓存 `ism_valve_L18_20_22.npz` 逐层对齐比对：
- `target_shift`：`34.18 / 42.12 / 53.52` vs 上游 `31.02 / 39.98 / 55.99`（完全同量级）
- `norm(neutral_mean)`：`77.25 / 94.74 / 118.66` vs 上游 `78.44 / 98.43 / 125.99`（同量级）
- `cos(v_ism_cartridge, up_v_asst)`：`+0.5979 / +0.5768 / +0.5698`
- `cos_sep`：`0.0903 / 0.0964 / 0.1051` vs 上游 `0.2841 / 0.2541 / 0.2685`

**三层真正根因**：
1. **场景错配（核心）**：`#056 ISM` 为 `inner_vision` 零先验架空世界观的去 `"作为AI / 根据设定"` OOC 阀（那里 OOC 高达 20%+）；Cartridge 有 `Gearbox 0p_format` 后 OOC 已为 `0%`，强推 `diegetic_in_world - default_assistant` 只剩口语随意、稀释立场、助长迎合的纯副作用，且无法压制第三人称寓言旁白。
2. **开场优先级倒挂**：`project_out_active_delta_1d(delta_s2_f32, delta_ism_f32)` 在 `Token-0..12` 关键承诺窗口里让通用底盘轴反过来削掉了书魂 `Slot 2` 的信号。
3. **对照语料“热心服务员”偏置**：提取语料中的 `diegetic_in_world` 分支夹带热情迎合表达（如*“我给你拿靠里那袋吧 / I can bag one for you”*），进一步放大迎合与软化倾向。

## 4. 禁止事项

- **禁止**在无真实 OOC 破戏（`"作为AI / 根据设定"`）的书魂、哲学对话、散文卡带中重新挂载 `ISM` 视角阀。
- 未来若 Cartridge 扩展到真正的零先验架空角色扮演并实测出现高频 OOC 破戏，才可另案立项评估（且需先重写冷峻无迎合对照语料并修正正交优先级）。
