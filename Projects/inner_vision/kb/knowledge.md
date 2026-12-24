# Knowledge Base Index

- [方案 B：Model A LoRA 显存与掩码修复及远期对接 Cartridge 路线图](model_a_oom_fix_and_scheme_b_roadmap.md): 记录 inner_vision Model A Qwen3-8B LoRA 训练脚本的四处源码级 bug（24GB OOM、use_cache/input_require_grads、DataCollator 覆盖 -100 标签、alpha/r 配比）及先修好自身再远期对接 Cartridge 的路线图。
- [来自 invoker #056/#057 的免训练客观世界约束层对接契约与实证边界](world_constraint_runtime_handoff_from_invoker_057.md): 记录 invoker #056/#057 为 inner_vision worldviews.jsonl 交付的免训练三层世界约束运行时（WorldConstraintRuntime + WorldStateLedger + --play 试玩入口），以及实测诚实边界（Turns 1–4 降复读 4.5× 且精确拦截透支/禁忌；Turn 5 显式硬越狱仍需外层 Logit 屏蔽/硬重生成门禁）。
