---
id: logic_v2_kl_distillation_004
title: Logic v2 日常困境增广与双后端两阶段 Top-128 KL 蒸馏
status: completed
priority: high
tags:
- v2
- logic
- kl_distillation
session: null
---

# Logic v2 日常困境增广与双后端两阶段 Top-128 KL 蒸馏

## 任务目标与背景
1. 升级 pipeline/logic_miner.py：在抽取世界观核心法则后，自动合成 100~300 条剥离原著角色名与字面场景的现代日常开放式困境提问。
2. 重构 pipeline/logic_trainer.py 支持 --backend {auto,mlx,torch} 与 --stage {cache,train,all} 单机显存友好的两阶段离线 Top-128 KL 蒸馏：
   - 阶段 A（Teacher 免梯度前向）：挂世界观 System Prompt 对日常问题生成去专名回答，将回答区间每步 Top-128 Logits (fp16) 与 Token IDs (int32) 离线缓存至通用 .safetensors / .npz；
   - 阶段 B（Student 流形内蒸馏）：从世界观核心词真实 embed_tokens 采样/池化初始化 soft_prompt [num_soft_tokens, dim]，记录词表平均行模长 r_0；在 Top-128 候选集上最小化 T=2.0 前向 KL 散度 + lambda_norm * mean((||p_t||_2 - r_0)^2)（MLX 启用 @mx.compile，PyTorch 启用 gradient_checkpointing）。
3. 在 Tests/test_logic_kl_v2.py 编写单元测试验证球面初始化、阶段 A Top-K 缓存与阶段 B KL+模长正则损失收敛。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (Dual-Track Substantive Verification)
- **质量验证 (Quality Verification)**:
  - 执行命令: `uv run --no-sync python -m unittest Tests/test_logic_kl_v2.py -v`
  - 实证结果: **`Ran 6 tests in 3.169s — OK`**（6/6 全部通过，0 skip），全面验证：
    1. `LogicMiner.augment_daily_dilemmas` 与 `--step augment`：自动提炼零专有名词 `worldview_summary` 与现代日常困境问题集 `daily_questions`，主动过滤拦截原著实体词泄漏，并保持对旧版 `"data"` 键的向后兼容；
    2. 词表流形内超球面初始化（`initialize_in_manifold_soft_prompt`）：在 `mlx`（含标准及 4-bit 量化 `QuantizedEmbedding` 自动 `mx.dequantize`）与 `torch` 双端均精确对齐词表均值范数半径 $r_0$（偏差 `< 1e-3`）；
    3. 两阶段 Top-K KL 蒸馏与流形超球壳锚定（Stage A `.npz` 软目标缓存 + 跨后端重加载 + Stage B `@mx.compile` / `torch` 训练）：通过 `AdamW(..., weight_decay=0.0)` 消除原点衰减对抗，并结合保角超球壳信赖域投影 `[0.75 * r_0, 1.25 * r_0]`（`manifold_band_ratio=0.25`），KL 损失显著收敛下降、基座权重 100% 零突变、Soft Token L2 范数稳定锚定于 $r_0$ 邻域，导出的 `logic_prompt.safetensors` + `manifest.json` 经 `load_cartridge_bundle` 无损加载。
- **交付追踪 (Delivery Trace)**:
  - 已由 `merger` 合入主工作区并清理 `_task_004` 临时草稿：`pipeline/logic_miner.py`、`pipeline/logic_trainer.py`、`Tests/test_logic_kl_v2.py`。
