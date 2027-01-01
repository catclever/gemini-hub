---
id: asr_combo_and_cpu_bench_019
title: FireRedVAD + Qwen3-ASR-1.7B 组合效果与纯 CPU 速度实测
status: completed
priority: medium
tags:
- asr
- benchmark
- fireredvad
- qwen3-asr
- cpu
session: conversation://4b89695e-d8af-4aa4-96c1-9ec9cdf99e16
---

# FireRedVAD + Qwen3-ASR-1.7B 组合效果与纯 CPU 速度实测

## 任务目标与背景
在 /Users/kael/Library/Services/PVE/asr-bench 评测最优组合「B_phys + FireRedVAD + Qwen3-ASR-1.7B + Qwen3-ForcedAligner」在 4 条真实录音上的句级时间线识别效果，并限制 4 CPU 线程实测 Qwen3-ASR-1.7B / 0.6B 与 Aligner 的纯 CPU RTF 及内存占用，精确推算 PVE (i7-1165G7 / 24GB RAM) 每日增量耗时。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（实测数据与关键发现）
- **运行命令**: `cd /Users/kael/Library/Services/PVE/asr-bench && .venv/bin/python run_bench_combo.py`（exit 0，总耗时 4m12s）
- **产出文件**:
  - 组合与 CPU 实测报告：`asr-bench/outputs/report_combo.md`
  - 结构化数据：`asr-bench/outputs/results_combo.json`
  - SRT 字幕：`asr-bench/outputs/srt/*__fireredvad_qwen3_1.7b.srt`（4 份）
- **核心实测结果**：
  1. **`FireRedVAD + Qwen3-ASR-1.7B` 效果达到目前最高综合水平**：`FireRedVAD` 切句（CPU RTF `0.0017–0.0021`，~550x 实时）显著提升短句与重叠召回——首次准确听出 `大家小便一下`、`哎，手又放嘴巴`、`就是五G`、`爸爸，我在这里的木地板是吧`、`不要张嘴巴呀`，且救回 `20261227163225` 开头背景幼儿园重叠段（204 字追平 `FireRedASR2-AED`，`20261227161207` 达 241 字最高分）。
  2. **暴露并定位工程避坑点**：当 `FireRedVAD` 切出 <0.8s 的极短纯噪声段且 `context` 为长句时，`Qwen3-ASR-1.7B` 会复读 `context` 提示词（见 `20260101132714` 结尾 `00:43.0`）。生产管线需改为简短词表 + 过滤 `<0.4s` 碎片 + 语速上限与 Prompt 重复度护栏。
  3. **4 线程纯 CPU 压测（模拟 PVE 4C i7-1165G7）与内存**：
     - `FireRedVAD`: RTF `0.0017`（1h 录音 ≈ 6 秒，`<0.3 GB`）
     - `Qwen3-ASR-1.7B (CPU bf16)`: RTF `2.058`（1h 录音 ≈ 2.1h，PVE i7 预计 2.5–3.5h，RSS `4.96 GB`）
     - `Qwen3-ASR-0.6B (CPU bf16)`: RTF `1.178`（1h 录音 ≈ 1.2h，RSS `2.50 GB`）
     - `Qwen3-ForcedAligner-0.6B (CPU bf16)`: RTF `1.050`（RSS `2.47 GB`）——因 `FireRedVAD` 本身已切至 2–4s 句级，PVE 日常管线可直接省去 Aligner，省掉 1/3 耗时与 2.5GB 内存。
  4. **算力分工定型**：428h 历史存量由 Apple Silicon Mac (MPS RTF `0.09–0.15`，约 2 天洗完) 一次性跑完入库；PVE (24GB RAM) 专注 24/7 存储、Web 检索及每晚 ~1h 日常增量（夜里 2–3h 自动跑完）。

### 2. 交付追踪
- 脚本与结果：`asr-bench/run_bench_combo.py`、`asr-bench/outputs/report_combo.md`、`asr-bench/outputs/results_combo.json`、`asr-bench/outputs/srt/*__fireredvad_qwen3_1.7b.srt`。
