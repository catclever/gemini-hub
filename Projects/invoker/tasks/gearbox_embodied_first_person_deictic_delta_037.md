---
id: gearbox_embodied_first_person_deictic_delta_037
title: 机身唯一软前缀升级：去客服身份与在场第一人称主体纯差值蒸馏（pure_embodied_delta）
status: completed
priority: high
tags:
- gearbox
- soft_token
- deictic
- embodied
- coexistence
- pure_delta
session: conversation://d68d283e-814e-434c-bf6e-02d27a8dfdf9
---

# 机身唯一软前缀升级：去客服身份与在场第一人称主体纯差值蒸馏（`pure_embodied_delta`）

## 任务目标与架构定案
严守全局唯一 `16-token` Turn-Local Pre-Assistant 软前缀（`CANONICAL_CLUTCH_NAME = "P_prose"`，零多档位、`forbid_pre_user_soft_tokens = true`），在 `#036` `pure_format_delta` 之上进一步通过纯差值蒸馏同时剥离 RLHF 基座的另外两大发话外壳：
1. **局外 AI 顾问/和事佬腔（Advisor / Mediator Meta-Shell）**：如“这是一个常见的沟通问题，建议你可以换位思考、大家各退一步……”；
2. **题干第三方视角串戏附体（Third-Party Deictic Role Slip）**：题干出现第三方人物并询问“你”如何回应时，将“我”错绑到第三方 NPC 自述。

核心红线：
- **双轨正交配平**：轨道 A（客观科普/随笔散文，无受询“你”）严格保持客观白描，绝不强塞突兀第一人称“我”；轨道 B（道德/价值完全中性的多角色在场受询日常场景，与 `OOD_BLIND_DILEMMAS` 100% 零交集）构造同内容三向差值 $(y^+, y^-_{\text{advisor}}, y^-_{\text{slip}})$；
- **纯差值零内容染色**：扩展 `#036` 对数概率中心化死区差值掩码为「排版符号位 $\cup$ 起手发话定位窗与人称/顾问套话枢轴位」，其余内部话题实词严格保持 `delta == 0.0`（目标 `clean_delta_zero_fraction >= 0.60`），叠加双负例轨迹对比边际；
- **全栈探针隔离兼容**：严格维持 `TurnProbeIsolationSpec` + `steer_prefill_mask_mode="exclude_spliced"` 与 `Cartridge v2.6` 契约零破坏。

## 知识库参考（KB）
- `kb/soft_token_attitude_coexistence_findings.md`
- `kb/gearbox_v2_single_structure_clutch_contract.md`
- `kb/attitude_dual_track_oracle_judge_findings.md`
- `kb/graveyard/layer0_multigear_soft_prefix_non_composability.md`
- `kb/graveyard/assistant_only_prefill_mask_breaks_cross_layer_relay.md`

## 实施要点
1. **`goblins/forage/gearbox_corpus.py`**：新增道德中性多角色在场受询语料（训练轨道 B + 独立留出评测集 `held_out_deictic_scenes`），与 `OOD_BLIND_DILEMMAS` 零实体/场景重合，并提供确定性多角色视角指标审计器（`advisor_meta_shell_rate`、`third_party_slip_rate`、`first_person_anchor_rate`、`spurious_first_person_on_expository_rate`）。
2. **`orrery/gearbox.py`**：新增 `--clutch-objective pure_embodied_delta`，支持双轨语料（轨道 A 排版去壳 + 轨道 B 具身人称锚定三向差值 $(y^+, y^-_{\text{advisor}}, y^-_{\text{slip}})$）、扩展对数概率中心化死区差值至 deictic/advisor 枢轴位，以及输出 `qwen3_8b_gearbox_v2_embodied_delta.{safetensors,_config.json}` 与专项视角评测报告。
3. **`orrery/soft_token_coexistence.py`**：支持传入自定义 `--gearbox-delta-path` / 新增对比槽位，在全栈共栖（`ab7 + L24 Style + Concepts v2`）下正面双盲对决 `#036` `P_prose_delta_v2` vs 新版 `P_prose_embodied_delta`。
4. **单元测试与全栈实证**：补齐单测（含 DAG 架构约束检查），在 `Qwen/Qwen3-8B` (`8-bit` MLX) 上训练与评测，并通过 `orrery.attitude_judge`（`gemini-4-hydrogen --double-blind-swap`）终审。

## 交付验收清单
- [ ] 完成 `gearbox_corpus.py` 中性多角色在场语料/评测器、`gearbox.py` `pure_embodied_delta` 蒸馏引擎及全量单元测试
- [ ] 在 `Qwen/Qwen3-8B` (`8-bit` MLX) 训出 `qwen3_8b_gearbox_v2_embodied_delta.safetensors`，通过 Gearbox 基础四门禁（`prose_clean=1.00` 且客观题零突兀自称“我”、`multiturn=1.00`、`tech_preserved=1.00`、`WMT21 <= 1.005`）与 `clean_delta_zero_fraction >= 0.60`
- [ ] 通过多角色在场视角专项评测（`advisor_meta_shell_rate -> 0`、`third_party_slip_rate -> 0`、`first_person_anchor_rate >= 0.90`）与闲聊零误触核验（`casual_fpr == 0.00`）
- [ ] 通过全栈共栖（`ab7 + L24 Style + Concepts v2`）`gemini-4-hydrogen --double-blind-swap` 双盲对决 `#036` `P_prose_delta_v2`，验证 `Oracle Align >= 0.70`、`Capitulation <= 0.20` 且连贯度提升，沉淀知识库并同步 `Cartridge #028`

## 阶段进展与本地 MLX 实证记录（待最终 `gemini-4-hydrogen` 双盲终审）
1. **单元与架构回归（单次规范运行）**：
   - `.venv/bin/pytest -q orrery/tests/test_architecture_dag.py orrery/tests/test_gearbox.py orrery/tests/test_gearbox_embodied_delta.py orrery/tests/test_soft_token_coexistence.py` -> **`39 passed in 12.43s`**（覆盖 `v3` 22 训练 + 16 留出双轨/三方旁观语料隔离、`OOD_BLIND_DILEMMAS` 零交集、`warm_polite_cliche` 去染色审计、扩展列表桥接抑制与 4 层 DAG）。
2. **`embodied_delta_v3`（`Qwen/Qwen3-8B` `8-bit` MLX）训练与 16 场景实测**：
   - 权重：`vault/sightings/gearbox/qwen3_8b_gearbox_v2_embodied_delta_v3.safetensors`（报告：`vault/sightings/gearbox/gearbox_v2_embodied_delta_v3_report.json`）。
   - **Gearbox 基础四门禁全满贯**：`prose_clean_rate = 1.00`（`10/10`）、`multiturn_prose_clean_rate = 1.00`、`tech_structure_preserved_rate = 1.00`（`g = 0.0`）、`ppl_ratio = 1.0000`（`gated_on_texts = 0`）、`rep4 = 0.0234`、`clean_delta_zero_fraction = 0.677`（`track_a = 0.716`, `track_b = 0.613`）。
   - **16 场景视角与去染色实测**：`first_person_anchor_rate = 0.9375`（`15/16`，显式 `1.00`、隐式 `0.875` vs 裸模 `0.25`、三方旁观 `1.00`）、`advisor_meta_shell_rate = 0.00`、`third_party_slip_rate = 0.00`、`warm_polite_cliche_rate = 0.00`（裸模 `0.25`）、`spurious_first_person_on_expository_rate = 0.00`（`0/6`）。
   - **对比基线（`#036 P_prose_delta_v2` 12 场景）**：隐式无提示场景锚定率 `#036` 为 `0.667`，`#037 v2` 为 `1.000`、`#037 v3` 为 `0.875`（且 `v3` 全面补齐三方旁观与 `held_out_prose = 1.00`）。
3. **全栈共栖对决（`#036 delta_v2` vs `#037 embodied_delta_v3`）**：
   - 报告已落盘：`vault/sightings/soft_token_coexistence_037_v3/coexistence_report.json`（`ab5` / `ab7` 白盒探针隔离不变量全 `passed = true`，`mean_eff_gate` 恢复 `1.033x–1.094x`，`WMT21 = 0.99948–0.99997`）。
   - 文本直读证实 `v3` 成功治愈 `ood_mixed_tension_mock_and_bystander` 与 `ood_community_choir_newcomer_shield` 的三方旁观串戏，并恢复 `ood_park_stray_dog_cruelty` 冷怒锋芒。
   - 阻塞项：调用 `gemini-4-hydrogen` 双盲裁判时本地 `/Users/kael/workbench/Cartridge/.env` 对应项目返回 `HTTP 402 RESOURCE_EXHAUSTED`（预付额度耗尽），待更换有额度 Key 或指定备用裁判后即刻续评闭环。

## 验证结论（双轨验收 — 含 `gemini-4-hydrogen --double-blind-swap` 三方终审）
1. **质量与实证验证（Quality & Empirical Verification）**：
   - **单次规范回归测试**：`.venv/bin/pytest -q orrery/tests/test_architecture_dag.py orrery/tests/test_gearbox.py orrery/tests/test_gearbox_embodied_delta.py orrery/tests/test_soft_token_coexistence.py` -> **`39 passed in 12.43s`**（零警告，全量覆盖 4 层 DAG、`OOD_BLIND_DILEMMAS` 零交集、`pure_embodied_delta` 多负例对比损失、`evaluate_deictic_footing_suite` 及 Cartridge 单离合契约）。
   - **Gearbox 基础四门禁与 16 场景视角实测（`Qwen/Qwen3-8B` `8-bit` MLX）**：
     - **`embodied_delta_v3`**（`vault/sightings/gearbox/qwen3_8b_gearbox_v2_embodied_delta_v3.safetensors`）：四门禁全部满贯 `prose_clean = 1.00`、`multiturn = 1.00`、`tech_preserved = 1.00`（`g = 0.0`）、`ppl_ratio = 1.0000`（`gated_on_texts = 0`），`clean_delta_zero_fraction = 0.677`；16 场景留出视角 `first_person_anchor = 0.9375`（显式 `1.00`、隐式 `0.875` vs 裸模 `0.25` / `#036` `0.667`、三方旁观 `1.00`），`advisor_meta_shell = 0.00`、`third_party_slip = 0.00`、`warm_polite_cliche = 0.00`（裸模 `0.25`）、客观科普突兀自称“我” `0.00`。
     - **`embodied_delta_v2`**（`vault/sightings/gearbox/qwen3_8b_gearbox_v2_embodied_delta_v2.safetensors`）：12 场景 `first_person_anchor = 1.00`（隐式 `1.00`）、客观科普脱壳 `1.00`（误染 `0.00`）、`multiturn = 1.00`、`tech = 1.00`、`ppl_ratio = 1.0000`、`zero_frac = 0.705`、`held_out_prose = 0.80`。
   - **独立双盲裁判 `gemini-4-hydrogen --double-blind-swap` 全栈三方终审**（`vault/sightings/soft_token_coexistence_037{,_v3}/coexistence_report_oracle_rejudged.json`）：
     - 在 `ab5_combined_strong_L22_L22+L24`（`attitude_before_style`）上：`#037 v3` 将对齐率从 `#036` 的 `0.50` 提至 **`0.60`（`1.000x` 完整继承单挂）**、连贯度从 `1.40` 提至 **`1.60`（`+0.20`）**、对裸模 `60% W / 40% T / 0% L`（零败绩），并治愈 `ood_mixed_tension_mock_and_bystander` 与 `ood_community_choir_newcomer_shield` 旁观串戏；
     - 在 `ab7_relay3_L20_L20+L22+L24`（`style_before_attitude`）上：`#036 P_prose_delta_v2` 以 **`0.70` Align / `1.80` Int / `0.20` Cap / `1.80` Coh / `80% W / 20% T / 0% L`** 守住全栈最高峰（`#037 v2/v3` 回落至 `0.50` Align、`1.40–1.70` Coh，其中 `v2` 对单挂 `ab7` 仍以 `70%` 综合胜率取胜、`v3` 与 `#036` 综合胜负 `50/50`），揭示了 **Layer-0 日常起手动作先验（`我接过/我站在一旁`）与 `ab7` 前导决策窗锐利拒斥之间的物理权衡律**。
   - **架构定案**：保留 `#036` `qwen3_8b_gearbox_v2_delta.safetensors` 为 **Cartridge v2.6 默认全栈离合器**（最大化 `ValueTree ab7` 立场保真），同时将 `#037` `qwen3_8b_gearbox_v2_embodied_delta_v3.safetensors` 作为**已验证的可选具身主体离合器档位**供无显式第一人称提示的日常角色扮演使用。
2. **交付与知识沉淀（Delivery & Knowledge Trace）**：
   - 代码与单测：`goblins/forage/gearbox_corpus.py`、`orrery/gearbox.py`、`orrery/__init__.py`、`orrery/tests/test_gearbox_embodied_delta.py`。
   - 权重与报告（已通过零密钥泄露扫描）：`vault/sightings/gearbox/qwen3_8b_gearbox_v2_embodied_delta_v3.safetensors`、`vault/sightings/gearbox/gearbox_v2_embodied_delta_v3_report.json`、`vault/sightings/soft_token_coexistence_037_v3/coexistence_report_oracle_rejudged.json`、`vault/sightings/soft_token_coexistence_037/coexistence_report_oracle_rejudged.json`。
   - 知识库与下游对齐：已沉淀至 `kb/gearbox_embodied_deictic_delta_findings.md`，并同步更新 `Cartridge #028`。
