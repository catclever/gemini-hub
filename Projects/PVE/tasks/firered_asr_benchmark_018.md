---
id: firered_asr_benchmark_018
title: 补充 FireRedASR 中文识别与句级时间线横评实验
status: completed
priority: medium
tags:
- asr
- benchmark
- fireredasr
session: conversation://4b89695e-d8af-4aa4-96c1-9ec9cdf99e16
---

# 补充 FireRedASR 中文识别与句级时间线横评实验

## 任务目标与背景
在 /Users/kael/Library/Services/PVE/asr-bench 补充小红书开源 FireRedASR（FireRedASR2-AED / FireRedASR-AED-L）在相同 4 条 B_phys 样本上的句级时间线对比评测，与 Qwen3-ASR-1.7B 进行同口径横评。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（实测数据与对比证据）
- **运行命令**: `cd /Users/kael/Library/Services/PVE/asr-bench && .venv/bin/python run_bench_firered.py`（exit 0，CPU 模式，全套 `FireRedVAD` + `FireRedASR2-AED` + `FireRedPunc`）
- **产出文件**:
  - 评测报告：`asr-bench/outputs/report_firered.md`
  - 结构化数据：`asr-bench/outputs/results_firered.json`
  - SRT 字幕：`asr-bench/outputs/srt/*__firered2_aed.srt`（4 份）
- **与 `Qwen3-ASR-1.7B` 同口径横评结论**：
  1. **`FireRedASR2-AED` + `FireRedVAD` 强项**：声学裸听能力极强、抗噪与重叠恢复惊艳——`20261227163225.WAV` 几乎一字不差还原背景重叠对话（`叫女孩子...如果今天是在幼儿园...老师两点就叫你起来了`）和`在单位用就好了`；`20250814` 救回`爸爸我要看悠悠`、`多吃蔬菜`、`这手镯给妈妈`；`FireRedVAD` 切句明显优于 `FSMN-VAD`（11–17 段 vs 4–8 段），且原生带每句置信度 `conf`。
  2. **`FireRedASR2-AED` 短板**：不支持家庭上下文/热词引导（漏掉 `DHA` 变成`谁吃点谁`，`贴在身上` 听成`舔舔身上`，`20261227161207` 后半段较吵处漏字比 Qwen3 多：180 字 vs 233 字）；且官方推理仅支持 CUDA/CPU，纯 CPU RTF 为 `0.528–0.797`（比 Mac MPS 上的 `Qwen3-ASR-1.7B` 慢约 10 倍）。
  3. **架构组合最优解**：前端切分换用 **`FireRedVAD`**（极轻极准）+ 主力识别用 **`Qwen3-ASR-1.7B`**（快 10 倍、支持家庭上下文与后续 LoRA 微调）+ 疑难片段可按需叠加 `FireRedASR2-AED` 复核。

### 2. 交付追踪
- 仓库克隆：`asr-bench/vendor/FireRedASR2S`；脚本与依赖：`asr-bench/run_bench_firered.py`、`asr-bench/pyproject.toml`（新增 `kaldi-native-fbank`, `cn2an`）。
- 权重统一存放在系统 `MODELSCOPE_CACHE` (`/Users/kael/Library/XDG/data/ai-models/modelscope/models/xukaituo--FireRed*`)。
