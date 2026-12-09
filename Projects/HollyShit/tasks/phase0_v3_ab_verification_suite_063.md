---
id: phase0_v3_ab_verification_suite_063
title: Phase 0 v2 vs v3 四维流形审计与球面漫游对比验证套件
status: completed
completed_at: 2026-12-02T14:26:33.615Z
priority: high
tags:
- phase0-v3
- evaluation
- manifold-audit
session: ce5e032f-64e2-4311-974a-55cddb715c0d
---

## 任务目标
构建独立、零侵入的 Phase 0 v2 vs Phase 0 v3 全维度对比体检与语义漫游验证脚本 `evals/verify_phase0_v3_ab.py`，利用本地缓存的第 0 号五师分块 (`embs/catclever/emb_npy/*_0000000_0500000.npz`，50万句) 与对齐文本语料 (`data/Basic_ZH/chunked_mixed_omni.parquet`)，对旧版 `checkpoints/p0_v2_step_202913` 与新版 Phase 0 v3 检查点进行硬指标审计与直观句子级检索检阅。

## 核心实现要求
1. **双版本兼容加载**：基于 PyTorch (`model/adapter_cuda.py:SensoryFuserCUDA`, `model/god_encoder_cuda.py:GodEncoderCUDA`, `MultiViewReconstructionHeadsCUDA`) 兼容加载 `.safetensors` / `.pt` 权重：
   - `--v2_ckpt` (默认若存在则加载 `checkpoints/p0_v2_step_202913`，`sphere_scale=False`)；
   - `--v3_ckpt` (可选，加载 Phase 0 v3 目录，`sphere_scale=True`，若含 `recon_heads.pt` 则一并加载用于沿途五师逆向重构余弦评测；支持自动发现目录内最新子目录或直接指向检查点目录)。
   - 支持单边运行（仅有 `--v2_ckpt` 或仅有 `--v3_ckpt`）或双边同屏对比表格打印。
2. **四维验证套件**：
   - **[维度 1] `#055` 几何与白化语义审计**：计算有效维度 Participation Ratio (`PR`)、首主成分方差占比 (`PC1%`)、球面模长分布、原始及 PCA/ZCA 白化后与 5 大教师（特别是 `bge`, `qwen`）的成对余弦 Spearman 秩相关、相邻上下文子句判别 `AdjAUC` 与 `Next-Clause Top-1` 检索率。
   - **[维度 2] 50k~100k 真实语料库「球面测地线漫游 (SLERP 插值检索)」无空洞实测**：在构建的真实语料检索池上，选取多组跨主题真实句子对 $A \to B$ 做 $S$ 步球面线性插值 (SLERP)，打印每一步在检索池中的 Top-3 最近邻真实句子、最近邻余弦（监测 $\alpha=0.5$ 中点是否塌陷）以及（若有 `recon_heads`）五师逆向重构平均余弦。若运行环境无 Parquet 文本（`--no_text` 或文件不可读），优雅降级打印样本全局索引与几何数值，绝不崩溃。
   - **[维度 3]「真语义 vs 字形词袋」反作弊检索对比**：从语料池中自动筛选“高教师语义相似但低字符重合度（换说法近义句）”正例对与“高字符重合但低教师语义相似”干扰池，对比 `v2` 与 `v3` 的检索 Top-1 / Top-5 命中率及真实句子案例展示。
   - **[维度 4] 单师盲测 / 残缺模态拓扑对齐**：测试单喂 `bge`、单喂 `qwen` 等单一教师通道进入 `GodEncoder` 后与五师融合均值 `z_god` 的余弦一致性及跨通道检索 Top-1 准确率。
3. **参考知识卡片**：
   - `~/.gemini/Projects/HollyShit/kb/z_space_source_semantic_audit_055.md`
   - `~/.gemini/Projects/HollyShit/kb/phase0_v3_to_phase5_v5_implementation_and_runbook.md`
   - `~/.gemini/Projects/HollyShit/kb/pytorch_amp_fp16_and_mps_layernorm_gotchas.md`

## 验证计划
- 语法检查：`.venv/bin/python3 -m py_compile evals/verify_phase0_v3_ab.py`
- 沙箱实测：使用本地真实 5 师分块 `embs/catclever/emb_npy` + `checkpoints/p0_v2_step_202913` 及构造的临时 v3 格式检查点在沙箱内完整跑通单边与双边对比流程。

## 验证结论
1. **质量验证（复用 `dev` 单次测试证据）**：
   - 字节码编译：`.venv/bin/python3 -m py_compile evals/verify_phase0_v3_ab.py`（退出码 `0`）。
   - 真实数据基准验证：`.venv/bin/python3 evals/verify_phase0_v3_ab.py --v2_ckpt checkpoints/p0_v2_step_202913 --pool_size 10000 --no_text` 在 Apple MPS 上 1.1s 完成，复现旧版 Phase 0 v2 基线（`PR = 21.03`、`Whitened Spearman vs BGE = 0.1876`、`Whitened Spearman vs Qwen = 0.0979`、200-way 单师盲测均值 `30.80%`）。
   - 双边联调与边界自测：端到端验证 `--v2_ckpt` + `--v3_ckpt` 父目录自动解析（含 `recon_heads.pt`、`next_clause_head.pt`）、中文标点剥离后的维度 3 反词袋近义句辨析（40/40 严格查询通过）、JSON 报告导出及缺失 Parquet 时的优雅回退（退出码 `0`）。
2. **交付痕迹**：
   - 已合并落地正式评测脚本 `evals/verify_phase0_v3_ab.py`（2,191 行），待用户 Colab 刷盘同步真实 `p0_v3` 检查点后执行实测对比验收。
