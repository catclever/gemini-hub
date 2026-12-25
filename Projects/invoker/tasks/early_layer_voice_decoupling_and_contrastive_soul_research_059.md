---
id: early_layer_voice_decoupling_and_contrastive_soul_research_059
title: 早层语感脱壳（L0–L12）与反差书魂真实换魂（小王子 vs 鲁迅《呐喊》）原研
status: active
priority: high
tags:
- research
- gearbox
- slot1
- voice
- early-layer
- contrastive
session: conversation://dd8ab5d6-dc80-42a5-9270-91620c1263d7
---

## 来源与实证动机（来自 Cartridge `#042` / `#053` 四方同台实测，2026-12-25）
在 `Qwen/Qwen3-8B`（8-bit MLX）上，用同一组日常闲聊（加班挤地铁、烤红薯、断舍离旧本）与零原著词现代两难题，对 **`bare_base` / `gearbox_only` / `《小王子》v2.7 (#042)` / `鲁迅《呐喊》v2.7 (#053)`** 做四方同台对照后，暴露出根本性的**早层（`L0–L12`）与深层（`L18–L24`）分工失衡**：
1. **`Gearbox P_prose` 的隐性温和长句偏置**：`bare_base` 平均句长 `25.62` 字，仅挂底盘 `gearbox_only` 就暴涨至 **`39.19` 字/句**，且在 `L0` KV 拼接的 16 个软 token 处把整轮对话强锚定为“流畅、温和、共情的现代心理博主散文腔”。
2. **深层安全限幅残差撞上 RLHF 暖男壳天花板**：即便在鲁迅《呐喊》卡带上，三个深层槽同时全火力点火（`Slot 1 L24` 双向 `+12/-12` `r=3.5%` + `Slot 2 BookActivator L18/20/22` 满门控 `1.00` + `Slot 3 ValueForest c2a_tapa_bal` `s3_eff=0.415–0.631`），《呐喊》在零原著词场景下依然说出“那一刻的香气仿佛把整个疲惫的世界都温柔地包裹了起来”、“其实我也有点舍不得扔旧东西呢”、“公司存在的意义不仅仅是完成任务，更是培养人才”，与 `gearbox_only` 和《小王子》肉眼几乎难以区分。

## 核心原研问题
如何在保持 **`WMT21 PPL <= 1.02`、技术/代码题 `0%` 误触、`256-tok char_rep4 <= 0.02`** 的前提下，打破 `Qwen3-8B-Instruct` 的温和共情客服壳与 `Gearbox P_prose` 的单一散文壳，让两张反差极大的书魂卡（如《小王子》vs 鲁迅《呐喊》）在**日常闲聊与零原著词现代议题**上呈现出肉眼可辨的真实“换魂”区分度（句长节奏、冷峻/温润语感、反讽/童真视角）？

## 拟探索路线（须逐项受控消融）
1. **路线 A · 拆解并“去温情化”底盘 `Gearbox P_prose`**：诊断现有 `qwen3_8b_gearbox_v2_delta.safetensors` 携带的隐性长句/共情偏置，验证是否能蒸馏出**纯去列表、不拉长句、不注温情**的真正中性结构离合器（可与 `#051` 去 AI 文艺/共情壳联动）。
2. **路线 B · 卡带早层轻声线/语域锚点（`L0–L12`）**：验证在 `L0` 之外的中早层（如 `L4–L12` 低秩残差/注意力头语域轴）或**替代式单离合器（非叠加！）**的书魂专属早层声线锚点（Book-Specific Ephemeral Voice Clutch / Early-Layer Style Projector），测量其能否在不破坏 `L20->L22->L24` 跨层态度接力与 `TurnProbeIsolationSpec` 的前提下，真实拉开《小王子》与鲁迅《呐喊》的句长与语感距离。
3. **路线 C · 联动 `#038` Route 2 通用 Anti-Sycophancy 轴**：验证去角色通用的反共情/反圆滑端水抑制轴与书魂声线锚点的协同效应。

## 必须遵守的既有墓地红线
- **严禁叠加多个竞争的 `Layer-0` Soft Prefix**（参见 `graveyard/layer0_multigear_soft_prefix_non_composability.md`：Softmax 注意力下多路 L0 软前缀不可正交组合）；
- **严禁 `L0` 离合器误压动作词/立场词截断下游 ValueForest**（参见 `graveyard/gearbox_1p_dialogue_truncates_ab7_stance.md`）；
- **严禁使用 `assistant_only` 掩码切断跨层接力**，保持 `exclude_spliced` 与 `TurnProbeIsolationSpec`（参见 `graveyard/assistant_only_prefill_mask_breaks_cross_layer_relay.md`）；
- **严禁复辟 `#056` ISM 视角阀**、**严禁 `WTM-peak` 默认化或 `margin=0` 撞复读墙**、**严禁 `4-bit` 量化**；
- **严禁用纯关键词规则做 Go/No-Go 验收**，必须使用双盲语义裁判 + 量化句长/反差盲测（《小王子》vs 鲁迅《呐喊》vs `gearbox_only`）。

## 实证资产坐标（Cartridge 仓）
- 对比卡带：`Cartridge/cartridges/Qwen3-8B_小王子_v2_7_042_bistyle` vs `Cartridge/cartridges/Qwen3-8B_呐喊_v2_7`
- 鲁迅《呐喊》纯净原著：`Cartridge/pipeline/input/呐喊/呐喊.txt`（15 篇 / 69,977 字）
- 本次四方基线报告：详见 `Cartridge` 看板 `#042` 与 `#053`。
