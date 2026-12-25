# The Graveyard (Negative Knowledge Index)

- [稀疏推理三大死胡同：Delta 误差爆炸、Prefill 失忆与 UMA 伪换入](prefill_pruning_and_delta_sparsity.md): 严禁在 Decode 使用时序差分稀疏（滚雪球乱码）、严禁在 Prefill 高比例裁剪 MLP（上下文失忆）、严禁在 UMA 内存内做伪显存换入换出。
- [禁区：Training-Free 激进 3D 联合剪枝与 3D v1 产物边界](training_free_aggressive_3d_pruning_boundary.md): 严禁使用 Qwen3-8B 3D v1 产物及无恢复训练的激进 3D 联合剪枝（三重根因：y_rms 误剪浅末层、L30-32 连续删 3 层、0 训练硬叠三维）；同时界定 v2 修复版 + 恢复蒸馏/QLoRA 仍属未证伪边界。
- [禁区：密集 Qwen3-8B 上的 Training-Free 块跳过自投机（NO-GO）](training_free_block_skip_self_spec_nogo.md): 密集 Qwen3-8B 上 Training-Free 块跳过自投机 NO-GO 实证：跳块 30%-50% 时接受率从 0.559 断崖跌至 0.119（理想上限仍 <0.78x），叠加 Metal 4-bit 并行验证 beta(4)=1.62x，必须转向 c_draft <= 0.05 的零开销 PLD/Suffix-Ngram 或超小草稿。
- [禁区：盲流式 KV 驱逐、延迟首次打分与 Prefill 全序列 logits 显存陷阱](blind_streaming_kv_eviction_and_prefill_logits_trap.md): 动态 KV 稀疏三大禁区：单轮盲捞针严禁使用无问题先验的 chunked_streaming（8B 召回 100%→16.7%）、多轮驱逐严禁超预算才首次打分、MLX Prefill 严禁滞留未切片全序列 logits 缓冲（吞噬 260–600MB 显存）。
- [禁区：流式微专家残血多轮 Prefill、代码/开放生成 keep<0.75 下界与无补偿直切](streaming_expert_multiturn_prefill_and_code_floor.md): 流式微专家按需驻留三大禁区：多轮新段落严禁在残血 MLP 上跑 Prefill（召回 100%→0%）、零上下文代码/推理/开放写作严禁低于 keep=0.75（keep=0.55 致代码语法碎裂与 4/6 复读）、严禁无 alpha_l 补偿与无 base_prior 短句直切。
