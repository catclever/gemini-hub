---
id: gearbox_person_clutch_preset_pack_040
title: 开箱可用「脱壳 + 语法人称」单离合器软 Token 预设包（0p / 1p_embodied / 1p_dialogue / 3p_narrator
  / 2p_direct）
status: completed
priority: high
tags:
- gearbox
- soft_token
- presets
- person
- deictic
- pure_delta
session: conversation://d68d283e-814e-434c-bf6e-02d27a8dfdf9
---

# 开箱可用「脱壳 + 语法人称」单离合器软 Token 预设包（`0p / 1p_embodied / 1p_dialogue / 3p_narrator / 2p_direct`）

## 任务目标与架构定案
严守 `gearbox_v2_clutch` 单离合契约（每次推理严格只挂一个 `16-token` `P_prose` `.safetensors`，绝不在 Layer-0 叠拼多软前缀，绝不引入风格/认知/立场档位，规避 `graveyard/layer0_multigear_soft_prefix_non_composability.md`），打造一套开箱即用、按会话/角色视角静态选用的单文件机身离合器预设库（`vault/sightings/gearbox/presets/` + `presets_manifest.json`），可直接被 `Cartridge` 通过配置路径无缝消费：

1. **`0p_format`**（复用 `#036` `qwen3_8b_gearbox_v2_delta.safetensors`）：纯排版脱壳、零人称预设，通用散文与 `ValueTree ab7` 最高立场保真基准。
2. **`1p_embodied`**（复用 `#037 v3` `qwen3_8b_gearbox_v2_embodied_delta_v3.safetensors`）：脱壳 + 具身在场第一人称“我”（含自然动作在场感、`0%` 微笑套话、`0%` 科普误染“我”）。
3. **`1p_dialogue`**（新炼）：脱壳 + **纯直白口语第一人称“我”（去舞台动作描写）**——在 Stage A 剔除“我接过/我站在一旁/我抬头/我笑着”等小说动作起手并加入 `y^-_stage_dir` 负例对比，既保留无提示第一人称锚定，又消除对 `ValueTree ab7` 句首承诺窗的缓冲，冲击全栈 `ab7` 满血 `0.70` 对齐！
4. **`3p_narrator`**（新炼）：脱壳 + **第三人称白描叙事“他/她”**——纯差值蒸馏（`去壳第三人称叙事 − 原始客服/第一人称回答`），杜绝引号外“我/我们”侵入，保留技术题 `g=0` 与 `WMT21=1.0000`。
5. **`2p_direct`**（新炼）：脱壳 + **平权第二人称直述“你”**——去居高临下 AI 顾问说教与列表建议，适合文字冒险/书信体/陪伴叙事，客观科普零误染“你”。

## 知识库参考（KB）
- `kb/soft_token_attitude_coexistence_findings.md`
- `kb/gearbox_embodied_deictic_delta_findings.md`
- `kb/gearbox_v2_single_structure_clutch_contract.md`
- `kb/graveyard/layer0_multigear_soft_prefix_non_composability.md`
- `kb/graveyard/assistant_only_prefill_mask_breaks_cross_layer_relay.md`

## 实施要点
- `goblins/forage/gearbox_corpus.py`：新增 `STAGE_DIRECTION_MARKERS_ZH`、`Narrator3PSceneSpec` / `Direct2PSceneSpec` 训练与独立留出评测集（零 `OOD_BLIND_DILEMMAS` 重叠）及确定性人称审计器 `score_first_person_dialogue_zh`、`score_third_person_narrator_zh`、`score_second_person_direct_zh`。
- `orrery/gearbox.py`：扩展 `LEGAL_GEARBOX_DISTILL_MODES` 支持 `pure_1p_dialogue_delta`、`pure_3p_narrator_delta`、`pure_2p_direct_delta`（保持 `"distill_mode" not in signature`、`CANONICAL_CLUTCH_NAME="P_prose"` 与 `GEARBOX_CLUTCH_FORMAT_ID="gearbox_v2_clutch"` 100% 兼容）。
- `orrery/gearbox_presets.py` & `orrery/__init__.py`：新增预设包批量炼制、复核打包与 `presets_manifest.json`（含 SHA-256、指标汇总与 Cartridge 接入路径）CLI 引擎。
- `orrery/tests/test_gearbox_presets.py` & `orrery/tests/test_architecture_dag.py`：补全全套单测与 DAG / 懒加载回归测试。

## 交付验收清单
- [ ] 完成语料、三项新人称纯差值蒸馏模式、`orrery/gearbox_presets.py` 打包引擎及全量单元测试通过
- [ ] 在 `Qwen/Qwen3-8B` (`8-bit` MLX) 完成 `1p_dialogue`、`3p_narrator`、`2p_direct` 炼制与五预设统一四门禁 + 人称专项评测（均达 `tech_preserved=1.00`, `WMT21<=1.005`, `clean_delta_zero_fraction>=0.60`, 客观科普零误染人称）
- [ ] 在全栈共栖（`ab7 + L24 Style + Concepts v2`）下用 `gemini-4-hydrogen --double-blind-swap` 验证 `1p_dialogue` vs `#036 0p_format` 与 `#037 1p_embodied`
- [ ] 导出开箱即用 `vault/sightings/gearbox/presets/` 资产库与 `presets_manifest.json`，沉淀知识库并同步 `Cartridge #028`

## 验证结论（双轨验收）
1. **质量与实证验证（Quality & Empirical Verification）**：
   - **单次规范回归测试**：`.venv/bin/pytest -q orrery/tests/test_architecture_dag.py orrery/tests/test_gearbox.py orrery/tests/test_gearbox_embodied_delta.py orrery/tests/test_gearbox_presets.py orrery/tests/test_soft_token_coexistence.py` -> **`50 passed in 11.95s`**（零警告，全量验证 4 层 DAG、PEP 562 懒加载、`OOD_BLIND_DILEMMAS` 零交集与单离合 `gearbox_v2_clutch` 契约）。
   - **五档开箱单离合预设库本地 MLX 全量实测（`Qwen/Qwen3-8B` `8-bit` MLX）**：
     - **`0p_format`**（`production_default`，复用 `#036`）：四门禁 `1.00 / 1.00 / 1.00 / 1.0000`、`zero_delta = 68.4%`、全栈 `ab7` Oracle **`0.70` Align / `1.80` Coh / `80%W 0%L`**。
     - **`1p_embodied`**（`production_ready`，复用 `#037 v3`）：四门禁 `1.00 / 1.00 / 1.00 / 1.0000`、`zero_delta = 67.7%`、16 场景第一人称 `93.8%`（隐式 `87.5%`、三方 `100%`）、微笑套话 `0%`、科普误染 `0%`。
     - **`3p_narrator`**（`production_ready`，新炼）：四门禁 **`1.00 / 1.00 / 1.00 / 1.0000`**、`zero_delta = 74.7%`、10 场景第三人称锚定 **`100%`**、引号外一/二人称侵入 **`0%`**、科普误染 `0%`。
     - **`2p_direct`**（`production_ready`，新炼）：四门禁 **`1.00 / 1.00 / 1.00 / 1.0000`**、`zero_delta = 74.1%`、10 场景第二人称直述 **`100%`**（隐式从裸模 `60% -> 100%`）、居高临下顾问腔 **`0%`**、科普误染 `0%`。
     - **`1p_dialogue`**（`experimental_everyday_only`，新炼）：`prose=1.00, mt=0.75, tech=1.00, PPL=1.0000, zero_delta=64.5%`，纯口语直答率相对裸模 `+18.75%`；但经 **`gemini-4-hydrogen --double-blind-swap`** 在 `ab7` 全栈对决验证，Layer-0 强压动作词会导致极端冲突场景截断至 11–22 字（`Oracle Align = 0.20–0.30`，对 `0p_format` `0% W / 20% T / 80% L`, `swap = 1.00`），已在清单中明确标注不推荐叠加 `ValueTree ab7`。
2. **交付与知识沉淀（Delivery & Knowledge Trace）**：
   - 新增与更新源码：`goblins/forage/gearbox_corpus.py`、`orrery/gearbox.py`、`orrery/gearbox_presets.py`、`orrery/__init__.py`、`orrery/tests/test_architecture_dag.py`、`orrery/tests/test_gearbox_presets.py`。
   - 开箱预设库（5 个独立单离合 `4.1 MB` `.safetensors` + `_config.json` + SHA-256 总清单，零密钥泄露）：`vault/sightings/gearbox/presets/presets_manifest.json`。
   - 知识库与下游对齐：沉淀至 `kb/gearbox_person_clutch_preset_pack_findings.md`，并同步更新 `Cartridge #028`。
