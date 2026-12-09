---
id: probe_causal_llm_teacher_compositional_meaning_078
title: 原生因果 LLM 老师组合语义诊断（PromptEOL vs 检索教师）
status: completed
priority: medium
tags:
- diagnostic
- sentence-vector
- teacher
session: 6e45ffe9-30c2-4d54-88b7-3eefd7da8f9a
---

# 原生因果 LLM 老师组合语义诊断（PromptEOL vs 检索教师）

## 任务目标与背景
目标：用 #077 同一套人工核对测试集（T1a 被动 / T1b 把字 / T2 双重否定 / T3 换词改写 / T4 互换+改写 + 校准组），零训练地检验原生因果语言模型（Qwen2.5-7B / Qwen2.5-7B-Instruct / Qwen3-8B / Qwen2.5-0.5B）的提示隐状态（PromptEOL）能否分辨语义角色与双重否定，并与 bge-large-zh-v1.5 / gte-large-zh 检索教师对比。若原生 LLM 也过不了，则放弃『因果 LLM 当语义老师』路线。脚本由 dev 在 scratch 编写，主代理在主窗口经用户批准读取本机 HF 缓存运行。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- 质量验证：dev 空跑 `probe_078.py --dry_run --max_corpus 20` 通过；主代理实跑 `.venv/bin/python .../probe_078.py --max_corpus 400 --models Qwen/Qwen2.5-0.5B,BAAI/bge-large-zh-v1.5,thenlper/gte-large-zh,Qwen/Qwen2.5-7B,Qwen/Qwen2.5-7B-Instruct,Qwen/Qwen3-8B`（MPS bf16，438s，exit 2 仅因 Qwen2.5-7B base 本机缓存无权重文件，已 `find` 确认只有 tokenizer/config）。
- 角色：所有模型 T1a ≤ 6/14、T4 ≤ 8/14，无人通过。双重否定：bge 14/14、gte 13/14、Qwen2.5-7B-Instruct prompteol_zh 12/14，P1 学生（#077）1/14。
- 结论已记入 `kb/causal_llm_teacher_compositional_probe_078.md`。
- 交付：纯诊断，未改仓库文件。
