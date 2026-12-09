---
title: Cartridge v2.2 第 5 槽 bridges（纯双因子条件休眠插件）架构契约
description: 定案 Cartridge 第 5 槽 bridges 架构契约：仅保留纯血双因子 A⊗B->C（砍除单因子 A->C 特例），支持 L12->L18
  具象桥与 L15->L18 处境桥、同源层批量 GEMM 探头、平时 ppl_ratio=1.0000 短路及 Phase 1 单轮无状态边界。
date: '2026-11-29'
---

# Cartridge v2.2 第 5 槽 `bridges`（纯双因子条件休眠插件）架构契约

**定案日期**：2026-11-29  
**上游原型来源**：`invoker` (`magician`) `astrolabe/orrery/conjunction.py` (`#014`)  
**对应任务卡**：`dormant_synaptic_bridge_slot`（Phase 1 · 单轮无状态）

---

## 1. 卡槽定位：`manifest.json` 独立第 5 槽（热插拔 DLC）

- 在现有常驻四槽（`style` / `cognition` / `concept` / `logic`）之外新增独立第 5 槽 `bridges`：
  - **常驻四槽**负责角色全天候底色（文风、核心认知、常驻灵魂母题、逻辑约束）；
  - **第 5 槽 `bridges`** 挂载可热插拔的条件休眠记忆包、人物雷点与世界观法则，可叠加多个由 `invoker` 导出的 `.safetensors` + `_config.json` 桥接文件。
- 向后兼容性：缺失 `bridges` 字段的旧版 `v2.0` / `v2.1` `manifest.json` 保持 100% 原样运行。

```json
"bridges": {
  "type": "synaptic_bridge_bank",
  "state_mode": "per_turn_stateless",
  "default_gate_deadzone": 0.24,
  "default_sensitization_kappa": 0.55,
  "items": [
    {
      "id": "rose_fragility_care",
      "file": "bridges/rose_fragility_care.safetensors",
      "src_layer": 15,
      "dst_layer": 18,
      "apply_b_dec_to_input": false,
      "gate_deadzone": 0.24,
      "sensitization_kappa": 0.55,
      "alpha_pos": 4.5,
      "alpha_neg": 1.2,
      "max_delta_ratio": 0.14
    }
  ]
}
```

---

## 2. 为什么只保留纯血双因子 `A ⊗ B -> C`（砍除单因子 `A -> C` 特例）

1. **真实词干在冻结基座中普遍存在百科多义性**：即使是看似具体的专有名词或信物（如“猴面包树”、“玫瑰”），在通读全网百科的冻结基座（`Qwen3-8B`）中也绑定了植物学/日常对话义，单因子极易在无关语境下误触发。按 **`实体/意象 A ⊗ 处境/属性 B -> C`** 建模，可同时屏蔽 `(1,0)`（纯粹聊物种/旅游）与 `(0,1)`（纯粹聊抽象处境）。
2. **中性背景误触发率的乘积坍缩（自动合成高特异度探头）**：单个 SAE 特征在通用中性语料库 $\mathcal{D}_{\text{neutral}}$ 上的背景激活率若为 $f_0 \approx 2\%$，并不罕见；但当两组互斥特征簇通过无偏置双线性外积合取 $u_t = a_t^\top M_{\text{world}} b_t$ 组合后，联合误触率按乘积坍缩为：
   $$f_0(A \otimes B) \approx f_0(A) \cdot f_0(B) \approx 4 \times 10^{-4}$$
   无需人工主观拍脑袋分辨“词汇是否罕见”，直接以真值表测试中的 `false_gate_rate == 0.0` 作为客观准入门槛。
3. **契合纯架空专有词的分布式表征**：冻结基座对纯私设专有词通常没有单一神经元，而是拆为一组实体表征与情境表征的组合，双因子外积天然顺应这一物理现实。

---

## 3. 分楼层探头拓扑与物理硬护栏

1. **探头按抽象度分层**：
   - **具象器物/感官触发**：`L12 -> L18`（利用 `L12` 对物理感官实体极干净的分离度）；
   - **抽象人际/情感处境触发**：`L15 -> L18`（吸收 `invoker #014` Rule 2 在 `L12` 出现局部泄漏的教训，复用 `#012` / `#008` 验证的 `L15` 认知关系黄金层）。
2. **严格遵守既定物理协议（`IRON_RULES` / `graveyard` 防线）**：
   - 按母炉 `_config.json` 分流 `apply_b_dec_to_input`（`Qwen-Scope W64K` 与 `PP-MSAE` 为 `False`）；
   - **严禁** `4-bit` 量化（仅 `8-bit MLX` 或 `bf16 PyTorch`）与已废弃的 `softplus_floor`；
   - **严格 `d_content_guard`**：禁止下游写入 `PP-MSAE B_delta [4096:8192]`；
   - 保留 `skip_prefix_positions = 2` 注意力汇保护与非特殊词掩码；
   - **负向 `q85_neutral` 跨零门控**：当 $s_{\text{bridge}} > 0$ 时，$\theta_{\text{eff}} = \theta_{\text{base}} - \kappa \cdot s_{\text{bridge}} \cdot G$，必须使用 `active_pos = pre_pos > theta_eff_pos`（**禁止** `relu(pre_pos) > theta_eff`），且强制 $\kappa \le 1.0$（默认 `0.55`）防止多特征过敏化饱和。
3. **零开销休眠短路与同源批量合路**：
   - 在 `MLXBackend` 与 `TorchBackend` 的 `attach_cartridge` 阶段，按 `src_layer` 将多个同源插件的探头编码器拼接为单张批量矩阵，前向仅一次 GEMM 计算全部门控分，沿时间维做因果前缀累积最大值并经死区缩放：
     $$s_{\text{bridge}} = \tanh\left(\frac{u_{\text{cum}}}{c_C^+}\right) \cdot \mathbb{I}[u_{\text{cum}} > \text{deadzone}]$$
   - 当本批插件 `max(s_bridge) <= 0.0` 时，下游 `dst_layer` 直接 $O(1)$ 短路跳过（输出残差增量精确为 `0.0000`，`WMT21 ppl_ratio = 1.0000`）；激活态叠加至对应 `dst_layer` 的 `delta_x_raw`，统一受 `max_delta_ratio_by_layer` 总范数包络约束。

---

## 4. Mechanism vs. Policy 与两阶段演进边界

- **Phase 1（单轮无状态，当前落盘目标）**：
  - `Cartridge` 仅执行 `invoker` 导出的声明式 `.safetensors` 矩阵（无在线 ISTA 拟合，无复杂多轮自演化逻辑）。
  - 每轮生成结束后清空 `bridge_state`，彻底规避未经防自激验证的多轮闭环死锁风险。
- **Phase 2（`invoker #015` 完成后接入）**：
  - 待 `invoker #015` 定型多时间尺度衰减巩固、侧向抑制与闭环防自激相图后，再把 `s_bridge` 馈入跨轮 `DynamicThresholdPlasticityController`。
