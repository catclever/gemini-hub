---
id: verify_plan_b_wave_flow_2plus1_50k_075
title: 方案 B 进阶验证实验：5 万句规模 2+1 弹性起稿与分块滚动结晶左脑对照实测
status: completed
priority: high
tags:
- plan-b
- wave-flow
- phase4
- verification
session: conversation://8fab1fa1-2dc3-4ba7-bf11-56b9be189851
---

# 方案 B 进阶验证实验：5 万句规模 2+1 弹性起稿与分块滚动结晶左脑对照实测

## 任务目标与背景
在 #074 基础上将训练规模扩大 10 倍至 50,000 条（未见验证集 1,000 条：约 700 短句 + 300 超 32 字长句/代码），构建支持逐槽位独立时间步 `t_slot [B, L]` 的统一左脑原型 `BrocaWaveFlowLeftBrain`，实现「2+1 弹性起稿与分块滚动结晶流」：
1. **Stage 1（B-2 全局弹性起稿）**：全句从 `t=0 -> 0.45` 浮现大意骨架与句尾走向，不硬锁死绝对格号；
2. **Stage 2（B-1 分块滚动定稿）**：按 `W=6` 字分块从左向右推进 `0.45 -> 1.0`，左侧已完成块锁定 `t=1.0` 并注入离散字符嵌入锚点，右侧草稿随左侧选词动态重投影平移对齐（消除同义词字数差导致的错格空洞与全句并行 NAT 相位撞车）；
3. **三路同权重推理严格消融**：在同一模型与同一 1,000 条未见验证集上对比 `1-Shot 全并行` vs `B-1 纯分块` vs `2+1 弹性起稿+分块结晶`；同时拓宽 `Translator32D` PAD 抖动修复 `sigma=0.20` 终止门精度并统一 `+6` 画布。

参考知识库：`kb/plan_b_32d_translator_and_broca_flow_verification_074.md`、`kb/049.md`、`kb/1024_d_cfm_vs_047.md`、`kb/graveyard/grave.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (Dual-Track Verification)

### 1. 质量验证 (Quality Verification — Single-Run Unit Tests + Colab L4 50k Empirical Verification)
- **本地单元测试（复用 `dev` 沙盒单次执行证据，严守单测单次执行准则）**：
  - `PYTHONDONTWRITEBYTECODE=1 /Users/kael/workbench/HollyShit/.venv/bin/python -m unittest dev_tests/test_plan_b_wave_flow_task_075.py -v` -> `Ran 4 tests in 27.086s — OK`（`0` warnings，覆盖 `Translator32D` 中心零掩码梯度隔离、`BrocaWaveFlowLeftBrain` 三模式形状与零 992-D 泄漏、140 步合成过拟合 `wave_2plus1 >= 90%`、以及 CLI 端到端管道）。
  - 编排看门狗单测：`PYTHONDONTWRITEBYTECODE=1 /Users/kael/workbench/HollyShit/.venv/bin/python /Users/kael/.gemini/antigravity/brain/fa46963b-e411-40e5-8e72-670b50ad13f5/scratch/test_colab_watchdog_mock.py -v` -> `3/3 OK in 4.153s`。
- **云端隔离 Colab `L4` (`holly_planb_wave`) `50,000` 句实跑证据（`2944.9s` 端到端零错误完赛）**：
  1. **Exp 1 (`ContinuousToTextTranslator32D`, `2,000` steps + `U(0, 0.25)` PAD 宽噪声)**：在 `1,000` 条未见验证集上，`sigma = 0.00 / 0.05 / 0.10 / 0.20` 全部取得 **`Token Acc = 99.97% ~ 99.98%`**（短句 `99.97%~99.99%`，长句 `99.96%`），且 **`Valid/PAD Acc = 100.00%`（`Valid = 100.00%`, `PAD = 100.00%`）**，彻底修复 `#074` 中 `sigma=0.20` 的 PAD 误判。
  2. **Exp 2 (`BrocaWaveFlowLeftBrain`, `10,000` steps = `25.6` epochs，同权重三路盲测 `N=1,000` Unseen Val)**：
     - 泛化差距彻底收敛：`Train[:200] - Val[1000]` 差距从 `#074` 的 `+61.5%` 压缩至 **`+3.85%` CharAcc / `+0.007` 白化往返余弦**（`0.715` vs `0.708`），`LenMAE` 降至 **`1.68`**（短句 **`1.17`**）。
     - **`2+1 Rolling Wave` 全面胜出**：
       - **Overall (`N=1000`)**：`2+1 Wave` 取得 `CharAcc = 26.78% / 33.31% (Oracle)`、`CharBigramF1 = 35.89% / 36.43%`、**`RT s_pool = 0.799 raw / 0.708 wht`**、**`RT z_god = 0.769 raw / 0.705 wht`**、`MeanConf = 0.930`、`NonStutter = 99.0%`，全面优于 `1-Shot Parallel`（`BigramF1 35.15%`, `RT s_pool 0.780 / 0.680`, `MeanConf 0.916`）与纯 `B-1 Blockwise`（`BigramF1 34.24%`, `RT s_pool 0.770 / 0.665`, `MeanConf 0.882`），且评测耗时比 `B-1` 更快（`75.1s` vs `85.1s`）。
       - **Short `L<=32` (`N=694`)**：`2+1 Wave` 取得 **`42.86%` Oracle CharAcc、`43.10%` Oracle BigramF1、`0.821 raw / 0.741 wht` `RT s_pool`**，未见英文与结构化短句实现 `100%` 逐字精确还原（如 `1. Define your goals:`、`1. Set clear goals:`），未见中文短句形成连贯多字词块（`1. 建立清晰的沟通：...的沟通渠道，` `RT_s_wht=0.960`）。
  3. **Exp 3（语义空腔抗噪测试）**：在 `alpha=0.85`（约 `32°` 球面扰动）下，`2+1 Wave` 保持 `RT s_pool = 0.763 raw / 0.647 wht`（较 `#074` 的 `0.305` 提升超 2.1 倍）、`MeanConf = 0.917`、`NonStutter = 99.0%`。

### 2. 交付留痕 (Delivery Trace)
- **工作区落盘代码**：
  - `evals/verify_plan_b_wave_flow.py`
  - `dev_tests/test_plan_b_wave_flow.py`
- **知识库沉淀**：`~/.gemini/Projects/HollyShit/kb/plan_b_2plus1_wave_flow_50k_verification_075.md`
- **实跑报告产物**：`/Users/kael/.gemini/antigravity/brain/8fab1fa1-2dc3-4ba7-bf11-56b9be189851/scratch/planb_verify_bundle/wave_report.md` 与 `wave_report.json`
- **云端资源安全核验**：临时会话 `holly_planb_wave` 已通过 `colab stop` 干净销毁（`rc=0`），`colab sessions` 核对确认用户的 `gpu-l4-s-ass1a1-w8qi9e3j9lpr` 会话全程未受触碰。
