---
id: julia_scout_core_and_protocol_002
title: 搭建 Scout.jl 核心运行时、扁平斥候协议与轨迹录制器
status: in_review
priority: high
tags:
- phase1
- julia
- core
- protocol
session: conversation://631a9d8e-c911-4fed-ae1f-7e172593df0b
---

# 搭建 Scout.jl 核心运行时、扁平斥候协议与轨迹录制器

## 任务目标与背景
初始化 Julia 项目虚拟环境 (Project.toml)，实现实例级安全沙盒 (/tmp/ai_scout_<run_id>)、原生 Cmd 防注入管道、上下文预算限流器、扁平原生探针通信协议（直连本地 llama.cpp / MLX OpenAI 兼容或原生接口，彻底废除工具参数双重转义 JSON）以及 trajectories.jsonl 自动轨迹录制器；同时将旧版 Ruby v0 原型归档至 legacy/。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 交付物清单
- Julia 项目配置：`Project.toml` (`HTTP v2.18.0`, `JSON3 v1.14.4`, `Dates`, `UUIDs`, `Test`) 与 `Manifest.toml`
- 核心模块 (`src/`)：`Scout.jl`, `types.jl`, `sandbox.jl`, `budget.jl`, `protocol.jl`, `client.jl`, `trajectory.jl`, `runner.jl`
- 离线单测套件：`test/runtests.jl`
- 旧版归档：v0 Ruby 原型 7 个文件已无损归档至 `legacy/v0_ruby/`（`llm.yml` 原地保留且被 `.gitignore` 忽略）

## 验证结论
- **质量与功能验证**：执行 `julia --project=/Users/kael/Projects/ai-scout -e 'using Pkg; Pkg.test()'`，12 个包预编译零报错，离线单测结果 `Scout.jl Core Runtime & Protocol | 142 / 142 passed (6.1s)`，退出码 `0`（完整覆盖实例级沙盒隔离、原生 `Cmd` 命令防注入与超时控制、UTF-8 中文/Emoji 安全截断、扁平原生协议 JSON/XML/`<think>` 容错解析、以及 `MockLLMClient` 端到端取证校验与 `trajectories.jsonl` 读写闭环）。
- **交付与环境流向**：代码已由 `merger` 合并至 `/Users/kael/Projects/ai-scout/`，任务状态已推进至 `in_review` 等待殿下/公主验收（`dev` 子代理挂起待命，验收后自动归档为 `completed`）。
