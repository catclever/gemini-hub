---
title: Universal Scout v2 核心架构规范 (Scout.jl + CyberScout-4B)
description: 万能斥候 v2 核心架构规范：纯血 Julia 运行时与统帅战术台 (Scout.jl)、只递刀不开火准则、扁平原生协议及 CyberScout-4B
  解耦微调闭环。
date: '2026-12-24'
---

## 1. 核心架构定调

`ai-scout` v2 采用 **“Julia 斥候运行时与统帅战术台 (`Scout.jl`) + 本地零成本专属小模型 (`CyberScout-4B`) + 离线解耦炼丹炉 (`forge/`)”** 三位一体架构。

### 最高交战准则：只递刀，不开火 (Recon-Only, Commander-Fires)
1. **斥候侧纯只读**：所有战术卡带（包逆向、网页/接口嗅探、运维日志排障）严禁直接修改宿主机/远端服务器状态，严禁自动接管用户浏览器执行有副作用操作。
2. **产出物标准化**：每次侦察收敛后输出结构化 **情报简报 (Intel Dossier)**，必须包含：
   - **原始证据锚点**（如 `source_file:line`、响应头/接口路径、日志原行切片，供程序自动验真防幻觉）；
   - **建议命令卡 (Command Cards)**（如 `open "orpheus://..."`、`open "https://..."`、`curl ...`、`ssh host "..."` 及风险分级）。
3. **统帅台开火**：用户在常驻的 **统帅战术台终端 (Commander Tactical Console)** 审阅情报卡后，通过快捷键一键唤起浏览器、复制或执行建议命令。

---

## 2. 模块边界与多重派发设计 (`Scout.jl`)

- **核心抽象类型**：
  - `abstract type AbstractTarget end`（如 `AppBundleTarget`, `WebTarget`, `OpsLogTarget`）
  - `abstract type AbstractProbe end`（如 `ArchiveExtractProbe`, `RipgrepProbe`, `PlistProbe`, `HttpSniffProbe`, `LogWindowProbe`）
- **安全与沙盒规范**：
  - 外部命令一律使用 Julia 原生 `Cmd` 字面量（`` `rg -n $pattern $sandbox` ``）与 `pipeline(...)`，严禁拼装 Shell 字符串。
  - 沙盒目录按运行实例隔离为 `/tmp/ai_scout_<run_id>`，`finally` 块仅回收当前 `run_id` 目录。
  - 单次探针返回严格执行上下文预算裁剪（默认单行上下文窗口截取 + 最大字符硬上限），保护 4B/8B 本地模型注意力。
- **常驻预热形态**：以常驻 REPL 战术模式（`REPLMaker.jl` + `Term.jl`）或事件驱动 TUI（`Tachikoma.jl`）作为主交互入口，消除 Julia TTFX / JIT 冷启动体感延迟。

---

## 3. 原生斥候通信协议与轨迹飞轮

1. **扁平交互协议**：废弃 v0 把大段 JSON 作为转义字符串塞入工具调用参数的做法；中间轮次仅发出扁平原子探针指令，收敛轮次直接输出受推理引擎语法锁（GBNF / JSON Schema）约束的结构化情报块。
2. **轨迹自动落盘**：`Scout.jl` 默认将每次侦察的 `(target_meta, probe_turns, final_dossier, verification_pass)` 追加写入 `trajectories.jsonl`。
3. **兵工厂解耦 (`forge/`)**：
   - 基座首选：**`Qwen3-4B` / `Qwen3.5` Dense**（备选 `Gemma 4 E4B`），无需视觉编码器累赘；
   - 训练侧仅在 `forge/` 维护独立 Python `Unsloth` 脚本（Colab GPU 运行 QLoRA SFT + 基于引证存在性校验的 GRPO），导出 `.gguf`（供 `llama.cpp`）与 MLX 4-bit 权重供 `Scout.jl` 通过本地 HTTP 流式调用。
