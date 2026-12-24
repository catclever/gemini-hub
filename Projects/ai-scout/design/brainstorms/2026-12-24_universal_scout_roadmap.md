---
date: 2026-12-24
status: approved_direction
topic: 万能斥候 v2 演进蓝图 (Julia 统帅战术台 + CyberScout-4B 自训模型)
---

# 万能斥候 v2 演进蓝图 (2026-12-24)

## 1. 立项背景与初心回归
- **v0 遗产 (2026-04 ~ 05)**：单文件 Ruby 原型 (`scout.rb` + `idea.md`)，面向本地 Electron `.app` 拆解 `.asar`/`.pack` 并通过 `rg` 限流嗅探 URL Scheme / IPC / API，依赖云端 `kimi-k2.5`。
- **v2 升级愿景**：
  1. **能力扩维**：保留本地包内容逆向探索，扩展**网络信息/暗藏接口嗅探**与**运维日志故障侦察**（远期按需预留移动端静态拆包/流量分析接口，不强求全量实现）。
  2. **只递刀，不开火**：砍掉脆弱且越权的 GUI 自动代劳执行与宿主机直接写操作；斥候统一只做**只读侦察**，输出带原行证据链的**建议可执行命令卡 (Command Cards)**，交由统帅在终端战术台一键“御批开火”（如唤起浏览器、执行 `curl` 或 `ssh` 修复命令）。
  3. **零云端 API 依赖 + 自炼斥候模型**：彻底脱离昂贵云端 API，基于 `4B` 级纯文本/代码开源基座（首选 `Qwen3-4B` / `Qwen3.5`，备选 `Gemma 4 E4B`）微调专属斥候模型 `CyberScout-4B`。
  4. **纯血 Julia 前线底座 (`Scout.jl`)**：运行时、多重派发战术卡带、安全外部命令管道、轨迹录制器与常驻“统帅战术台” TUI/REPL 全部采用 Julia 构建。

## 2. 渐进演进阶段（每一步均可独立闭环停靠）
- **Phase 1 — `Scout.jl` 核心与扁平协议首航**：建立 Julia 环境、安全沙盒、扁平原生探针协议（消灭双重转义 JSON）、本地 `llama.cpp`/MLX 推理客户端与 `trajectories.jsonl` 自动录制器。
- **Phase 2 — `AppBundle` 祖传拆包卡带迁移**：用 Julia 多重派发重构 `.asar`/`.pack` + `Info.plist` 逆向嗅探，跑通首张建议命令卡。
- **Phase 3 — 统帅战术台 (Commander Tactical Console)**：基于 `Term.jl` / 自定义 REPL 或 TUI 构建常驻终端（消除 Julia JIT 冷启动延迟），支持情报审阅与快捷键开火。
- **Phase 4 — `CyberScout-4B` 兵工厂炼丹闭环**：在 `forge/` 下用验真脚本清洗实战/靶场轨迹，通过 Colab `Unsloth` (QLoRA SFT + 可验证奖励 GRPO) 炼出首版专属 GGUF/MLX 模型。
- **Phase 5 — `Web` 与 `Ops` 卡带按需扩展（远期随缘扩展移动端静态/HAR 分析）**。
