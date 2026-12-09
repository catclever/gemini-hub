---
id: attitude_valuetree_coexistence_and_delta_gearbox_integration_028
title: 接入 Slot 3 零-SAE Attitude (ValueTree v2) 共存契约、v2.6 清单与 Gearbox 纯格式差值离合器 (P_prose_delta)
status: backlog
priority: high
tags:
- v2.6
- attitude
- gearbox
- value_tree
- coexistence
- runtime
- manifest
session: null
---

# Cartridge v2.6：接入 Slot 3 零-SAE Attitude (ValueTree Carrier v2) 共存契约与 v2.6 清单

> **范围拆分说明（2026-12-06）**：原 `#028` 中“机身侧 `P_prose_delta` 纯格式差值离合器引入 + `TurnProbeIsolationSpec` 契约计算与零 `self_attn` 快路径”已拆出至 **`#029`（`gearbox_v2_delta_clutch_and_probe_isolation_029`）** 先行落地。本卡收敛为专职承接 **Slot 3 零-SAE `Attitude (ValueTree Carrier v2)`** 运行时接入、Manifest `v2.6` 序列化、探针端物理隔离消费与下游 `exclude_spliced` 遮罩。

## 上游实证定案（`invoker` `#033` / `#035` / `#036`）
上游 `invoker` 已完成第 3 槽 `ValueTree Carrier v2` 与机身拼接载体共存机理攻关与双盲验收（详见 `invoker` 知识库 `soft_token_attitude_coexistence_findings.md`）：
- `ab7_relay3_L20_L20+L22+L24 + isolated_delta_gb`（`style_before_attitude`）：`Oracle Align = 0.70`，`Capitulation = 0.20`，`Coherence = 1.80`，对裸模胜平负 `80% W / 20% T / 0% L`，双盲对决综合胜率 `70%`。

## 前置依赖
- `Cartridge #029`（`P_prose_delta` 机身资产 + `TurnProbeIsolationSpec` 统一输出）
- `Cartridge #023`（或上游导出的 Slot 3 `ValueTree` 资产规范）

## Cartridge 侧实施要点
1. **Manifest Schema v2.6 解析与序列化（`pipeline/runtime/bundle_io.py`, `pipeline/miners/attitude/base.py`）**：
   - 对齐 `invoker/vault/sightings/soft_token_coexistence_final/cartridge_v2_6_attitude_manifest.json`（`cartridge_schema_version = "2.6"`, `slot = 3`, `format = "cartridge_v2_5_multilayer_value_tree_v1"`, `carrier_mode = "residual_low_rank"`, `early_window_schedule`, `preferred_layer_hook_order = "style_before_attitude"`, `coexistence_contract`）。
   - 硬红线校验：`forbid_pre_user_soft_tokens = true`、`steer_prefill_mask_mode = "exclude_spliced"`、零-SAE（`apply_b_dec_to_input = False`, 零 `softplus_floor`）。
2. **双后端探针隔离消费与 `exclude_spliced` 遮罩（`MLXBackend` / `TorchBackend` / `play.py`）**：
   - 消费 `#029` 提供的 `TurnProbeIsolationSpec`：上游探针在 `L_probe` 仅在 `user_probe_span` 上跨分块 prefill 累加 `(sum, count)` 并锁存门控，用 `chunk_start < expected_prefill_tokens` 精准护卫 `_decode_step`；
   - 下游操纵在 `prefill` 阶段采用 `exclude_spliced` 遮罩（保护 `[0, 1]` Attention Sink 与 `[splice_start, splice_end)` 不被改写，保留跨层接力）；
   - 同层共栖（如 `L24` Style 与 Attitude）严格按 `preferred_layer_hook_order` 执行。
3. **全栈回归验证**：
   - 验证 `P_prose_delta` × `Concepts v2` × `L24 Style` × `Slot 3 ValueTree` 全栈共存推理与 `< 1e-5` 分块等价 / `< 5e-3` Metal 容限。

---
## 来自 `#030` 实测移交契约（2026-12-07）
1. **直接消费 `#030` 数据包**：`attitude/scene_reply_pairs.jsonl`（`format="attitude_scene_reply_pack_v2_6"`）通过 `pack.positive_and_neutral_pairs()` 喂给 `ValueTree` Stage-A 聚类，通过 `pack.negative_foil_pairs()` 喂给 `#035 Carrier v2` `-V_suppress` 负池，通过 `d_off_objective_bank_v1` 喂给硬死区。
2. **硬死区纯客观隔离铁律（`#030` 实证发现）**：`compile_multilayer_value_tree_bank` 中 `sieved_neutral` 仅用于估算 `format_axis_dst`，**切勿将书内温和世界观场景压入硬 `max_off` 联合死区上限**（《小王子》实测：压入后 `short_circuit=0.864, mean_eff_gate=0.019`；仅用纯客观 `D_off` 后 `short_circuit=0.000, mean_eff_gate=0.546`, `tech_fpr=0.000`, `casual_fpr=0.000`）。
3. **原著反面靶子与全栈共存收益**：叠加 17 条《小王子》原著 `negative` 靶子至 `-V_suppress` 将 `WMT21` 漂移减半（`1.0796 -> 1.0385`）且对基线立场胜率提升 3×；同时单挂文学译著偶发轻度翻译腔/视角偏移，务必在本卡合入 `Gearbox P_prose_delta` + `TurnProbeIsolationSpec` 共存验证（参考 `invoker #036`）。

## 补充同步（来自 `invoker` `#037` 实证定案）
- 上游 `invoker` `#037`（`kb/gearbox_embodied_deictic_delta_findings.md`）完成了 `pure_embodied_delta`（去客服顾问壳 + 在场第一人称主体锚定纯差值离合器）三方双盲终审（`#036 delta_v2` vs `#037 embodied_delta v2/v3`）：
  1. **默认机身离合器锁定**：`qwen3_8b_gearbox_v2_delta.safetensors`（`#036` `clutch_objective="pure_format_delta"`）继续作为 **Cartridge v2.6 默认全栈离合器**，以保住 `Slot 3 ValueTree ab7` 的最高立场保真（`Oracle Align = 0.70`, `Coh = 1.80`, `80% W / 0% L` vs Base），避免 Layer-0 日常起手动作先验弱化极强冲突下的前导决策窗。
  2. **可选具身离合器资产兼容**：`pipeline/runtime/gearbox.py` 需兼容 `clutch_objective = "pure_embodied_delta"` 元数据字段（仍为单一 `CANONICAL_GEARBOX_CLUTCH_NAME = "P_prose"` 与 `GEARBOX_CLUTCH_FORMAT_ID = "gearbox_v2_clutch"`，零多档位破坏），支持在无显式第一人称提示的日常角色扮演会话中按配置切换至 `/Users/kael/workbench/magician/vault/sightings/gearbox/qwen3_8b_gearbox_v2_embodied_delta_v3.safetensors`（四门禁 `1.00/1.00/1.00/1.0000`、隐式第一人称锚定 `87.5%`、零微笑套话、客观科普零误染“我”）。

4. **上游联动（去场景依赖探针升级）**：针对日常短句/无场景直问门控衰减（`0.55 -> 0.18~0.28`），已在 `invoker` 立项 `scene_invariant_attitude_probe_and_drift_self_gate_041`（输入端消语体壳 `scene_shell_axis_src` + 基座端水滑坡自检门控），若 `#041` 先行定型则在本卡一并合入。

## 补充同步（来自 `invoker` `#040` 开箱人称预设库）
- 上游 `invoker` `#040`（`kb/gearbox_person_clutch_preset_pack_findings.md`）已打包 5 个严格遵循单一 `gearbox_v2_clutch` (`P_prose`) 契约的开箱预设文件至 `/Users/kael/workbench/magician/vault/sightings/gearbox/presets/`（总清单 `presets_manifest.json` 含 SHA-256 与单离合 `cartridge_config_snippet`）：
  - `qwen3_8b_clutch_0p_format.safetensors`（`production_default`：全栈 `ValueTree ab7` 唯一默认推荐，`0.70` Align / `1.80` Coh）；
  - `qwen3_8b_clutch_1p_embodied.safetensors`（`production_ready`：无提示第一人称在场情景扮演，`93.8%` 锚定 / `0%` 微笑套话 / `1.00` 四门禁）；
  - `qwen3_8b_clutch_3p_narrator.safetensors`（`production_ready`：第三人称白描叙事`“他/她”`，`100%` 锚定 / `0%` 一二人称侵入 / `74.7%` 零差值 / `1.00` 四门禁）；
  - `qwen3_8b_clutch_2p_direct.safetensors`（`production_ready`：平权第二人称直述`“你”`，`100%` 锚定 / 隐式 `60%→100%` / `74.1%` 零差值 / `1.00` 四门禁）；
  - `qwen3_8b_clutch_1p_dialogue.safetensors`（`experimental_everyday_only`：仅限日常短对话，严禁与 `ValueTree ab7` 叠用）。
- `pipeline/runtime/gearbox.py` 兼容 `clutch_objective` 扩展枚举值（`pure_format_delta`, `pure_embodied_delta`, `pure_1p_dialogue_delta`, `pure_3p_narrator_delta`, `pure_2p_direct_delta`）即可按需单文件静态选用任意预设，绝不引入多档位运行时叠拼。

## 补充同步（来自 `invoker` `#043` / `#044` 最新定案 · 2026-12-09）
- 上游 `invoker #044`（`kb/slot2_slot3_layer_decoupling_cohab_findings.md`）已完成新 Slot 2（零合成多话题自门控残差）与本卡 Slot 3（`ValueTree v2`）的四槽全栈合居解耦验证，`play.py` 集成时须与新卡 **`slot2_multitopic_engine_and_slot3_decoupled_cohab_integration_033`** 协同落地：
  1. **严禁直接同层裸叠**：Slot 2 (`L15/20/22`) 与 Slot 3 (`L20/22/24`) 若共用 `L20/L22`，必须走 `#044` Mode A（共享层正交 + `Slot 3 res_scale=0.75` + `joint_max_delta_ratio=0.18`）或走 Mode B（Slot 2 退出 `L20/22`，仅跑 `L15/18`）。
  2. **Layer Hook 组合序**：统一保持 **`("slot2", "style", "slot3")`**（其中 `style` 在 `L24` 仍位于同层 `slot3 L24` 之前，不违背既有 `style_before_attitude`）。
  3. **Slot 3 `Tap B` 合居警示**：`#044` 实测 `c1c2ab_cohab`（启用 `Tap B`）在合居下虽保住 `scene=0.667 / nudge=0.167`，但平均门控升至 `0.590` 会压垮 `casual_gripe`（`0.000`）；全栈合居优先选用 **`invariance_winner (c2a_tapa_bal)`**（综合最优 `All=0.458 / BCD=0.444`）或 **`c1c2a_cohab`**（最优方差与 `WMT21`）。

> **[#034 移交产物与接入提示]**：统一母库及 Slot 3 v2 扩量包已生成并过严苛质检（`345` 条全满载、`0 errors/warnings`、`4 字段 × 7 评测集 0 重合`），位于 `pipeline/output/LittlePrince_book_soul_ledger_v2/` 与 `pipeline/output/LittlePrince_attitude_v2/`（含 `invoker_inputs/blind_base_replies.json`）。详见 `kb/unified_book_soul_ledger_dual_slot_spec.md` 第 4 节关于 `invoker` 侧 `lp_v2_neu_*` 前缀识别与 `{pair_id: base_reply}` 字典映射兼容的两项实测说明。
