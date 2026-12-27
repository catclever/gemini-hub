# Knowledge Base Index

- [端侧非对称动态稀疏架构与任务自适应规律](asymmetric_sparsity_architecture.md): 端侧非对称动态稀疏核心架构、四条实验支线、任务自适应稀疏曲线规律与虚构文本评测规范。
- [Illmined 运维与实验执行手册 (Playbook)](playbook.md): 修正 Playbook 中 test_live_hf_checkpoint_smoke 的 unittest discover 调用方式（tests/ 无 __init__.py）。
- [Qwen3 结构化真剪枝实证铁律与校准规范](qwen3_structural_pruning_laws.md): Qwen3 结构化真剪枝三大实证铁律（BOS 注意力汇保护、残差 Putri 岭回归防过拟合、ChatML 非思考边界校准）与 MLX 64对齐 4-bit 落盘规范。
- [结构化剪枝帕累托对照、ABBA 配对测速与三档消融定论](pruning_pareto_and_ablation_findings.md): Qwen3-1.7B 防噪严格评测（500 HellaSwag / 16K PPL / Holdout ICL / ABBA 配对测速）、纯量化帕累托对照与三档剪枝消融实证定论。
- [Qwen3-8B 3D 物理剪枝与纯量化帕累托实证结论](qwen3_8b_pruning_empirical_verdict.md): Qwen3-8B 严格 5D 评测与 ABBA 配对测速帕累托实证结论：y_rms 离群值陷阱修复（PPL 24.85 -> 20.33）、纯 3-bit 量化 vs Training-free 结构剪枝的真实速度/质量分界及阶段二战略指引。
- [Apple Silicon MLX 无损 Suffix N-gram (PLD) 自投机实证结论](self_speculative_pld_apple_silicon_findings.md): Apple Silicon MLX 零开销 Suffix N-gram (PLD) 无损自投机 6 场景 ABBA 实证：代码重构 +19%~20%、RAG +6.5%~23.6%（二级火箭叠加达 ~1.35x-1.39x）、36/36 试验 0 FAIL，并确立 Metal 4-bit 并行验证 acc/hit>=2.0 盈亏平衡线与低复用场景边界。
- [Apple Silicon MLX L=5→L=6 qmm 内核悬崖与 PLD 最优默认参数定论](mlx_qmm_l6_cliff_and_pld_optimal_defaults.md): Apple Silicon MLX 4-bit qmm 的 L=5 (54.8ms) -> L=6 (101.1ms, +85%) 内核断崖铁律，以及固化 min_ngram=4 / max_draft_tokens=4 后 12/12 100% Bit-Exact、代码重构 +31.1% (70.5 tok/s) 与二级火箭 RAG 83.0 tok/s (~1.52x) 的终测定论。
- [Gemma-4-E4B-it 跨架构扩展实证（PLD、qmm 悬崖与 GeGLU FFN 剪枝）](gemma4_e4b_cross_arch_findings.md): Gemma-4-E4B-it 跨架构实证：L=5→L=6 qmm 悬崖 (+76%) 复现、BOS 强制依赖 (PPL 1659→127)、RotatingKVCache 环形污染 Bug 修复、PLD 高复用均值 1.292× (code_refactor 96.1 tok/s) 与 GeGLU FFN-25% 剪枝 5D 评测定论。
- [记忆空间动态虚室：Apple Silicon MLX 动态 KV Cache 稀疏驱逐实证定论](dynamic_kv_cache_sparsity_findings.md): Apple Silicon MLX 零量化免训练动态 KV Cache 稀疏驱逐 (kv_sparsity) 实证定论：Qwen3-8B 32K 省 3.59GB UMA (-80% KV) 并提速 3.15x、8K 虚构大海捞针 100% 满贯、20 轮长对话 Peak UMA 降 1.42GB 召回 88.9%，及 Gemma-4 SafeRotatingKVCache 泄漏修复。
- [权重空间动态虚室：流式满血读题与 64 对齐 4-bit 微专家按需驻留实证定论](streaming_contextual_expert_residency_findings.md): 权重空间动态虚室 (streaming_expert) 实证定论：64通道原生4-bit共激活分片+F_NOCACHE流式读题+alpha_l缩放+ChatML先验，Qwen3-8B Peak UMA降30.8%-35.6%、Decode+30%-41%、ICL 97.7%追平满血、8K双虚室3.46GB 100%召回3.49x提速，并确立代码/开放生成 keep>=0.75 与检索/问答 keep=0.55 的任务自适应分界。
- [PyTorch + CUDA 双虚室后端 (cuda_backend/) 架构与实测记录](cuda_backend_dual_emptiness_notes.md): PyTorch + CUDA 双虚室后端 cuda_backend/ 架构、本地 MPS 与真实 Colab T4 CUDA 验证结果（0.02 CU，全套 RC=0，pinned_cpu Prefill 较 disk_safetensors 快 5.9x）及 G4 启动处方。
- [PyTorch + CUDA 混合注意力适配层（Gemma-4 31B 与 Qwen3.5/3.8-27B）](cuda_backend_hybrid_adapters_notes.md): cuda_backend Gemma-4 31B 与 Qwen3.5/3.8-27B 混合注意力适配层架构、transformers 5.22.2 fp32 机器精度对齐（2.38e-7 至 2.18e-6）及 8 条上游关键实现细节。
