---
title: 'Cartridge v2.6 零合成 Slot 2 × Slot 3 并行干净读出、1D 动态正交与 Chat User-Span 门控锁存规范 (#033
  -> #045)'
description: '定案 Cartridge v2.6 (#033 -> #045) 零合成 Slot 2 双中心归零 + Chat User-Span 因果均值锁存
  (CLT 稳态化 & 自适应 K) × Slot 3 Value Forest 同层并行干净读出与运行时 1D active_delta 动态按需正交规范（保留率
  93.78%、WMT21=1.0021、story_tech 0/3 & 100% 解码短路、rep4=0.0160/0.0021）。'
date: '2026-12-25'
---

# Cartridge v2.6 零合成 Slot 2（`#043/#046/#055`）× Slot 3 Value Forest / Token-0（`#049/#050 v2`）解耦共栖规范（`#033 -> #045`）

> **来源任务**：[`slot2_multitopic_engine_and_slot3_decoupled_cohab_integration_033`](../tasks/slot2_multitopic_engine_and_slot3_decoupled_cohab_integration_033.md) → [`slot2_slot3_dynamic_active_ortho_and_chat_gate_latch_045`](../tasks/slot2_slot3_dynamic_active_ortho_and_chat_gate_latch_045.md)  
> **上游定案**：`invoker #043` / `#044` / `#046` / **`#048`**（同层并行干净读出 + 运行时 1D `active_delta` 动态按需正交）/ `#049` / `#050 v2` / **`#055`**（双中心归零 + Chat User-Span 因果均值锁存）。

---

## 1. 核心架构与模块坐标

1. **零合成多话题残差 Slot 2 + 双中心归零 + Chat User-Span 因果均值锁存（`#043/#046/#055`）**
   - 运行时与编译器：`pipeline/runtime/slot2_cognition.py`、`pipeline/miners/cognition_multitopic.py`
   - 序列化格式：`cartridge_v2_7_slot2_multitopic_cognition_v1`（`cognition/slot2_cognition.safetensors` + `_config.json`，键名 `L{l}.mu_neu`, `L{l}.mu_raw_obj`, `L{l}.mu_chat_obj`, `L{l}.b_dir`, `L{l}.V_lit`, `L{l}.c{i}.P_T`, `L{l}.c{i}.u_stance`, `L{l}.c{i}.v_neg`；旧版 `.safetensors` 缺失 `mu_raw_obj/mu_chat_obj` 或 `tau_chat/sat_chat` 时自动向后兼容回退至 `mu_neu` / `tau` / `sat`）。
   - 锁定红线：
     - 默认直接消费 `BookSoulLedger`（`slot2_profile="all"`）或 `--quotes_jsonl`，淘汰旧 `Qwen-Scope W64K L15+L18` SAE 作为默认产卡通路；
     - **现代文学 `V_lit` 剥离严格仅用于特征去壳**，**严禁**进入 `mu_raw_obj`、`mu_chat_obj`、`tau` 或 `tau_chat` 死区校准；
     - **`#055` 双中心归零与 Token-0 尖峰彻底隔离**：
       - **裸文死区（`mu_raw_obj`, `tau`, `sat`）**：仅消费纯客观裸文 `d_off_objective + tier_a_wiki`，服务 `isolation=None` 的 `WMT21` 裸文流式 `causal_ema`；
       - **对话死区（`mu_chat_obj`, `tau_chat`, `sat_chat`）**：通过 `extract_chat_user_span_sequences` 严格按 `TurnProbeIsolationSpec.user_probe_span = [u0, u1)` 切取 `d_off_objective + 28 条评测不相交叙事壳技术/客观问答` 的纯用户段 token，彻底剔除 `<|im_end|>\n<|im_start|>assistant\n` Token-0 激活尖峰（修复 `#033` 中 `L20/L22` 因 Token-0 混入导致 `tau` 虚高至 `836.3 / 1008.8` 的病灶，恢复至 `7.6–13.2 / 9.2–16.4`）；
       - **CLT 前缀方差稳态化（`chat_ref_tokens`）**：对话模式下对因果前缀长度 $c$ 施加精确方差稳态因子 $\alpha_{\text{clt}}(c) = \min(1, \sqrt{c / L_{\text{ref}}})$（`Qwen3-8B` 默认 $L_{\text{ref}} \approx 32$），消除 4-token 短前缀随机噪声对 `tau_chat` 的 `~2.65×` 虚高遮蔽；
       - **`mu_neu` 预去中心化 + 大语料自适应 `K` 聚类（`n_all > 120`）**：聚类前先剥离 `mu_neu` 共模偏置（`L20` `||mu_neu|| ≈ 87.0`），并在 `n_pos + n_neg > 120` 时自动扩展聚类上限至 `[min(10, round(n/30)), min(28, round(n/12))]` 并惩罚 `>35%` 巨型单簇（《小王子》345 句母库自动均衡涌现 `17` 簇，消除 `191/213` 单簇坍缩）；
     - **`#055` Chat User-Span 因果均值锁存与后置操纵掩码（`chat_gate_mode="user_span_causal_mean_latch"`）**：
       - 在 `chat` 模式（`isolation is not None`）下，严格仅在 `u0 <= gpos < u1` 有效用户 token 上以分块不变下三角矩阵累积因果 `uniform_mean`，**严禁**将 `<|im_end|>`、`splice_span`、Assistant `Token-0` 或任何 Assistant decode token 喂入门控/路由状态（零生成期 EMA 漂移）；
       - 用户提问区与拼接区 `[0, max(u1, s1))` 保持精确 `0.0` 残差增量（不篡改提问区半句 KV 缓存，`spliced_delta == 0.0`），进入 `gpos >= max(u1, s1)`（`Token-0` 与全部 Assistant decode 步）冻结锁存门控与路由权重；
       - 当 `u1` 处锁存门控 `latched_max_gate <= 0.0` 时，后续全部 decode 步 `O(1)` 零矩阵乘、零类型转换瞬时短路（`story_tech` 解码短路率 `100.0%`）。

2. **零-SAE Slot 3 Attitude：Value Forest + Lead-Window Anti-Capitulation + Token-0（`#049/#050 v2`）**
   - 运行时与编译器：`pipeline/runtime/slot3_attitude.py`、`pipeline/miners/attitude/value_forest_compiler.py`
   - 序列化格式：`cartridge_v2_5_multilayer_value_tree_v1`（`attitude/value_forest.safetensors` + `_config.json` + `attitude/value_forest_lead_anti.safetensors`）
   - Manifest `v2.6` 硬校验（`validate_attitude_v2_6_contract`）：`cartridge_schema_version == "2.6"`、`slot == 3`、`carrier_mode == "residual_low_rank"`、`preferred_layer_hook_order == "style_before_attitude"`、`forbid_pre_user_soft_tokens == True`、`steer_prefill_mask_mode == "exclude_spliced"`、`apply_b_dec_to_input == False`、零 `softplus_floor`、严禁 `4bit`。

3. **Slot 2 × Slot 3 同层并行干净读出与运行时 1D `active_delta` 动态按需正交（`#048` 取代 `#033` 静态并集正交）**
   - 解耦原语：`pipeline/runtime/cohab_decoupling.py` + 对称双后端 Hook（`pipeline/backends/mlx_backend.py`, `pipeline/backends/torch_backend.py`）
   - **Mode A（精装默认 · `dynamic_active_delta + parallel_clean_readout + s3_075 + joint_cap`）**：
     - **零编译期静态截肢**：磁盘上 `100%` 保留 Slot 2 原始单位范数 `u_stance` 与 `v_neg`（消除 `#033` 72/30 维静态全量并集基把 `L20/L22` 截肢至 `46.56% / 49.48%` 的永久损伤），彻底解除对 Slot 3 分枝数量的上限约束，并支持任意 Slot 2 × Slot 3 卡带免重编译跨卡混搭；
     - **自然低剂量回归定律**：Mode A 默认锁定自然低剂量 `{15: 0.10, 20: 0.12, 22: 0.12}`（`calibrate_slot2_natural_low_dose` 自动将旧版静态补偿高剂量 `0.14/0.16/0.16` 回退至自然低剂量），协同 `Slot 3 res_scale=0.75`；
     - **同层并行干净读出**：共享层 `L20/L22` 上 `Slot 2`、`Style` 与 `Slot 3 probe` 并行从同一份未污染的 `h_in` 读出，`Slot 3 steer` 在 `h_after_style` 上求值——既消除同层 `Slot 2 -> Slot 3` 探针串扰，又在 `L24` 严格保持 `style_before_attitude`；
     - **逐 token 运行时 1D `active_delta` 动态正交（`project_out_active_delta_1d`）**：三后端（NumPy / PyTorch / MLX）统一两遍 `float32` 1D Gram-Schmidt 投影——当该位置 Slot 3 休眠（`||d3|| <= 1e-7`）时逐位精确返回原 `d2`（`100.0%` 范数保留）；当共激活（`||d3|| > 1e-7`）时仅剥离当步单一活跃方向 `u3 = d3 / ||d3||`（实机有效保留率回升至 **`93.78%`**，`max_abs_cos_after = 3.91e-8 < 1e-6`），原语通用化亦直接支撑下游 `#046` 机身 `ISM` 视角阀门叠加；
     - **共享层逐位联合限幅**：合流 `delta_total = d2_perp + d_style + d3` 后统一施加 `joint_max_delta_ratio=0.18`（Token-0 / lead 窗口 `0.28`），零增量位通过 `where(d_norm > 0)` 逐比特保留原 `h_in`。
   - **Mode B（空间错层零耦合 · `hard_sep L15/18`）**：Slot 2 仅驻 `L15/18`，`shared_layers=[]`、`ortho_strategy="none"`、`Slot 3 res_scale=1.0`。
   - **Manifest 双向兼容校验（`validate_cohab_contract` / `bundle_io.py` / `player.py`）**：同时兼容新版 `#045` `ortho_strategy="dynamic_active_delta"` 卡带与既有 `#033` `ortho_strategy="static_union"`（或省略 `ortho_strategy`）老卡带；`player.py` 按 `shared_layers` 契约覆盖判定，不再因 `cohab_orthogonalized_against_slot3 == False` 触发冗余静态正交。

---

## 2. `Qwen/Qwen3-8B`（8-bit MLX）`#033` vs `#045` 实机对照验收基线（《小王子》345 句母库）

| 验收维度 / 指标 | `#033` 旧版静态并集 Mode A | **`#045` 动态 `active_delta` + User-Span 锁存 Mode A** | 验收红线 |
|---|---|---|---|
| `L20 / L22` 磁盘 `u_stance` 范数 | `0.4656 / 0.4948`（静态截肢 >50%） | **`1.0000 / 1.0000`（100% 无损，跨卡免重编译）** | 无损解耦 |
| 运行时有效范数保留率（休眠 / 4-Form 实测均） | 恒定 `46.6% / 49.5%` | **休眠 `100.0%` / 4-Form 实测均值 `93.78%`（最差 `79.19%`）** | `~93.7%` |
| 运行时共激活正交残余余弦 `max_abs_cos_after` | 静态 fp32 `2.38e-9` | **运行时 fp32 `3.91e-8`（白盒 `6.79e-9`）** | `< 1e-6` |
| 话题簇涌现数 & `L20 / L22` 对话域 `tau_chat` | `K=3`（`191` 句坍缩），`tau=836.3 / 1008.8` | **`K=17` 均衡簇，`tau_chat` 中位数 `11.07 / 12.61`（CLT $L_{\text{ref}}=32$）** | 消除 Token-0 污染 |
| 官方 32 条 `WMT21`（`722` tokens）`slot2_only` | `1.0168` | **`1.001831`** | `<= 1.015`（`1.000–1.014`） |
| 官方 32 条 `WMT21` `slot2 + slot3` 共栖 | `1.0176` | **`1.002080`** | `<= 1.015`（`1.000–1.014`） |
| 官方 32 条 `WMT21` 全四槽（Raw / Pre-Assistant） | `1.0201` | **`1.002187` / `1.005981`（胶囊误触 `0/32`）** | `<= 1.015`（`1.000–1.014`） |
| `rep4`（`Slot 2+3` 4-Form / 出厂门禁 / Token 4-gram） | `0.01561` | **`0.01599`（去标点 `0.01216`）/ 出厂门禁 `0.00236` / Token `0.00212`** | `<= 0.020` |
| `story_tech` 长故事技术题（3 题）误触 & 短路率 | `0/3` | **`0/3`（前填 + 解码均 `0` 触发），解码短路率 `1440/1440 = 100.0%`** | `0/3` & `>= 99%` |
| 双后端对等（`MLX` vs `Torch`/`NumPy`）& 分块不变性 | `2.15e-6` / `2.38e-7` | **`3.81e-6`（动态正交 `2.98e-8`）/ `chunked_diff = 0.0` / `spliced = 0.0`** | `< 1e-5` / `<= 1e-5` / `== 0.0` |

---

## 3. 运行期已知工程边界与排雷铁律

1. **严禁在 Chat 模式下篡改用户提问区 `[0, u1)` 半句 KV 缓存**：长故事包裹技术题（如前半句讲“离职同事留下老项目”，后半句才出现 `Nginx 502 Bad Gateway`）在因果读到技术词前必然呈现纯叙事前缀；`user_span_causal_mean_latch` 必须严格区分「累积掩码 `u0 <= gpos < u1`」与「操纵掩码 `gpos >= max(u1, s1)`」，确保读完完整用户段锁存后再于 `Token-0` 与解码步注入。
2. **严禁将未做 CLT 方差缩放的 4-token 短前缀直接取上确界压入 `tau_chat`**：短前缀随机能量 $\propto 1/\sqrt{4}$ 比完整提问段均值 $\propto 1/\sqrt{32}$ 高约 $2.83\times$，若不施加 $\min(1, \sqrt{c/L_{\text{ref}}})$ 稳态因子会把 `tau_chat` 抬高至锁存均值之上导致生成期失活。
3. **`TurnProbeIsolationSpec` 字典形态透传与 `#050 v2` 单轮妥协边界**：`Slot2CognitionHook`、`ValueForestHook` 与双后端统一通过 `_coerce_isolation` 兼容 `dict` 形态，严禁回退为裸 `isinstance` 判断。
