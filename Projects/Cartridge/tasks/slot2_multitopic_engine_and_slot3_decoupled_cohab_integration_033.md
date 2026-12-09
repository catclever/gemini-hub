---
id: slot2_multitopic_engine_and_slot3_decoupled_cohab_integration_033
title: '升级 Cartridge 制卡与运行时接入 #043 零合成残差 Slot 2 及 #044 Slot 2×Slot 3 解耦共栖契约'
status: backlog
priority: high
tags:
- slot2
- slot3
- cohabitation
- runtime
- forge
- v2.6
session: null
---

## 背景与上游实证（`invoker #043` + `#044`）
上游 `invoker` 已完成两项关键底层原研与双盲验收（`Qwen/Qwen3-8B` 8-bit MLX + `gemini-4-hydrogen --double-blind-swap`，零合成数据、零评估泄漏）：
1. **`#043` Slot 2 原研替代方案**（`invoker/orrery/slot2_cognition.py` · [findings](file:///Users/kael/.gemini/Projects/invoker/kb/slot2_cognition_multitopic_branch_a_findings.md)）：用「100% 零合成原著语录 + 纯文学壳 `V_lit` 剥离 + 纯话题无监督聚类 + 客观死区 `raw_energy` + `causal_ema` 自门控跨层残差」全面取代旧版常开 `Qwen-Scope W64K L15+L18` SAE Slot 2——`WMT21` 从灾难性的 `1.2186` 降至 **`1.0160`**（干净 14×），彻底消除长故事技术题（Go `pprof`）叙事串扰（`0/3`），且非场景对齐达 `BCD = 0.3889`（首个打破 `nudge` 妥协诱导），头对头双盲净胜旧 SAE（`29.2% W / 25.0% L`）。
2. **`#044` Slot 2 × Slot 3 解耦与联合剂量协变方案**（`invoker/orrery/slot2_slot3_cohab.py` · [findings](file:///Users/kael/.gemini/Projects/invoker/kb/slot2_slot3_layer_decoupling_cohab_findings.md)）：解决两槽同压 `L20/L22` 造成的门控肿胀（`+52.8%`, `rep4=0.0246`）与 `c1c2a` 塌缩，实现四槽全栈同时净胜单挂 Slot 2 与单挂 Slot 3：
   - **正交+联合帽冠军 (`ortho_L15_20_22_dose_low + inv_win_s3_075`)**：**`All=0.4583 / BCD=0.4444`**、`nudge=0.167 (cap=0.500)`、`WMT21=1.0084`、`rep4=0.0173`、双盲三杀裸模 (`70.8%/12.5%`) / 单 Slot 2 (`41.7%/16.7%`) / 单 Slot 3 (`29.2%/25.0%`, BCD `33.3%/16.7%`)；
   - **纯净硬错层主力 (`hard_sep_L15_18_dose_low + inv_win`)**：**`All=0.4167 / BCD=0.4444 / direct=1.000`**、`SNR=44.28×`、`WMT21=1.0075`、`rep4=0.0196`，并把 `c1c2a` 救回 `0.375/0.333`。

## Cartridge 层定向调整范围（`forge` + `miners` + `runtime` + `play.py`）
*(注：原著语录扩量数据供货见 `Cartridge #032`；Slot 3 接入底座契约见 `Cartridge #028`)*

1. **淘汰旧 SAE Slot 2 制卡路径，接入零合成残差 Slot 2（`miners` + `forge.py` + `config.yaml`）**：
   - 将 `Slot 2 (Cognition)` 默认从旧 `Qwen-Scope W64K L15+L18` 升级为零合成多话题自门控残差路线（与 `--quotes-jsonl` 兼容：`positive / negative / neutral_anchor` + 现代文学 `V_lit` 剥离 + 纯客观 `d_off / wiki / d_off_chat` 死区校准，**严禁**将文学语料压入 `tau` 校准、**严禁**合成/使用 `y_base`）；
   - 序列化并加载新版 `.safetensors`（`L*.V_lit`, `L*.b_dir`, `L*.c*.P_T`, `u_stance`, `v_neg`）与 `_config.json`（锁定 `score_mode="raw_energy"`, `gate_mode="causal_ema"`, `ema_warmup_tokens=4`, 零全局 `softplus`）。
2. **装卡器与运行时双模解耦装配（对齐 `#044` + 协同 `#028`）**：
   - **Mode A（精装协同默认 · `ortho + s3_075 + joint_cap`）**：同卡装入 Slot 2（`L15/20/22 dose_low: 0.10/0.12/0.12`）与 Slot 3（`L20/22/24`）时，在卡带融合/装卡期对齐共享层 `L20/L22` 执行 `u_stance/v_neg` 对 Slot 3 基空间的 Gram-Schmidt 正交化（`cos < 1e-8`，保留率 `~73%`），将协同 Slot 3 残差缩放 `res_scale = 0.75`，并在运行时对共享层加挂 `joint_max_delta_ratio = 0.18` 联合 L2 范数上限；
   - **Mode B（热插拔零耦合模式 · `hard_sep L15/18`）**：支持直接编出只占 `L15/L18`（`0.09/0.11`）的 Slot 2 卡带，无需知晓 Slot 3 权重即可与任意 Slot 3 卡带自由拼插。
3. **统一四槽推理管线与状态生命周期（`pipeline/runtime/` + `play.py`）**：
   - 按固定序 `("slot2", "style", "slot3")` 组合层 Hook，严格保持 `exclude_spliced` 与 `skip_prefix_positions=2`；
   - 每轮推理前同步重置并传递 `TurnProbeIsolationSpec` 与 prompt `token_ids` 至 Slot 2（`reset_turn`）与 Slot 3（`reset_context` + `set_turn_probe_isolation(..., "exclude_spliced")`）；
   - 保持默认机身离合器为 `#036 pure_format_delta (0p_format)`。

## 验收标准
- 旧 `Qwen-Scope` Slot 2 不再作为默认产卡通路，`forge.py` 可端到端编出并组装完整 4 槽卡带（含 `#044` 模式 A/B 与 `#032` `--quotes-jsonl` 兼容）；
- 在 `Qwen/Qwen3-8B` (8-bit MLX) 全栈 `play.py` / 评测下满足：`WMT21 <= 1.02`、`rep4 <= 0.020`、`story_tech_fpr == 0.0`（`0/3` 串扰）、白盒 `chunked_diff <= 1e-5` 与 `spliced_delta == 0.0`。

> **[#034 移交产物与双槽统一接口]**：已实现 `BookSoulLedger`（「读一遍书填满两个槽」）及 `forge.py --book_ledger` 集成，默认以 `slot2_profile="all"` 对齐 `invoker #046` 路由器修复 SOTA，并产出 `pipeline/output/LittlePrince_book_soul_ledger_v2/`（`slot2/` 已实测通过 `invoker` `load_slot2_calibration_corpus`、`slot3/` 与 `LittlePrince_attitude_v2/` 含 `345` 条全满载 `base_reply`）。详见 `kb/unified_book_soul_ledger_dual_slot_spec.md`。
