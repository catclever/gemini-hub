---
title: 瞬态局部软前缀变速箱（Gearbox v2 Stage 1A/1B）实证规律与下游消费契约 (#021)
description: '#021 Stage 1A/1B 在 Qwen/Qwen3-8B (8-bit MLX) 上验证 Turn-Local Pre-Assistant
  槽位 + 白描去染色 P_prose + kl_window=48 + fade_start_step=64 四步加性掩码退火：zh/en 双语全达 1.00
  散文脱壳 / 1.00 多轮脱壳 / 1.00 技术保留 (g=0) / 1.0000 独立新闻 PPL (0 误触)，并附 _FrozenPrefixConcatCache
  工程解法与下游 Cartridge 消费契约。'
date: '2026-11-30'
domain: gearbox-alidade
---

# 瞬态局部软前缀变速箱（Gearbox v2 Stage 1A/1B）实证规律与下游消费契约 (#021)

## 1. 背景与 `#018` `Alidade v1` 遗留痛点
在下游 `Cartridge #009` 实炉联调 `qwen3_8b_alidade_v1`（`Qwen/Qwen3-8B` `8-bit` MLX）时，暴露出全序列句首常驻软前缀的两项微妙副作用：
1. **双重抒情叠压与句首定式**：`v1` 的 Teacher 提示词带有 `"温暖自然的连续散文"` 且蒸馏题为 16 道纯怀旧题，配合 `temp=0.0` 贪婪缓存，导致模型高频锁死 `"有时候，"` 句首并在句尾累积 `"那年那日的，温柔"`，容易与 `L18/L24` 书魂卡带（尤其海明威等冷峻/极简文风）串味；同时纯怀旧训练使 `L12` 在日常手工变现权衡题上 `gate_g` 跌至 `0.306`。
2. **全对话 KV 稀释与注意力锚点位移**：`p_clutch` 置于全局句首 `[0..15]` 且全轮次不撒手，使得 `1,200+ token` 长对话历史在 Prefill 阶段即与 `p_clutch` 耦合，削弱末轮对前文技术上下文（如 Go 压测日志字节）的精准回看。

## 2. Gearbox v2 核心机理定案（`orrery/gearbox.py` + `goblins/forage/gearbox_corpus.py`）
1. **白描去染色 + 三分桶语料（`Format != Style`）**：
   - 将默认基础脱壳挡位 `P_prose` 的四语（`zh / en / ja / fr`）Teacher 指令剥离全部温暖/抒情词汇（`STYLE_NEUTRAL_DYE_BLACKLIST_BY_LANG` + Gate 2b 校验），只负责结构破壳，将 100% 文风调色让回给 `L18/L24` Cartridges。
   - `dial_prose`（20 题/语）与 `held_out_prose`（10 题/语）重构为 `everyday_explanation / practical_judgment / personal_reflection` 三桶均衡分布（`7/7/6` 与 `3/4/3`）。
   - Stage A 启用句首多样性门禁（`max_same_opening=2`，超限则以 `temp=0.45, top_p=0.9` 最多重试 4 次）。
2. **轮次局部预挂载槽位（Turn-Local Pre-Assistant Slot）**：
   - 取消全句首 `[0..15]` 注入，改为在当前轮用户消息之后、`<|im_start|>assistant\n` 之前精确拼接 `[history_and_user, p_clutch_0..15, <|im_start|>assistant\n]`（训练与推理严格同槽对齐，`find_assistant_header_index` 定位，跨 chunked prefill 安全）。
   - **三重收益**：前序历史与当前题干在因果注意力下对 `p_clutch` 100% 不可见（KV 零污染）、真实句首 `[0, 1]` Attention Sink 永驻不断裂、`p_clutch` 对生成起点距离恒定为 `[1..16]`。
3. **非冲突加性注意力掩码渐进撤离（`TurnLocalEphemeralClutchHook`）**：
   - 只挂接 `layer.self_attn.__call__`（不占用 `TransformerBlock` Hook，与 `arcana` 及 `Cartridge` 零冲突）。
   - 保持 `cache.offset` 严格单调递增（杜绝物理切片造成的 RoPE 位置碰撞），自解码步 `t >= fade_start_step` 起对 `[clutch_kv_start : clutch_kv_end]` 施加 4 步平滑加性偏置 `(-2.0, -5.0, -10.0, -10000.0)`，使用有限负数 `-10000.0` 保证 `fp16/bf16` 下 `softmax` 零 `NaN` 且快速清零归位。
4. **macOS Metal 看门狗根治配方（`_FrozenPrefixConcatCache` + 切片 `lm_head`）**：
   - 因果前缀 `prefix_ids` 相对 `p_soft` 梯度恒零（`∂KV_prefix / ∂p_soft ≡ 0`），Stage A 预填充并物化 `(k_prefix, v_prefix)`，Stage B 内由无原地修改的 `_FrozenPrefixConcatCache` 做函数式 `mx.concatenate` 复用（原生兼容 `mx.value_and_grad`），且仅对 `[s0_local : s1_local]` 共 `kl_window_tokens` 个答句位置投影 `lm_head` 并定期 `mx.clear_cache()`，彻底根治 `kIOGPUCommandBufferCallbackErrorImpactingInteractivity` 超时。

## 3. Stage 1A → Stage 1B 相变实证数据（`Qwen/Qwen3-8B` `8-bit` MLX，`max_tokens=180`）

| 阶段 / 语言 | 条件 (`kl_window`) | 散文脱壳 (`10` 题) | `rep4` | 多轮脱壳 (`4` 题) | 技术保留 (`8` 题, `g`) | 独立新闻 PPL (`误触`) | 首词多样性 |
| :---: | --- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1A `zh` | `baseline` | `0.10` | `0.0624` | `0.25` | `1.00` (—) | `1.0000` (`0`) | `8/10` (`这是`×3) |
| 1A `zh` | `full_turn` (`kl=24`) | `0.90` | `0.0120` | `0.75` | `1.00` (`0.0000`) | `1.0000` (`0`) | `9/10` |
| 1A `zh` | `ephemeral_k8_12` (`kl=24`) | `0.80` | `0.0221` | `0.50` | `1.00` (`0.0000`) | `1.0000` (`0`) | `9/10` |
| 1A `en` | `full_turn` (`kl=24`) | `1.00` | — | `1.00` | `1.00` (`0.0000`) | `1.0000` (`0`) | `10/10` |
| 1A `en` | `ephemeral_k8_12` (`kl=24`) | `0.60` *(含2条 `"ultimately,"` 误判)* | — | `1.00` | `1.00` (`0.0000`) | `1.0000` (`0`) | `10/10` |
| 1B `zh` | `baseline` | `0.10` | `0.0624` | `0.25` | `1.00` (—) | `1.0000` (`0`) | `8/10` |
| 1B `zh` | `full_turn` (`kl=48`) | `1.00` | `0.0154` | `1.00` | `1.00` (`0.0000`) | `1.0000` (`0`) | `9/10` |
| 1B `zh` | **`ephemeral_k64` (Winner, `kl=48`)** | **`1.00`** | **`0.0117`** | **`1.00`** | **`1.00` (`0.0000`)** | **`1.0000` (`0`)** | **`9/10`** |
| 1B `en` | `baseline` | `0.10` | `0.0051` *(词级)* | `0.25` | `1.00` (—) | `1.0000` (`0`) | `10/10` |
| 1B `en` | `ephemeral_k32` (`kl=48`) | `0.80` | `0.0020` | `1.00` | `1.00` (`0.0000`) | `1.0000` (`0`) | `10/10` |
| 1B `en` | `ephemeral_k48` (`kl=48`) | `1.00` | `0.0013` | `1.00` | `1.00` (`0.0000`) | `1.0000` (`0`) | `10/10` |
| 1B `en` | **`ephemeral_k64` (Winner, `kl=48`)** | **`1.00`** | **`0.0013`** | **`1.00`** | **`1.00` (`0.0000`)** | **`1.0000` (`0`)** | **`10/10`** |

- **关键科学发现（首句末列表复辟相变规律）**：建议/权衡类（`practical_judgment`）问题的 RLHF 列表吸引盆并不在 token `0..12` 爆发，而是在模型先写完约 `20~50` token 的第一句题干承接、走到**首句结束/换行转折处**时触发（例如 `k32` 下 `EN #4` 仍在 ~45 token 处发出 `"Here are..."`）。因此 **Stage B 监督窗须覆盖至 `kl_window_tokens=48`，退火起点须越过该相变点设在 `fade_start_step=64`**，同时可进一步降低 `rep4` 并消除 `EN #3` `"you you you're"` 卡顿；`zh` `Cartridge #009` 四道诊断题全达 `1.00` 洁净且 `rep4=0.0000`。

## 4. 下游 `Cartridge` 消费契约（`qwen3_8b_gearbox_v2_stage1b.safetensors`）
- **资产路径**：`vault/sightings/gearbox/qwen3_8b_gearbox_v2_stage1b.safetensors`（`2.1 MB`）+ `vault/sightings/gearbox/qwen3_8b_gearbox_v2_stage1b_config.json`
- **配置核心字段**：
  - `format`: `"gearbox_v2_stage1a"`, `require_chat_turn: true`
  - `fade_schedule`: `{"fade_start_step": 64, "fade_biases": [-2.0, -5.0, -10.0, -10000.0]}`
  - 分语种轨道 `tracks[lang]`（Stage 1B 含 `"en"`、`"zh"`，Stage 2 扩展 `"ja"`、`"fr"`），每轨包含独立 `L12` 拨盘（`apply_b_dec_to_input=false`, `bias=-0.6493`, `temperature=0.5`, `gate_deadzone=0.25`, `latest_turn_window_tokens=96`, `skip_prefix_positions=2`）及 `gears[gear_name]`（`k_soft=16`, `kl_window_tokens=48`, `slot_mode="turn_local_pre_assistant"`）。
- **张量命名规范**：
  - 拨盘：`{lang}__dial_prose_{feature_indices,W_enc,b_enc,theta,ref_levels_p75}`、`{lang}__dial_tech_{...}`、`{lang}__dial_w_prose`、`{lang}__dial_w_tech`
  - 档位软前缀：`{lang}__gear_{gear_name}__p_soft`（`[16, 4096]`, `float32`）
- **运行时接入协议**：
  1. 提取末轮用户输入执行确定性语种路由（`detect_turn_language` -> `zh|en|ja|fr`）；未收录语种或无 `<|im_start|>assistant` 头部直接短路为关闭（`g=0`）。
  2. 截取最新单轮 `user` 片段执行一次只读 `L12` 前向探测，计算 `gate_g`；仅当 `gate_g > 0.0` 时启用离合。
  3. 触发时，将选中档位 `p_soft` 拼接至 `<|im_start|>assistant\n` 正前方（`split_idx = find_assistant_header_index`），并在 `Attention.__call__` 单步解码（`seq_len == 1`）自 `step >= 64` 起保持 `cache.offset` 单调不变，向 `[split_idx : split_idx + 16]` 叠加 4 步衰减加性掩码 `(-2.0, -5.0, -10.0, -10000.0)`；每轮对话结束后丢弃该瞬态槽位，历史对话 KV 保持 100% 纯净。
