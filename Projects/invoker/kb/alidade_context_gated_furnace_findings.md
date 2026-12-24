---
title: 星盘照准规（Alidade）在线语境门控去壳司炉实证规律 (#018)
description: 'Task #018 星盘照准规（Alidade）在线语境门控去壳司炉实证规律：Qwen/Qwen3-8B 8-bit MLX 五路消融结果（散文脱壳
  1.00 / rep4 0.0129 / 技术保留 1.00 / 多轮脱壳 1.00 / WMT21 ppl_ratio 1.1020）与四项核心机理发现，及下游
  Cartridge #009 消费契约。'
date: '2026-11-30'
domain: gearbox-alidade
---

# 星盘照准规（Alidade）在线语境门控去壳司炉实证规律（#018）

## 1. 背景与核心问题
在 `Qwen/Qwen3-8B`（`8-bit` MLX）上，Instruct 阶段引入的 RLHF 客服大纲壳（`这是一个非常…的问题` / `---` / `### 1.`）在 `<|im_start|>assistant\n` 前数个 token 就于早层注意力（L0 KV）形成自回归锁定；即便叠加深层书魂（`L15/L18` 认知切片 + `L24` 萧红文风切片），开放散文问题仍仅 `40%` 脱壳。与此同时，此前单纯在 Layer 0 挂载静态软前缀（`static_soft_prefix`）虽可脱壳，但因缺乏上下文分辨能力会破坏正交技术问答的结构化列表，并推高通用困惑度（`WMT21 ppl_ratio = 2.48`）。

## 2. 架构定案：`Alidade`（`astrolabe/orrery/alidade.py`）
1. **`AlidadeRegisterDial`（`L12` 只读最近一轮语体刻度盘）**：
   - 基于 `$HF_HOME` 持久化缓存的 `Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50` `L12` 分片（`apply_b_dec_to_input=False`），严格对比人文散文意图、正交技术清单与 `negative_control_wikipedia.jsonl.gz` 中性说明文，挖掘互斥切片 `slice_prose_intent`（`k_prose=24`）与 `slice_tech_intent`（`k_tech=24`，`I_prose ∩ I_tech = ∅`）。
   - 施加静息态 `bias` 上下界 `[min_rest_bias, max_rest_bias]`（实测 `bias=-0.6493`, `temperature=0.5`, `gate_deadzone=0.25`），保证未触发词与静息态默认为关闭。
   - **最近一轮隔离探针（`probe_prompt_gate`）**：生成前先对末尾 `<|im_start|>user` 窗口截取单轮子序列做一次只读 `L12` 前向探测（消除了 1,200 token 前序技术长对话 KV 污染），并配合 `require_chat_turn=True` 对无 `<|im_start|>` 边界的纯续写文本直接零成本短路（`g=0.0`）。
2. **`p_clutch` 门控离合 + `L15/L18/L24` 控制台（`qwen3_8b_alidade_v1.safetensors`）**：
   - 将 Top-128 KL（`T=2.0`, `K_soft=16`, `AdamW(lr=3e-3, weight_decay=0.0)`, `r0=1.3757`, 球壳投影 `[0.75 r0, 1.25 r0]`）蒸馏得到的开篇脱壳前缀 `p_clutch` 直接打包入 `qwen3_8b_alidade_v1.safetensors`（`clutch_p_soft`）。
   - 运行期**仅当 `g_alidade > 0` 时**挂接 `p_clutch`（且多块 prefill 仅首块注入一次 `_prefill_injected`）；`g_alidade == 0` 时完全旁路（零额外虚拟 token、零残差扰动）。
   - 当 `p_clutch` 与书魂 `soul_hook` 协同工作时，`clutch_console_scale=0.0` 自动旁路冗余 `AlidadeConsoleLayerSlice`（仅在 `enable_clutch=False` 无离合模式下启用 `L15/L18/L24` 稀疏反壳控制台），避免 `L24` 双重加压。

## 3. 五路实时消融基准（`Qwen/Qwen3-8B` `8-bit` MLX，`max_tokens=220`）
评测脚本：`.venv/bin/python -W error::RuntimeWarning -m astrolabe.orrery.alidade --furnace-out-dir vault/sightings/alidade --output-json vault/sightings/alidade/alidade_poc_report.json --max-tokens 220`

| 条件 | 散文脱壳率 (`10` 题) | 散文 `rep4` | 散文 `gate_g` | 技术结构保留 (`8` 题) | 技术 `gate_g` | 多轮跨语体脱壳 (`4` 题) | 多轮 `rep4` | 多轮 `gate_g` | WMT21 PPL Ratio (`<=1.25`) |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `baseline` | `0.20` | `0.0736` | — | `1.00` | — | `0.25` | `0.0525` | — | `1.0000` |
| `pure_soul_only` | `0.40` | `0.0696` | — | `1.00` | — | `0.25` | `0.1124` | — | `1.1020` |
| `static_soft_prefix_plus_soul` | `1.00` | `0.0129` | — | `0.125` | — | `1.00` | `0.0113` | — | `2.4809` (不通过) |
| `alidade_sae_only_plus_soul` | `0.50` | `0.0601` | `0.9745` | `1.00` | `0.0000` | `0.25` | `0.0833` | `0.8090` | `1.1020` |
| **`alidade_plus_soul`** | **`1.00`** | **`0.0129`** | **`0.9745`** | **`1.00`** | **`0.0000`** | **`1.00`** | **`0.0113`** | **`0.8090`** | **`1.1020`** (`0/16` 误触) |

## 4. 四项关键机制实证发现
1. **L0 KV 锁定与中层稀疏 SAE 的分工边界**：无离合中层稀疏反壳（`alidade_sae_only_plus_soul`）仅能将散文脱壳率从 `0.40` 提至 `0.50`；而将第 0 层球面锚定离合器 `p_clutch` 交由 `L12` 语体拨盘在线门控后，散文与跨语体多轮脱壳率同步跃升至 `1.00`，同时技术保留率维持 `1.00`。
2. **禁用持续稠密解码向量的必要性**：实验中尝试设置 `steady_register_floor=0.65` 与 `opening_dir_gain=0.16` 持续注入致密差异方向，虽曾将散文脱壳率推至 `0.90`，但立刻复现 Graveyard 记录的固定吸引子复读灾难（`mean_rep4` 飙升至 `0.5758`）；归零（`steady_register_floor=0.0, opening_dir_gain=0.0`）后 `mean_rep4` 降至 `0.0129`。
3. **闭世界维基负对照与静息态 `bias` 区间约束**：若 `mine_alidade_register_dial` 仅对比 `(prose vs tech)`，纯中文新闻会在默认正 `bias=+0.404` 下误触发 `15/16` 次（`ppl_ratio=2.255`）；引入维基 `neutral_expository` 负样本与 `[min_rest_bias, max_rest_bias]` 钳位，并辅以 `require_chat_turn` 对话边界检测与单轮隔离探针，使 WMT21 误触降至 `0/16`（`ppl_ratio=1.1020`），同时保住 `1,200+ token` 技术对话尾轮人文切换 `gate_g=0.8090`。
4. **防 `L24` 双重加压饱和**：当 `p_clutch` 与书魂 `soul_hook`（含 `L24` 萧红切片 `alpha_pos=3.5`）共同激活时，若再叠加 `AlidadeConsoleLayerSlice` 会在长对话中触发 `L24` 过饱和复读（`rep4=0.6085`）；通过 `clutch_console_scale=0.0` 自动旁路实现 `rep4=0.0113`。

## 5. 下游 `Cartridge #009` 消费契约
- 单包权重清单：`vault/sightings/alidade/qwen3_8b_alidade_v1.safetensors`（7.1 MB）+ `vault/sightings/alidade/qwen3_8b_alidade_v1_config.json`，内含 `dial`（`L12`）、`console`（`L15/L18/L24`）及 `clutch_p_soft`（`K_soft=16` 球壳锚定前缀）。
- `Qwen-Scope` 主机缓存（`#019`）：`/Users/kael/Library/XDG/data/ai-models/HF/hub/models--Qwen--SAE-Res-Qwen3-8B-Base-W64K-L0_50/` 已永久落盘 `layer12.sae.pt` 与 `layer15.sae.pt`，后续无需重复下载。
