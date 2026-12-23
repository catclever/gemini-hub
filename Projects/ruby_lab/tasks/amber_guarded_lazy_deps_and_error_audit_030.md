---
id: amber_guarded_lazy_deps_and_error_audit_030
title: Amber 1.0 支持条件门控惰性依赖防 LLM 预触发烧 Token 与策略异常审计
status: completed
priority: medium
tags:
- amber
- rule_engine
- llm_cost
- observability
- psy_garden
session: conversation://f61b03be-0b67-46ec-8b95-cfc41dea6c02
---

# Amber 1.0 支持条件门控惰性依赖防 LLM 预触发烧 Token 与策略异常审计

## 任务目标与背景
在《心灵花园 (psy_garden)》接入 `amber` 1.0 规则引擎的源码审计中，发现 2 项针对昂贵依赖（如 LLM 调用、外部 API）的工程陷阱，需优化策略调度与错误可观测性：

### 问题 1：`DependencySpy#condition` 与 `solve_node` Race All 导致的昂贵依赖预触发（LLM 烧 Token）
- **根因定位**：
  - `amber/lib/amber/rules.rb:192-194`：`DependencySpy#condition` 在注册 dry-run 时强制 `yield` 捕获 `condition` 块内全部依赖；
  - `amber/lib/amber/engine.rb:66-76`：`solve_node` 对同一 key 下注册的所有策略并发预取全部 `strategy[:deps]`，之后才执行策略体内的 `condition(...)` 判断。
- **后果**：若同一 key 下高优先级策略是低成本短路（如 `condition(in_silent_mode?)` / `priority: 100`），低优先级策略依赖了昂贵的 `:llm_judge_result`（`priority: 10`），哪怕高优先级命中短路，引擎仍会提前并发把低优先级策略的 LLM 请求打出去白烧费用。
- **改进方向**：
  - 支持「条件前置门控（guard / lazy_deps）」或「按静态声明优先级分层求值 / 高优命中短路」机制，确保被 `condition` 门控的昂贵依赖只在门控通过且确实需要求值时才触发，同时保留 `Amber.graph` 静态依赖图可见性。

### 问题 2：`solve_node` 中 `rescue => e` 静默吞掉策略异常
- **根因定位**：`amber/lib/amber/engine.rb:90-91` 在策略执行出错时直接 `rescue => e` 并返回 `Amber::Result.new(nil, priority: -1)`，既不写入 `@audit_log`，也不区分业务跳过与真实网络/LLM/代码异常。
- **改进方向**：将策略异常记录进 `@audit_log`（含 rule key、exception class/message），并提供可配置的 strict/debug 模式在开发与实验期显式暴露异常。

*(跨项目来源上下文：由 `psy_garden` 接入 `ruby_lab/amber` 方案评审发现并派发。)*

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 实施要点（已落地）
1. **错误体系与全局配置 (`amber/lib/amber.rb`)**：
   - 新增 `Amber::MissingDataError`、`Amber::AmbiguityError`（修复原有未定义常量隐患）、`Amber::CycleError`（均继承 `Amber::Error`）。
   - 新增 `Amber::Configuration`、`Amber.config`、`Amber.configure` 与 `Amber.reset_config!`（默认 `strict: false`, `debug: false`, `logger: nil`）。
2. **条件门控惰性依赖与静态优先级捕获 (`amber/lib/amber/rules.rb`)**：
   - `DependencySpy` 按 `condition` 嵌套深度区分 `eager_deps`（外层及条件判断依赖）与 `lazy_deps`（`condition` 块内依赖），并在 `emit` 时捕获静态优先级或标记动态优先级。
   - `Amber::Rules.register(name, priority: nil, guard: nil, lazy_deps: [], &block)` 向后兼容扩展，支持显式 `priority:`、前置 `guard:`（Symbol / Proc）与 `lazy_deps:`；未显式声明 `priority:` 时仅在 dry-run 无异常、无动态优先级且 AST 检测无围绕 `emit` 的 Ruby 分支时自动推断静态优先级。
   - 新增 `Amber::Rules.clear!`；`Amber.graph`（DOT）、`to_graph_json` 与 `Amber.check!` 完整保留所有 eager / guard / lazy 依赖可见性与循环检测（DOT 中惰性/门控依赖标为 `[style=dotted, label="lazy"]`）。
3. **优先级分层短路、线程安全记忆化与异常审计 (`amber/lib/amber/engine.rb`)**：
   - `Engine#solve_node` 将策略划分为动态优先级组与按静态优先级降序排列的分层批次：同层并发求值，一旦已命中有效结果的最高优先级严格大于下一层静态优先级即刻短路，低优策略及其昂贵依赖（如 LLM）零触发。
   - `fetch_promise` 引入 `@memo_mutex` 单飞记忆化与输入事实快路径；`ExecutionContext#method_missing` 改用 `@engine.resolvable?(name)` 直接透传惰性依赖真实异常，不再吞掉 `RuntimeError`。
   - 策略异常以线程安全且按 `e.object_id` 去重的方式写入 `@audit_log`（含 `rule`, `type: :error`, `error_class`, `error_message`, `exception`, `backtrace`, `strategy_index` 及向后兼容的 `failure: Amber::Failure`），并提供 `error_log` / `rejection_log`；干净的业务跳过（`condition(false)` / `guard` 为假）不污染审计日志。
   - 支持 `Amber::Engine.new(ctx, strict: true/false, debug: true/false, logger: ...)`，开发/实验期可显式抛出或日志告警策略异常。

## 验证结论
- **质量与功能验证**（复用 PVE 远程 `dev` 代理实测结果）：
  - `cd /root/Projects/ruby_lab/amber && bundle exec ruby test/run_tests.rb` → **11 tests, 11 passed, 0 failed**（exit code 0，覆盖 `condition` 单层/嵌套惰性门控、`calculate` 惰性预取、高优短路零 LLM 触发、显式 `guard:`/`lazy_deps:`、静态图与循环检测、同层并发与单飞记忆化、`AmbiguityError`、动态优先级防误跳过、异常审计/业务跳过/显式拒绝区分、`strict`/`debug` 模式及 `examples/complex/rules.rb` 4 组 Demo 回归）。
  - `cd /root/Projects/ruby_lab/amber && bundle exec ruby examples/cycle_check.rb` → **exit code 0**。
- **交付与环境流向**：
  - PVE 独立仓库 `/root/Projects/ruby_lab/amber`（分支 `master`）已提交：`bdbe08a0104847ec59609d62ec19a7e159e441ba`（`feat(amber): support guarded lazy deps, priority-tiered short-circuiting, and error audit/strict mode`），并通过 Mutagen（`ruby-lab`）双向同步至 Mac 本地工作区。

- **GitHub 推送与归档闭环**：
  - 看板状态已推进为 `completed`（验收通过）。
  - 发现 Mac 本地 `amber` 仓库挂载了真实 GitHub 远端 `https://github.com/catclever/amber.git`（PVE 端独立 `master` 仓库无 remote）：已先快进合入远端新增提交 `994e25f`（`chore(license): add MIT-NC license`），再提交本次 6 个文件生成 `cb14ee6`（`feat(amber): support guarded lazy deps, priority-tiered short-circuiting, and error audit/strict mode`）并推送至 `origin/main`。

- **Git 拓扑收尾（方案 A，已确认）**：
  - 已丢弃 PVE 独有实验分支 `archive/amber-2.0-draft` 并删除 `/root/Projects/ruby_lab/amber/.git`（`PVE_GIT_REMOVED_OK`），统一以 Mac 本地 `main`（`origin` → `https://github.com/catclever/amber.git` @ `cb14ee6`）为唯一 Git 源。
  - 已同步更新 `IRON_RULES.md`、`git_status.md` 与 `kb/amber_framework.md`。
