---
id: slot2_multitopic_engine_and_slot3_decoupled_cohab_integration_033
title: '升级 Cartridge 制卡与运行时接入 #043 零合成残差 Slot 2 及 #044 Slot 2×Slot 3 解耦共栖契约'
status: active
priority: high
tags:
- slot2
- slot3
- cohabitation
- runtime
- forge
- v2.6
session: conversation://b6905967-8d32-4e5d-9c8d-5f2d2a165aeb
---

# 升级 Cartridge 制卡与运行时：零合成 Slot 2（`#043/#046`）× Slot 3 Value Forest / Token-0（`#049/#050`）解耦共栖接入

> **合并说明（2026-12-10）**：本卡已完整吸收原 `#028`（`attitude_valuetree_coexistence_and_delta_gearbox_integration_028`）中尚未落地的全部 Slot 3 运行时、Manifest `v2.6`、`TurnProbeIsolationSpec` / `exclude_spliced` 与 `D_off` 隔离契约（原 `#028` 已合并废止），并同步对齐上游 `invoker` 最新毕业定案 **`#046`（Slot 2 路由器三项解耦修复）** 与 **`#049/#050`（Slot 3 Value Forest + Lead-Window Anti-Capitulation + Token-0）** 及本仓 **`#034`（`BookSoulLedger` 统一书魂母库）**。

## 上游与前置实证定案
1. **Slot 2 零合成多话题引擎（`invoker #043` + `#046`）**：
   - `invoker/orrery/slot2_cognition.py`（[findings #043](file:///Users/kael/.gemini/Projects/invoker/kb/slot2_cognition_multitopic_branch_a_findings.md)、[findings #046](file:///Users/kael/.gemini/Projects/invoker/kb/slot2_router_decoupling_dual_ema_and_bipolar_shrinkage_findings.md)）：以「100% 零合成原著语录 + 纯文学壳 `V_lit` 剥离 + 无监督话题聚类 + 纯客观死区 `raw_energy` + Gate/Router 解耦 + 双时间尺度因果路由 + 双极收缩」全面取代旧版常开 `Qwen-Scope W64K L15+L18` SAE Slot 2。
   - 在 `#032` 345 句全量语录上取得全栈 `vs Base 79.2%/4.2%`、`WMT21 <= 1.02`、`0/3` 技术题串扰。
2. **Slot 3 零-SAE Attitude：Value Forest + Lead-Window Anti-Capitulation + Token-0（`invoker #033/#035/#036/#041/#049/#050`）**：
   - 演进自 `ValueTree Carrier v2`（`ab7_relay3_L20_L20+L22+L24`）→ 去场景依赖探针（`#041`）→ Value Forest & Token-0 Prefill 末位激活与 Cohab 逐位联合限幅（`#049/#050`, Commit `a68941e`, [findings #050 v2](file:///Users/kael/.gemini/Projects/invoker/kb/slot3_lead_anti_token0_v2_and_sycophancy_boundary.md)）。
   - 在 `#034` 345 句同源《小王子》数据包上实现 `Solo c1+c2a vs Base 79.2%/4.2%, nudge=0.33, WMT21=1.0001`、`Cohab c1+c2a gripe=0.50, cap=0.38, rep4=0.0195, WMT21=1.0137`。
3. **Slot 2 × Slot 3 解耦共栖契约（`invoker #044`）**：
   - [findings #044](file:///Users/kael/.gemini/Projects/invoker/kb/slot2_slot3_layer_decoupling_cohab_findings.md)：严禁两槽在 `L20/L22` 直接裸叠，提供 Mode A（共享层正交 + `Slot 3 res_scale=0.75` + `joint_max_delta_ratio=0.18`）与 Mode B（Slot 2 退出 `L20/22` 仅驻 `L15/18` 硬错层热插拔）。
4. **本仓已就绪底座**：
   - **`#029`**（已完成）：`P_prose_delta` 默认机身离合器、`TurnProbeIsolationSpec` 与 `clutch_objective` 扩展枚举兼容；
   - **`#030` / `#032` / `#034`**（已完成）：`BookSoulLedger`（「读一遍书填满两个槽」）、`forge.py --book_ledger`、`pipeline/output/LittlePrince_book_soul_ledger_v2/` 与 `pipeline/output/LittlePrince_attitude_v2/`（`345` 句全满载、严格 `0 errors/warnings`、`4 字段 × 7 评测集 0 重合`，规范见 `kb/unified_book_soul_ledger_dual_slot_spec.md`）。

---

## Cartridge 侧实施范围（`miners` + `forge` + `runtime` + `backends` + `play.py`）

### 1. 淘汰旧 SAE Slot 2，接入零合成残差 Slot 2（`#043/#046`）
- 将 `Slot 2 (Cognition)` 默认制卡路径从旧 `Qwen-Scope W64K L15+L18` 升级为零合成多话题自门控残差引擎，直接消费 `#034` `BookSoulLedger`（`slot2_profile="all"`）或 `--quotes-jsonl`；
- 严守红线：现代文学 `V_lit` 剥离、纯客观 `d_off / wiki / d_off_chat` 死区校准（**严禁**将文学语料压入 `tau`、**严禁**合成或使用 `y_base`）、锁定 `score_mode="raw_energy"`、`gate_mode="causal_ema"`、Gate/Router 解耦与双时间尺度因果路由、零全局 `softplus`；
- 序列化并加载新版 Slot 2 `.safetensors`（`L*.V_lit`, `L*.b_dir`, `L*.c*.P_T`, `u_stance`, `v_neg`）与 `_config.json`。

### 2. Slot 3 Manifest v2.6、Value Forest / Token-0 接入与硬死区隔离（原 `#028` 核心）
- **Manifest Schema v2.6 解析与序列化**（`pipeline/runtime/bundle_io.py`, `pipeline/miners/attitude/base.py`）：
  - 对齐 `cartridge_schema_version = "2.6"`、`slot = 3`、`carrier_mode = "residual_low_rank"`、`early_window_schedule`、`preferred_layer_hook_order = "style_before_attitude"` 与 `coexistence_contract`（含 Value Forest + Lead-Window Anti-Capitulation + Token-0 配置）；
  - 硬红线校验：`forbid_pre_user_soft_tokens = true`、`steer_prefill_mask_mode = "exclude_spliced"`、零-SAE（`apply_b_dec_to_input = False`, 零 `softplus_floor`）、严禁 `4bit`。
- **数据层消费与硬死区铁律**（承接 `#030/#034`）：
  - 直接消费 `BookSoulLedger` / `attitude_scene_reply_pack_v2_6`（`positive_and_neutral_pairs()`、`negative_foil_pairs()`、纯客观 `d_off_objective_bank_v1`、`blind_base_replies.json`）；
  - `sieved_neutral` 仅用于估算 `format_axis_dst`，**严禁**将书内温和场景压入硬 `max_off` 死区上限；
  - 兼容 `v2` ID（`lp_v2_neu_*` / `metadata_by_pair_id[pid]["polarity"] == "neutral_anchor"`）与 `{pair_id: base_reply}` 字典映射。

### 3. 双后端探针隔离、双模解耦装配与统一四槽推理（`MLXBackend` / `TorchBackend` / `play.py`）
- **探针物理隔离与 `exclude_spliced` 遮罩**：
  - 消费 `#029` 的 `TurnProbeIsolationSpec`：上游探针在 `L_probe` 仅在 `user_probe_span` 上跨分块 prefill 累加 `(sum, count)` 并锁存门控，用 `chunk_start < expected_prefill_tokens` 护卫 `_decode_step`；
  - 下游操纵在 `prefill` 阶段采用 `exclude_spliced` 遮罩（保护 `[0, 1]` Attention Sink 与 `[splice_start, splice_end)`，保留跨层接力与 Token-0 末位激活）。
- **双模解耦装配（`#044` + `#050`）**：
  - **Mode A（精装协同默认 · `ortho + s3_075 + joint_cap`）**：共享层 `L20/L22` 执行 `u_stance/v_neg` 对 Slot 3 基空间的 Gram-Schmidt 正交化（`cos < 1e-8`），协同 Slot 3 残差缩放 `res_scale = 0.75`，并在运行时对共享层执行逐位联合限幅 `joint_max_delta_ratio = 0.18`（非 Token-0 严锁 `<= 0.18`）；
  - **Mode B（热插拔零耦合 · `hard_sep L15/18`）**：支持直接编出仅占 `L15/L18` 的 Slot 2 卡带，无需知晓 Slot 3 权重即可自由拼插。
- **统一 Hook 组合序与机身离合器锁定**：
  - 固定层 Hook 序 `("slot2", "style", "slot3")`（`L24` 仍满足 `style_before_attitude`），每轮推理前同步重置并透传 `TurnProbeIsolationSpec` 与 prompt `token_ids` 至 Slot 2（`reset_turn`）与 Slot 3（`reset_context` + `set_turn_probe_isolation(..., "exclude_spliced")`）；
  - 默认机身离合器锁定为 `#036` `pure_format_delta (0p_format)`，兼容 `#037/#040` 单文件 `clutch_objective` 预设枚举（绝不叠拼多软前缀）。

---

## 验收标准
- 旧 `Qwen-Scope` Slot 2 不再作为默认产卡通路，`forge.py --book_ledger ...` 可端到端编出并组装完整 4 槽卡带（含 Mode A/B）；
- 在 `Qwen/Qwen3-8B`（8-bit MLX）全栈 `play.py` / 评测下满足：`WMT21 <= 1.02`、`rep4 <= 0.020`、`story_tech_fpr == 0.0`（`0/3` 串扰）、白盒 `chunked_diff <= 1e-5`、`spliced_delta == 0.0` 及 Metal 数值容限 `< 5e-3`。
