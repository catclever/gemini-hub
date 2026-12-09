---
id: soft_prompt_attitude_coexistence_discussion_024
title: 【待讨论】软提示（Gearbox 软前缀 / 软 token）与 Attitude 认知树共存：Cartridge 侧消费与播放契约
status: completed
priority: high
tags:
- gearbox
- soft_token
- attitude
- coexistence
- discussion
session: conversation://e97e3874-18f5-4ecc-8092-8af4983ece71
---

## 状态
待讨论（具体方案在 Cartridge 对话中展开；上游机理研究对应 invoker 任务 `soft_token_attitude_coexistence_036`，本卡为 Cartridge 侧对应项）。

## 上游实证事实（invoker #034 / #035）
1. **协同面**：`Gearbox P_prose`（Layer-0 Turn-Local 16-token 脱壳软前缀）+ `L24 Style` 能剥离基座 RLHF 助手壳、修复旁观护短视角错位；在 #033 上让 ValueTree 真实语义对齐率 0.30→0.50（+66.7%），连贯度升至 1.90–2.00。
2. **干扰面（遥测实锤）**：`+Full_Stack` 下，Attitude 探针在 prefill 对整段序列（含 16 个高范数软前缀 token）求因果均值并锁存，导致门控被稀释：
   - L22 探针 `ab5`：mean_eff_gate 0.489→0.076（6.4×），短路率 0.101→0.484
   - L18 探针 `ab6`：0.449→0.012（37.4×），短路率 →0.875
   - L20 探针 `ab7`：0.512→0.066（7.8×），全栈对齐率由单挂 0.70 回落 0.50
   - 同期 `max_eff_gate` 仍 0.855–0.892，说明拼接前的纯净用户 token 读数完好。
3. 其它共存要素：L24 同层 `Style` 钩子顺序（`attitude_before_style` / `style_before_attitude`）、`Concepts v2` 明文胶囊、`_decode_step` 前导决策窗计数（按真实 token 步，不受 steer 层数影响）。

## 待讨论议题（Cartridge 侧）
1. **探针隔离契约**：Cartridge 播放器如何向 Attitude 钩子声明软前缀/胶囊拼接区间（`probe_exclude_span` / `probe_max_prefill_pos` 一类接口），使探针只对纯用户原文求均值并锁存。
2. **前置型软 token**（插在用户原文之前，如 System/Persona soft prompt）：因果注意力会整体平移用户原文隐藏态，是否需要 `bg_mean` 动态校正、离线带前缀重标定死区、或双通道读出。
3. **多载体并发**：Gearbox 软前缀 + Concepts 明文胶囊 + 未来新软 token 机制的统一调度协议（钩子顺序、步数计数、层占用声明）。
4. **Cartridge manifest 契约**：如何在 `.safetensors`/`_config.json`/manifest 声明各槽位的拼接区间、层占用与相互顺序；与 #017 Gearbox 单离合、#019 四槽 v2.3 协议、#020 统一制卡管线对齐。
5. **验收口径**：全栈共栖下 `casual/tech FPR=0`、`WMT21≤1.01`、`Coherence≥1.90`，并力争 `+Full_Stack` 继承甚至超越单挂语义对齐 0.70（以 `orrery.attitude_judge` gemini 双轨盲评为准）。

## 关联
- invoker：`soft_token_attitude_coexistence_036`（机理与探针隔离实现）、KB `value_tree_carrier_v2_anti_capitulation_findings.md`、`gearbox_v2_single_structure_clutch_contract.md`
- Cartridge：`gearbox_v2_ephemeral_clutch_integration_017`、`simplify_gearbox_single_clutch_remove_gear_switch_021`、`four_slot_v2_3_and_chassis_afterglow_integration_019`、`unified_v2_3_card_forge_pipeline_020`

## 【作废】已误建在本项目
用户确认软提示共存任务应放在 **invoker** 项目，已由 invoker `soft_token_attitude_coexistence_036` 承接（已补充本卡全部议题）。本卡不再使用，标记 completed 仅为从活跃看板移除。
