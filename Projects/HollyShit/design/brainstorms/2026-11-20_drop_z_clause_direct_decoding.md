---
title: 砍掉 Z_clause 中间层：从 z_god 直通变长 h_sub 或直接解码文字
date: 2026-11-20
status: brainstorm
source_conversation: conversation://8fab1fa1-2dc3-4ba7-bf11-56b9be189851
tags:
  - architecture
  - phase4
  - phase5
  - z_clause
  - h_sub
  - z_god
---

# 砍掉 `Z_clause` 中间层：从 `z_god` 直通变长 `h_sub` 或直接解码文字

## 1. 触发背景与核心疑问

- 在 Phase 0 v3 + Phase 1 v2 重构后，**右脑 Mamba 已经回归 1024-D 纯语义空间 `z_god`** 进行宏观思考与轨迹演进，不再依赖 `Z_clause` 作为单步定长输入。
- 同时，Phase 1 v2 (`TinyCharEncoderCUDA`) 本身**并未绑定 `HiPPOOracle` / `Legendre` / `Z_clause`**，而是直接输出：
  - 整句语义向量 `z_god: [B, 1024]`（变长输入，无 32 字上限）
  - 逐字正交等方差 32-D 字符轨迹 `h_sub: [B, L, 32]`（变长输出，无 32 字上限）
- 由此引出核心架构反思：
  > 既然 `z_god` 与 `h_sub` 本身是一对多的「意图 → 措辞」生成关系、而非 1:1 数学逆变换，且 Mamba 已经不再需要定长字符包，**继续保留 `z_god → 右脑 Flow → Z_clause (32×32) → 左脑 U-Net → h_sub → 文字` 这条绕路是否已经沦为历史包袱？**

### 保留 `Z_clause` 的三大代价
1. **32 字硬墙与带宽浪费**：强行把单句锁死在 $L \le 32$，超 32 字（代码、长公式、长从句）必须硬切或截断，短句又浪费近半空 `<PAD>` 槽位。
2. **二次转换与空腔失真**：先压成 Legendre 频域包再拆包，任何预测偏移都会泼洒到全句 32 个字位。
3. **双层 Flow 叠床架屋**：需要串行维护「右脑 Flow + 左脑 U-Net」两棒接力。

---

## 2. 两条候选「直通路线」

### 路线 1：`z_god` $\longrightarrow$ 直接生成变长 `h_sub [L, 32]` $\longrightarrow$ Translator 出字
- **机制**：
  - 右脑 Mamba 在 `z_god` 空间产出下一句的语义意图；
  - 仅保留**一个左脑生成模型**，以 `z_god`（及历史上下文）为条件，直接在 **32 维连续文字空间** 里生成变长序列 `h_sub [L, 32]`（并行连续 Flow/扩散，或逐字/分块连续流，吐到 `<EOS>` 终止）；
  - 最后交由 Translator 查表出字。
- **优势**：
  - 彻底消除 32 字硬墙；
  - 消除 Legendre 打包/拆包失真与空腔问题；
  - 100% 复用 Phase 1 v2 已训练好的 `z_god` 与正交等方差 32-D `h_sub` 空间，保留连续空间并行结晶/多候选重排特色。

### 路线 2：`z_god` $\longrightarrow$ 直接解码离散文字 token（绕过 `h_sub`）
- **机制**：
  - 左脑直接是一个以 `z_god` 为条件的轻量语言解码器（自回归或离散扩散），直接预测词表 token 输出文本。
- **取舍**：
  - 工程最成熟、天然变长、链路最短；
  - 但退回传统离散 token 解码，不再利用 32-D 连续字符空间，Phase 1 的 `h_sub` 头退化为训练期辅助正则。

---

## 3. 保留 `Z_clause` 唯一残存的价值（对照备忘）

- 仅当系统明确需要把**精确字形本身**压缩为单个定长 1024-D 向量（例如存入固定维度记忆库作为 verbatim 快照，或坚持单向量 Flow 生成整句）时，`Z_clause` 才具有不可替代性。
- 若长期记忆与检索全部在 `z_god` 空间完成，则后续 Phase 4/5 落地前应优先评估上述两条直通路线。
