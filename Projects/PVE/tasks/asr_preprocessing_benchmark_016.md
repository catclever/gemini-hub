---
id: asr_preprocessing_benchmark_016
title: 儿童录音预处理与本地 ASR 模型 A/B/C 对比实验
status: completed
priority: medium
tags:
- asr
- benchmark
- audio
session: conversation://4b89695e-d8af-4aa4-96c1-9ec9cdf99e16
---

# 儿童录音预处理与本地 ASR 模型 A/B/C 对比实验

## 任务目标与背景
在 /Users/kael/Library/Services/PVE/asr-bench 建立独立实验目录，抽样 4 条真实儿童日常录音（2025/2026），对比 A(原片基线) / B(物理预处理: 90Hz高通+响度均衡+软限幅) / C(轻量16kHz AI降噪 GTCRN) 在 FunASR SeACo-Paraformer (带热词) 与 SenseVoice-Small 下的转写准确率、耗时与听感，为后续 PVE 本地部署提供选型依据。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（实测数据与对比证据）
- **运行命令**: `cd /Users/kael/Library/Services/PVE/asr-bench && .venv/bin/python run_bench.py`（exit 0，总耗时 1m20s，CPU 模式）
- **前置修复验证**（`dev` 子代理单次沙箱验证复用）：`py_compile` + macOS ARM64 `torch.nn.LSTM.forward` 局部 MKLDNN 绕过补丁（保留 SANM `DWConv1d` oneDNN 加速），`SMOKE_TEST_PASS` 零警告。
- **核心实测结果**（详单见 `asr-bench/outputs/report.md` 与 `asr-bench/outputs/results.json`）：
  1. **预处理胜出方案：`B_phys`（90Hz 4阶巴特沃斯高通 + 温和动态响度均衡 + 瞬态软限幅）**：RTF 仅 `0.0068`（~145x 实时），在 3/4 条样本上有效文字召回率显著高于原片 `A_raw`（141→159、75→86、251→278 字），救回多段轻声童声与背景句。
  2. **AI 神经降噪 (`C_ai_gtcrn`) 负向实证**：虽耗时低（RTF `0.039`），但会导致清晰语句失真（如“给我贴在身上”误识为“聊天神扇”）并吞掉轻声段（字数从 278 跌至 201、86 跌至 63），确认**不适合全量默认开启**。
  3. **模型对比**：`SeACo-Paraformer`（CPU RTF `0.025–0.033`，约 30–40x 实时）中文口语召回率显著优于 `SenseVoice-Small`（少识 25%–35% 字数）。
  4. **热词词表边界发现**：“祐”字不在 Paraformer 8404 常用词表内，热词需改用常用同音字（`佑佑`/`悠悠`）并结合检索层**拼音模糊搜索**。
  5. **双对话重叠验证**：`20261227163225.WAV` 实测确认常规单轨 ASR 会漏掉背景低声对话（幼儿园午睡段），需通过按需双轨分离（如 `MossFormer2-SS`）或精修模型补充。

### 2. 交付追踪
- 独立实验目录：`/Users/kael/Library/Services/PVE/asr-bench/`（含 `pyproject.toml`、`run_bench.py`、`samples/`、`models/gtcrn_simple.onnx`、`outputs/audio/`、`outputs/report.md`、`outputs/results.json`）。
