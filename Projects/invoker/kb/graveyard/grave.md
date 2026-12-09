# The Graveyard (Negative Knowledge Index)

- [v2 评审否决的设计反模式（Soft Clamp 全局托底 / 无监督自由槽位 / 自评裁判）](rejected_designs_v2_review.md): 2026-11-21 设计评审中否决的三个反模式：softplus(c−f) 全局托底退化为常数向量；无监督自由竞争槽位塌缩为话题聚类；rel_jepa 同时挖数据与当裁判形成循环论证。
- [Layer-0 Multi-Gear Soft Prefix Non-Composability & Retirement](layer0_multigear_soft_prefix_non_composability.md): Why 1-of-N Layer-0 multi-gear soft prefixes failed orthogonal composability under softmax attention and were retired & archived into desktop zip.
- [Assistant-Only Prefill Steer Mask Breaks Cross-Layer Attitude Relay (#036)](assistant_only_prefill_mask_breaks_cross_layer_relay.md): Skipping prefill steering on user tokens (steer_prefill_mask_mode='assistant_only') breaks L20->L22->L24 cross-layer KV relay buildup and drops Oracle stance alignment from 0.70 to 0.40; always use 'exclude_spliced' instead.
