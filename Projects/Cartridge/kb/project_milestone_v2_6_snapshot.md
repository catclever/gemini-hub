---
title: LSA-Cartridge v2.6 四真槽全活体阶段性里程碑与实机体检基线 (2026-12-22)
description: 记录 Cartridge v2.6 四真槽全活体阶段性里程碑、226/226 全量单测、首张四槽完全体《小王子》门禁及 256-tok 真机实测短板，以及仓库卫生审计债务。
date: '2026-12-22'
---

# LSA-Cartridge v2.6 四真槽全活体阶段性里程碑（2026-12-22）

## 1. 里程碑达成状态
- **看板完成度**：34 项任务已完成 **32 项**（#001~#035 主线闭环，仅剩 `#019 Afterglow` 与 `#015 英文跨书验证`）。
- **四真槽全链路打通**：`Style`（PP-MSAE/W64K 切片）+ `Cognition`（零合成多话题残差 + `BookSoulLedger` 345 句真迹）+ `Attitude`（零-SAE `Value Forest + Lead-Anti + Token-0`）+ `Concepts v2`（`concept_atlas_v2_4` Aho-Corasick + `packed_csr_v1` BLAS GEMM）协同运行，并支持 Mode A（`L20/L22` 正交精装）与 Mode B（空间错层热插拔）。
- **首张四槽完全体实卡产出**：`cartridges/Qwen3-8B_小王子_v2_6_full_mode_a`（4 槽全部 `compiled: true`，42 颗胶囊封装完备）。

## 2. 实测验证基线（2026-12-22）
- **全量单测**：Apple M2 Max Metal GPU 下 **`226/226 OK`**（8.918s，20 文件）。
- **Phase 6 出厂门禁**（`Qwen/Qwen3-8B` 8-bit MLX）：`topic_leakage = 0.0%`、`rep4 = 0.00234`（token `0.0%`）、`modern_transfer_30 ppl_ratio = 1.0063`、`pre_assistant` 误触发 `0/30`（`ppl_ratio = 0.9482`）。
- **6 场景 256-tok 真机对话探针发现的 3 项实际调优信号**：
  1. `tech_code_defense` 完美隔离（`Slot 3 max_eff=0.0`，`Slot 4 tech_veto=0.032ms`），`daily_prose` 剥壳无泄漏（`0.0%`），Slot 4 剧情检索延迟 `0.89–4.17ms` 且 Stage 1 视角覆写有效。
  2. 拉长至 256 tokens 贪心生成时，`L18+L24` 高增益老版 `Style` 叠加 `Slot 4` 导致 `char_rep4` 升至 `0.0384`（羊嘴套样本 `0.0939`），验证了 KB `#033` 中推荐收口为单 `L24 Style` 或下调 `style_coeff` 的必要性。
  3. 概念召回长尾边界：`s4_forgotten_muzzle_strap`（未命中精确标题时被 Top-3 240-tok 竞争挤出）、`s1_unique_flower`（“四根刺的小花”无直接词表锚点）与 8B 模型在 `s3_fox_secret` 上偏好泛化复述而非引用胶囊细节，提示需优化词表覆盖或引导保真。

## 3. 仓库卫生审计关键债务（待批复清理）
- 工作区自 `84d275d` 起积累 `65` 项未提交变更；`chassis/`（25MB）与 `pipeline/output/.gitkeep` 需补齐 `.gitignore`；
- 5 处已合并 `*_task_033` 死回退分支、`pipeline/concept_atlas_assembler.py`（0 引用）及 8 个无生产调用顶层门面可精简；
- `notebooks/colab_qwen35_v2_factory.ipynb` CLI 参数失效，且 `README.md`/`FORGING.md`/`pyproject.toml` 滞后于 `v2.6`。
