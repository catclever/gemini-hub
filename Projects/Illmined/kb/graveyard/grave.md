# The Graveyard (Negative Knowledge Index)

- [稀疏推理三大死胡同：Delta 误差爆炸、Prefill 失忆与 UMA 伪换入](prefill_pruning_and_delta_sparsity.md): 严禁在 Decode 使用时序差分稀疏（滚雪球乱码）、严禁在 Prefill 高比例裁剪 MLP（上下文失忆）、严禁在 UMA 内存内做伪显存换入换出。
- [禁区：Training-Free 激进 3D 联合剪枝与 3D v1 产物边界](training_free_aggressive_3d_pruning_boundary.md): 严禁使用 Qwen3-8B 3D v1 产物及无恢复训练的激进 3D 联合剪枝（三重根因：y_rms 误剪浅末层、L30-32 连续删 3 层、0 训练硬叠三维）；同时界定 v2 修复版 + 恢复蒸馏/QLoRA 仍属未证伪边界。
- [禁区：密集 Qwen3-8B 上的 Training-Free 块跳过自投机（NO-GO）](training_free_block_skip_self_spec_nogo.md): 密集 Qwen3-8B 上 Training-Free 块跳过自投机 NO-GO 实证：跳块 30%-50% 时接受率从 0.559 断崖跌至 0.119（理想上限仍 <0.78x），叠加 Metal 4-bit 并行验证 beta(4)=1.62x，必须转向 c_draft <= 0.05 的零开销 PLD/Suffix-Ngram 或超小草稿。
