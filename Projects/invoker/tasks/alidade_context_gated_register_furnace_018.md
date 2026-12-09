---
id: alidade_context_gated_register_furnace_018
title: 实现星盘照准规（astrolabe/orrery/alidade.py）：在线语境门控机身去壳司炉与四路盲测
status: completed
priority: high
tags: []
session: conversation://80e15f0d-0a59-4212-b0b2-7aa8bd1e1e0a
---

## 任务目标与背景
在冻结基座 `Qwen/Qwen3-8B`（`8-bit` MLX / `bf16`，严禁 `4-bit`）与既有双层母炉（`Qwen-Scope W64K L12/L15`、`PP-MSAE L18/L24`）之上，实现**星盘照准规（`astrolabe/orrery/alidade.py`）**：在线语境门控机身去壳司炉一期 PoC，解决 `Cartridge #008` 实测暴露的 Instruct RLHF 客服大纲壳（`### / --- / 我们可以从几个角度`）问题，同时克服静态第 0 层软前缀在正交技术问答上的文理互伤与多轮长对话 KV 稀释瓶颈。

## 实施要点
1. **`AlidadeRegisterDial`（`L12` 只读最近一轮语体刻度盘）**：
   - 基于 `Qwen-Scope W64K L12`（`apply_b_dec_to_input=False`）挖掘严格互斥的散文/人文意图切片 `slice_prose_intent` 与技术/结构化意图切片 `slice_tech_intent`（`I_prose ∩ I_tech = ∅`），结合维基 `neutral_expository` 负样本与 `[min_rest_bias, max_rest_bias]` 静息态约束拟合轻量逻辑门控输出 `g_alidade ∈ [0, 1]`。
   - `probe_prompt_gate` 自动切取末尾 `<|im_start|>user` 窗口单轮探测（消除前序技术对话 KV 溢出污染），配合 `require_chat_turn=True` 对非对话纯续写文本零成本短路。
2. **`AlidadeConsoleLayerSlice`、`p_clutch` 门控离合与 `AlidadeFurnace`**：
   - 正例 100% 选用现代白话散文真人文学段落（`literary_passages_train.jsonl.gz` 剔除古典文言样本并按作者均衡）；负例直接采集无卡带 `Qwen/Qwen3-8B` RLHF 大纲壳输出。
   - 严格执行 `d_content_guard=4096` 与 `steady_register_floor=0.0, opening_dir_gain=0.0`（杜绝稠密常量吸引子复读），并将 `AdamW(weight_decay=0.0)` + 超球壳投影蒸馏的 `K_soft=16` `p_clutch` 打包进 `qwen3_8b_alidade_v1.safetensors` 供下游 `Cartridge #009` 消费。
3. **`AlidadeFurnaceHook`（MLX GPU + NumPy 双路径，`< 1e-5` 对齐）**：
   - `g_alidade <= 0` 原样旁路；`g_alidade > 0` 按需挂接 `p_clutch`（多块 prefill 仅注入一次且锁定已探测 `g`，默认 `clutch_console_scale=0.0` 防 `L24` 双重加压），并支持 `compose_hooks_by_layer` 与 `BidirectionalSliceHook` / `CartridgeSliceHook` 合路。
4. **五路对照基准与验收门禁（`python -W error::RuntimeWarning -m astrolabe.orrery.alidade`）**：
   - 对比 `baseline`、`pure_soul_only`、`static_soft_prefix_plus_soul`、`alidade_sae_only_plus_soul` 与 `alidade_plus_soul`（10 道开放散文、8 道正交技术清单、4 道 1,200+ token 跨语体多轮对话与 WMT21 PPL）。

## 知识库参考
- `kb/magician_arcane_architecture_charter.md`
- `kb/alidade_context_gated_furnace_findings.md`
- `kb/sparse_synaptic_bridge_m_world_findings.md`
- `kb/negative_q85_gate_and_plasticity_handoff.md`
- `kb/playbook.md`

## 验证结论
1. **质量验证（单次单测 + 零警告 CLI + 实时 8-bit MLX 五路评测）**：
   - 全量单测（合入后单次执行）：`.venv/bin/pytest -q && .venv/bin/python -W error::RuntimeWarning -m astrolabe.orrery.alidade --help` -> **`134 passed, 2 skipped in 15.57s`**（零 `RuntimeWarning`）。
   - 实时 `Qwen/Qwen3-8B`（`8-bit` MLX，`max_tokens=220`）五路评测报告（[alidade_poc_report.json](file:///Users/kael/workbench/magician/vault/sightings/alidade/alidade_poc_report.json)）：
     - `baseline`：散文脱壳 `0.20` (`rep4=0.0736`)｜技术保留 `1.00`｜多轮脱壳 `0.25`｜WMT21 `ppl_ratio=1.0000`
     - `pure_soul_only`：散文脱壳 `0.40` (`rep4=0.0696`)｜技术保留 `1.00`｜多轮脱壳 `0.25`｜WMT21 `ppl_ratio=1.1020`
     - `static_soft_prefix_plus_soul`：散文脱壳 `1.00` (`rep4=0.0129`)｜技术保留 **`0.125`**｜多轮脱壳 `1.00`｜WMT21 **`ppl_ratio=2.4809`**（不通过）
     - `alidade_sae_only_plus_soul`：散文脱壳 `0.50` (`rep4=0.0601`, `g=0.9745`)｜技术保留 `1.00` (`g=0.0000`)｜多轮脱壳 `0.25` (`g=0.8090`)｜WMT21 `ppl_ratio=1.1020`
     - **`alidade_plus_soul`**：散文脱壳 **`1.00`** (`10/10`, `rep4=0.0129`, `g=0.9745`)｜技术保留 **`1.00`** (`8/8`, `g=0.0000`)｜多轮脱壳 **`1.00`** (`4/4`, `rep4=0.0113`, `g=0.8090`)｜WMT21 **`ppl_ratio=1.1020`**（`0/16` 误触发）
2. **交付状态（未提交待验收，已同步 KB）**：
   - 代码改动：`astrolabe/orrery/alidade.py`、`astrolabe/orrery/__init__.py`、`astrolabe/__init__.py`、`astrolabe/tests/test_alidade.py`（当前处于干净未 `git commit` 工作区，等待用户验收；已回收合并子代理，开发子代理保持挂起待命）。
   - 本地导出资产（已 gitignore）：`vault/sightings/alidade/qwen3_8b_alidade_v1.safetensors`（7.1M）、`qwen3_8b_alidade_v1_config.json`、`qwen3_8b_static_soft_prefix_v1.safetensors`、`alidade_poc_report.json`。
   - `$HF_HOME` 持久化缓存（`#019`）：`/Users/kael/Library/XDG/data/ai-models/HF/hub/models--Qwen--SAE-Res-Qwen3-8B-Base-W64K-L0_50/` 已永久复用 `layer12.sae.pt` 与 `layer15.sae.pt`。
   - 知识库沉淀：`knowledge-manager:kb_record` 已写入 `invoker/kb/alidade_context_gated_furnace_findings.md`。

### 验收归档记录
- **本地提交**：`magician@main@d66c2bb`（已本地提交 6 个改动/新增文件，未推送远端；`git status` 洁净）。
- **用户验收状态**：已通过用户终验，正式标记 `completed` 并同步上游就绪状态至 `Cartridge #009`；已静默清理开发子代理。
