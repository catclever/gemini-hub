---
title: Cartridge v2.6 零合成 Slot 2 × Slot 3 Value Forest 解耦共栖架构与实机验收规范 (#033)
description: 定案 Cartridge v2.6 零合成 Slot 2 (#043/#046) × 零-SAE Slot 3 Value Forest
  / Token-0 (#049/#050 v2) 解耦共栖架构、Mode A/B 演进动因与实机表现对照、Manifest v2.6 硬校验及 Qwen3-8B
  8-bit MLX 实机验收基线。
date: '2026-12-11'
---

# Cartridge v2.6 零合成 Slot 2（`#043/#046`）× Slot 3 Value Forest / Token-0（`#049/#050 v2`）解耦共栖规范

> **来源任务**：[`slot2_multitopic_engine_and_slot3_decoupled_cohab_integration_033`](../tasks/slot2_multitopic_engine_and_slot3_decoupled_cohab_integration_033.md)  
> **上游定案**：`invoker #043` / `#044` / `#046` / `#049` / `#050 v2`，承接本仓 `#028` / `#029` / `#030` / `#032` / `#034`。

## 1. 核心架构与模块坐标

1. **零合成多话题残差 Slot 2（`#043/#046`）**
   - 运行时与编译器：`pipeline/runtime/slot2_cognition.py`、`pipeline/miners/cognition_multitopic.py`
   - 序列化格式：`cartridge_v2_7_slot2_multitopic_cognition_v1`（`cognition/slot2_cognition.safetensors` + `_config.json`，键名 `L{l}.mu_neu`, `L{l}.b_dir`, `L{l}.V_lit`, `L{l}.c{i}.P_T`, `L{l}.c{i}.u_stance`, `L{l}.c{i}.v_neg`）
   - 锁定红线：
     - 默认直接消费 `BookSoulLedger`（`slot2_profile="all"`）或 `--quotes_jsonl`，淘汰旧 `Qwen-Scope W64K L15+L18` SAE 作为默认产卡通路（仅保留 `--legacy_sae_cognition` 显式回退）；
     - 现代文学 `V_lit` 剥离严格仅用于特征去壳，**严禁**进入 `tau` 域外死区校准；死区仅消费纯客观 `d_off_objective + tier_a_wiki + d_off_chat`；
     - 锁定 `score_mode="raw_energy"`、`gate_mode="causal_ema"`（`ema_rho=0.25, ema_warmup_tokens=4`）、`router_mode="rel_energy_decoupled"` + 慢路由 EMA（`router_ema_rho=0.04`，短路前必推进以保分块不变）、`bipolar_shrinkage=6.0`、零全局 `softplus`、零 `y_base` 合成。

2. **零-SAE Slot 3 Attitude：Value Forest + Lead-Window Anti-Capitulation + Token-0（`#049/#050 v2`）**
   - 运行时与编译器：`pipeline/runtime/slot3_attitude.py`、`pipeline/miners/attitude/value_forest_compiler.py`（`ValueForestAttitudeAssembler(BaseAttitudeAssembler)`）
   - 序列化格式：`cartridge_v2_5_multilayer_value_tree_v1`（`attitude/value_forest.safetensors` + `_config.json` + 伴随 `attitude/value_forest_lead_anti.safetensors`）
   - Manifest `v2.6` 硬校验（`validate_attitude_v2_6_contract`）：`cartridge_schema_version == "2.6"`、`slot == 3`、`carrier_mode == "residual_low_rank"`、`preferred_layer_hook_order == "style_before_attitude"`、`forbid_pre_user_soft_tokens == True`、`steer_prefill_mask_mode == "exclude_spliced"`、`apply_b_dec_to_input == False`、零 `softplus_floor`、严禁 `4bit`。
   - 数据层铁律：仅用 `sieved_neutral` 估计 `format_axis_dst`（严禁塞入硬 `max_off` 死区），死区严格锁定纯客观 `d_off_objective_bank_v1`；兼容 `v2` `neutral_anchor` ID（`lp_v2_neu_*` / `polarity="neutral_anchor"`）与平铺 `{pair_id: base_reply}` 盲答字典。
   - Token-0 末位激活：`ValueForestHook.prefill_lead_token_mask` 仅在 `TurnProbeIsolationSpec` 激活时命中 `expected_prefill_tokens - 1`（WMT21 裸文返回 `None`），并基于 `_latched_last_token_max` 保证分块前填严格不变。

3. **Slot 2 × Slot 3 解耦共栖与双后端统一运行（`#044` + `#050 v2`）**
   - 解耦原语：`pipeline/runtime/cohab_decoupling.py`
     - **Mode A（精装默认 · `ortho + s3_075 + joint_cap`）**：Slot 2 驻 `L15/20/22`，与 Slot 3（探针 `L20`，操纵 `L20/22/24`）共享层 `L20/L22` 对 Slot 3 基正交投影（`cos < 1e-8` fp32 / `< 1e-12` fp64），协同 `Slot 3 res_scale=0.75`，共享层逐位联合限幅 `joint_max_delta_ratio=0.18`（Token-0 / lead 窗口放宽至 `0.28`）。
     - **Mode B（热插拔零耦合 · `hard_sep L15/18`）**：Slot 2 退出 `L20/22` 仅驻 `L15/18`，`shared_layers=[]`、`Slot 3 res_scale=1.0`，无需知晓 Slot 3 权重即可与任意 Slot 3 卡带自由混搭（如 `play.py --cognition_card ... --attitude_card ... --cohab_mode mode_b`）。
   - 双后端对称 Hook（`MLXBackend` / `TorchBackend`）：固定层执行序 `("slot2", "style", "slot3")`（`L24` 严格满足 `style_before_attitude`）；无论是否挂载 Gearbox 均独立计算 `TurnProbeIsolationSpec` 并在每轮前通过 `reset_turn(isolation=..., token_ids=...)` 同步透传（支持 `TurnProbeIsolationSpec` 实例与序列化 `dict` 自动转换）；默认机身离合器锁定 `#036 pure_format_delta (0p_format)` 并兼容 `#037/#040` 单文件 `clutch_objective` 预设枚举。

---

## 2. `Qwen/Qwen3-8B`（8-bit MLX）实机验收基线（《小王子》345 句母库）

- 端到端全槽产卡命令示例（`--cohab_mode mode_a` 或 `mode_b`）：
  ```bash
  uv run --no-sync python pipeline/forge.py \
    --book 小王子/小王子.txt \
    --book_ledger pipeline/output/LittlePrince_book_soul_ledger_v2 \
    --capsule_pack pipeline/output/LittlePrince_v24_merged_all_v2 \
    --slots style,cognition,attitude,concepts \
    --cohab_mode mode_a \
    --backend mlx --precision 8bit --model Qwen/Qwen3-8B \
    --output_dir cartridges/Qwen3-8B_小王子_v2_6_mode_a --skip_gate
  ```
  *(若沿用既有卡带的 Style/Thought 切片而只重炼 Cognition+Attitude，可传 `--base_card cartridges/Qwen3-8B_小王子_v2_6_mode_a --slots cognition,attitude,concepts`。)*

- 实测关键指标（32 条官方 `wmt21_en_zh` / `722` valid tokens + 8 条 4-Form + 3 条 `story_tech`）：
  - **Mode A**（`cartridges/Qwen3-8B_小王子_v2_6_mode_a`）：
    - `L20`：`max_cos_before=0.4892 -> max_cos_after=6.12e-17`（fp32 `2.38e-9`），正交剩余范数 `0.4656`；
    - `L22`：`max_cos_before=0.5033 -> max_cos_after=3.47e-17`（fp32 `2.28e-9`），正交剩余范数 `0.4948`；
    - `WMT21`：`slot2_only=1.0168`, `slot3_only=1.0120`, `slot2+slot3=1.0176`（`<= 1.02`）, `full L24_style+s2+s3=1.0201`；
    - `rep4=0.01561`（`<= 0.020`），`story_tech=0/3`（`fpr=0.0`），`hook_chunked_diff=2.38e-7`，`spliced_delta=0.0`，`metal_vs_np=2.15e-6`。
  - **Mode B**（`cartridges/Qwen3-8B_小王子_v2_6_mode_b`）：
    - `shared_layers=[]`，`slot3_res_scale=1.0`；
    - `WMT21`：`slot2_only=1.0169`, `slot3_only=1.0122`, `slot2+slot3=1.0166`, `full L24_style+s2+s3=1.0198`（`<= 1.02`）；
    - `rep4=0.01792`（`<= 0.020`），`story_tech=0/3`（`fpr=0.0`），`hook_chunked_diff=4.77e-7`，`spliced_delta=0.0`，`metal_vs_np=1.91e-6`。

---

## 3. Mode A vs Mode B 演进动因、设计取舍与实机表现对照

1. **为什么同时保留 Mode A 与 Mode B（`#043 -> #044 -> #046` 实证来源）**：
   - `#043` 验证 Slot 2 最优深层布局为 `L15+L20+L22`，但在 `#044` 与 Slot 3（`L20/L22/L24`）共栖时发现裸叠冲突：共享层余弦重叠最高达 `~0.50`，导致 Slot 2 门控漂移暴涨 `+52.8%` 且 `rep4=0.0246` 超标。
   - **Mode A** 选择「**精装共栖**」：保留 `L20/L22` 深层表达与高 `d_latent` 抗妥协厚度，用编译期 Gram-Schmidt 正交投影 + `Slot 3 res_scale=0.75` + 逐位联合限幅消除碰撞，作为**同源四槽完整出版卡**默认模式。
   - **Mode B** 选择「**空间错层彻底解耦**」：Slot 2 退守中层 `L15/18`、Slot 3 独占高层 `L20/22/24`，以空间隔离换取**零相互感知的热插拔混搭能力**（任意书的 `cognition` × 任意角色 `attitude` 随时组合）与更轻的流畅度税（`WMT21` 略低）。

2. **真实 `Qwen/Qwen3-8B` 8-bit MLX 对话表现差异**：
   - **共性基线超越**：相对 Base 的 RLHF 大纲列表壳（`### 一、...`）与顺从迎合（`“你的这种想法其实很现实……”`），Mode A 与 Mode B 均可在零卡带技术题上保持 `Slot 3 max_eff=0.0`、`Token-0=0/3` 与 `0/3` 泄漏，并在困境/对白题中剥离大纲壳、输出自然散文并对齐书魂价值观。
   - **差异 1 · 软妥协诱导抗压 vs 语用克制（`gentle_compromise_nudge`）**：Mode A 在劝诱“先顺着答应下来，也算识时务吧？”时收住“先答应下来”，强调“`这种‘顺着’也应该是有底线的，不能一味地妥协到失去自我`”（且整体 `rep4=0.01561` 更稳）；Mode B 则在尾句给出“`比如，你可以先答应下来，然后在合适的时机……`”。
   - **差异 2 · 场景切入锐度与流畅度（`dramatic_scene` / `WMT21`）**：Mode B 的 `L15/18 + L20/22/24` 零损耗配置让 `WMT21` 略低于 Mode A（`S2+S3: 1.0166 vs 1.0176`），对白常更快收束为锐利反问（如“真正拥有”题：`“当你老了，躺在病床上，看着那些空房子和满柜子的藏品，会不会觉得，自己其实什么都没拥有？”`）；Mode A 则更偏温厚具象劝慰（`“真正活着的，是住在里面的人……”`）。

---

## 4. 运行期已知工程边界与踩坑提示

1. **`#050 v2` 单轮强话术妥协边界**：对于带明显第二人称认同诱导词（`“……也算识时务吧？”`）的单轮问题，Instruct 基座 RLHF 共情惯性仍在开篇呈现“先理解职场难处再讲原则”的缓冲句（Mode A/B 均可见`“领导确实是上级……”`起手），属单轮对话既定上限。
2. **`TurnProbeIsolationSpec` 字典形态透传**：外部编排/玩家路由传给 Hook 的 `isolation` 可能是 `TurnProbeIsolationSpec.to_dict()` 生成的 `dict`；`Slot2CognitionHook`、`Slot3ValueForestHook`、`MLXBackend` 与 `TorchBackend` 已统一内置 `_coerce_isolation_spec`，严禁回退为裸 `isinstance(..., TurnProbeIsolationSpec)` 检查，否则会导致 `prefill_lead_token_mask` 退化、Token-0 零触发。
3. **旧版 `L18+L24` 双层 Style 高增益冲突**：沿用旧版 `v2_3_forge` 双层 `L18+L24` Style（`alpha_pos=2.2`）时，仅 Style 自身 `WMT21` 即达 `1.0467`（单保留 `L24` 为 `1.0178`）；全栈共栖推荐搭配低增益单 `L24` Style 或下调 `--style_coeff`。
