---
id: asr_llm_timeline_benchmark_017
title: 新一代 Audio-LLM (Qwen3-ASR / Fun-ASR-Nano) 句级时间线对比实验
status: completed
priority: medium
tags:
- asr
- benchmark
- qwen3-asr
- fun-asr-nano
session: conversation://4b89695e-d8af-4aa4-96c1-9ec9cdf99e16
---

# 新一代 Audio-LLM (Qwen3-ASR / Fun-ASR-Nano) 句级时间线对比实验

## 任务目标与背景
在 /Users/kael/Library/Services/PVE/asr-bench 扩展评测脚本，使用更细粒度按句时间线切分（VAD 句级切分 + 时间戳），对比新一代 Audio-LLM 开源模型 Qwen3-ASR (0.6B/1.7B) 与 Fun-ASR-Nano 在 4 条真实儿童录音样本（B_phys 物理预处理）上的识别准确率、童声与上下文纠错能力及运行速度。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（实测证据与对比结论）
- **运行命令**: `cd /Users/kael/Library/Services/PVE/asr-bench && .venv/bin/python run_bench_llm.py`（exit 0，耗时 1m33s，Apple Silicon MPS `bfloat16`，修复分片临时文件命名冲突后全量 4 条样本干净复跑）
- **产出文件**:
  - 句级时间线对比报告：`asr-bench/outputs/report_llm_timeline.md`
  - 结构化结果：`asr-bench/outputs/results_llm_timeline.json`
  - 标准字幕文件：`asr-bench/outputs/srt/*.srt`（12 份，4 样本 × 3 模型）
- **核心评测结论**：
  1. **🏆 绝对胜出：`Qwen3-ASR-1.7B` + `Qwen3-ForcedAligner-0.6B`**：
     - 相比上轮 `Paraformer` 发生**代际跃升**，从“光看文字只能靠猜”直接跨级到“不听原音也能顺畅看懂 90%+”：准确识别出 `这里我的家里面黑不黑`、`DHA`（旧模型错成甜水）、`进来坐`（旧模型错成听关注）、`阿妈过来看一下，佑佑没大便`、`又又不是鼻子就是嘴巴`，且连 `20261227163225.WAV` 中的**背景双对话重叠（幼儿园老师两点叫起床）**也成功捞回。
     - 速度：Apple Silicon MPS 下 RTF **`0.061–0.070`**（~15x 实时，428h 存量在 Mac 上约 28 小时可全量跑完）。
     - 句级时间线拆分：`FSMN-VAD (450ms)` + `Qwen3-ForcedAligner-0.6B` 将每条 43–83s 录音拆成 10–27 条精确到 0.1s 的独立句段并生成 `.srt`。
  2. **🥈 轻量次选：`Qwen3-ASR-0.6B`**（RTF `0.042–0.049`，~22x 实时，且能严格输出 `祐祐`），但噪声下精度明显弱于 `1.7B`（如“贴在身上”→“听下声声”、“DHA”→“第二谁”）。
  3. **❌ 淘汰：`Fun-ASR-Nano-2512`**：在噪声/童声段触发严重无限复读幻觉（`不要不要...` 重复数百次）及异常幻觉词，且漏句严重。

### 2. 交付追踪
- 脚本与依赖更新：`asr-bench/pyproject.toml`（新增 `qwen-asr>=0.0.6`, `accelerate>=1.0.0`）、`asr-bench/run_bench_llm.py`。
- 模型统一缓存于系统 `MODELSCOPE_CACHE` (`/Users/kael/Library/XDG/data/ai-models/modelscope/models`)。
