---
title: 槽 4 Concepts 真机 PoC (#018) 实证总结与 invoker 原研移交边界
description: '总结 Cartridge #018 乔治·韦斯莱真机 PoC 结果：冻结已验证的 Turn-Local 即焚微胶囊承载通路（ppl_ratio=1.0,
  28/28单测, 0跨轮残留），揭示路由脆弱、排除词黑名单/仅扫最新轮断链、负向阶段盾幻觉与电报体误读 4 项缺口，正式暂缓 #011 并移交 invoker
  原研。'
date: '2026-12-01'
---

# 槽 4 `Concepts` 真机 PoC (`#018`) 实证总结与 `invoker` 原研移交边界

**定案日期**：2026-12-01  
**前置实证**：[faceted_concept_capsule_poc_018](../tasks/faceted_concept_capsule_poc_018.md)（`Qwen/Qwen3-8B` `8-bit` MLX + `Qwen-Scope W64K L12/L15`）

---

## 1. 已验证可复用的下游承载机制（予以冻结保留）
在 `Qwen/Qwen3-8B`（`8-bit` MLX）与 PyTorch/NumPy 三端（`Tests/test_faceted_concept_capsule_v2_3.py` + `test_gearbox_v2.py` + `test_dormant_bridges_v2_2.py` 共 `28/28 OK`）上，以下**第 4 槽运行时承载与隔离硬件通道**已获验证：
1. **Pre-Assistant Turn-Local 即焚槽位**：复用 `#017 Gearbox v2` 拼接 `[Gearbox p_soft (16), 微胶囊 Token Embeddings (<=50 tokens)]` 于 `<|im_start|>assistant\n` 正前方，完整保留句首真实 BOS Attention Sink `[0, 1]`；
2. **`t >= 64` 四步加性掩码退火与零历史残留**：长生成在 `decode_step >= 64` 对胶囊区间退火至 `-10000.0`，单轮结束后整段胶囊连同 `p_soft` 一并丢弃，3 轮跨话题对话（把戏坊 → Python `asyncio` → 天气闲聊）实测 Turn 2 & Turn 3 **0% 设定字面残留**；
3. **数值对齐与休眠红线**：MLX / PyTorch / NumPy `< 1e-5` 等价；`WMT21` 无关语料门禁 `ppl_ratio = 1.0`（`clean_ppl = steered_ppl = 47.805886`）；严守 `apply_b_dec_to_input = False` 与零 `softplus_floor`。

---

## 2. 暴露出的 4 项上游原研缺口（移交 `invoker`，暂缓 `#011`）
经真机四路盲测与复盘，当前 `#018` 的**上游触发路由、实体焦点、时间线与胶囊载体设计**尚远未成熟，若直接按此方案扩 `#011` 万切面工程将在流沙上盖楼。特暂停 `#011` 并移交以下 4 项核心课题回 `invoker` 进行白盒原研与相图消融：

1. **小样本 `Type-EF` 探测太脆，难稳健泛化万级切面**
   - 仅 1 个人物、4 个切面即需反复调节 `l1/l2`、后缩放固定 `post_margin`、`deadzone (0.25 -> 0.12)`，并人工对齐同胞训练集共现短语（`"乔治和弗雷德"`），终态 `S2` (`0.3271`) 与 `S5` (`0.2464`) 仍刚过门槛，`george_hogwarts_quidditch` `train_11_min_gate` 为 `0.0`。需要探索更稳健的低样本感知路由或残差流原型表征，摆脱脆弱启发式调参。
2. **`exclude_aliases` 黑名单与“仅扫最新一轮”逻辑均不成立**
   - 手写 `exclude_aliases`（如 `乔治·华盛顿`、`乔治亚州`）不可扩展至数千实体，且掩盖了潜空间语义消歧的真实表现；
   - 仅扫描最新一轮用户消息的 `0/1` 词表门禁会在多轮指代追问（如 Turn 1 聊乔治，Turn 2 问“那他后来耳朵怎么没的？”）时因 `A == 0` 直接断链哑火。需用**非黑名单语义消歧 + 与 `Afterglow` 同构的短程实体焦点状态机**替代（同时保持切题至无关技术/闲聊时零误触）。
3. **负向元指令“阶段盾”与时间线机制有待重思**
   - 注入 `当前仅至第4阶段，后续未发生，勿剧透未来结局` 既打破第四面墙、使“第4阶段”失去作品语义，又在 `Qwen3-8B` 上暴露两大缺陷：`S1 (stage=4)` 基座仍凭预训练记忆吐出“韦斯莱魔法把戏坊”；`S2 (stage=4)` 被堵嘴后产生虚构幻觉（“失去弟弟珀西和朋友哈利”）。需研究**正向时期状态版本化（State Versioning） / 世界时代上下文**以及针对已知 IP 预训练先验记忆的抗剧透策略。
4. **超短电报明文微胶囊语义易歧义/误读，载体现形态尚待消融**
   - 极度压缩导致歧义（初版“削掉他左耳”误指哈利；终版“七波特战”被误读为“**七年前**的战斗失去左耳”）。尚需系统对比清晰短句 vs 隐式软向量（类 `B2`）以及同 `Style / Cognition / Attitude` 多槽共栖时的互相干涉边界。

---

## 3. 工程边界决定
- **下游 `Cartridge`**：`#018` 以“载体通路验证完结 + 原研缺口移交 `invoker`”收口；[`synaptic_bridge_atlas_5k_engine_011`](../tasks/synaptic_bridge_atlas_5k_engine_011.md) 保持 `backlog` 暂缓，待上游 `invoker` 定型第 4 槽路由/时间线/载体规范后再重启扩工程。
