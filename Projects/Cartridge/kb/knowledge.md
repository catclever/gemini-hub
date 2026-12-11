# Knowledge Base Index

- [LSA-Cartridge v2 双后端统一架构与卡带协议规范](v2_dual_backend_architecture.md): LSA-Cartridge v2 对称双后端（MLX + PyTorch/CUDA）核心架构规范：Qwen-Scope SAE 三级去偏切片、b_dec 中心化折叠、保残差 Soft Clamping 与两阶段 Top-128 KL 蒸馏协议（已移除 v1 卡带兼容）。
- [Cartridge 研发与测试运维手册 (Playbook)](playbook.md): Cartridge v2.6 标准环境管理、207 项全量单测、BookSoulLedger + Mode A/B forge.py 制卡总管线、胶囊两阶段炼囊及 play/compare/evaluate 运行手册。
- [Soft Prompt KL 蒸馏流形超球壳锚定规范](kl_manifold_sphere_anchoring.md): Stage B Top-K KL 蒸馏中必须设置 AdamW(weight_decay=0.0) 并启用保角超球壳信赖域投影 [(1-b)r_0, (1+b)r_0]，防止温度放大梯度导致 Soft Token 径向漂移。
- [方案 A：LSA-Cartridge v2.1 活体书魂卡带与上游母炉接入规范](scheme_a_v2_1_living_cartridge_spec.md): 定义方案 A（Cartridge v2.1 活体书魂卡带）架构、上游 Qwen3-8B 双层母炉资产路径、三项必改数学协议（b_dec 分流、双向逻辑、动态门槛敏化 theta_t）及四类卡带同炉混搭规格。
- [Instruct 基座 RLHF 大纲排版壳病灶与在线照准规（Alidade）破壳路线](rlhf_markdown_shell_and_opening_trajectory.md): 更新 Cartridge KB：定案以 invoker #018 在线语境门控照准规（Alidade）作为机身散文离合器，取代纯静态软提示词常驻方案，解决正交技术误伤与长对话 KV 稀释问题。
- [Cartridge v2.2 第 5 槽 bridges（纯双因子条件休眠插件）架构契约](dormant_synaptic_bridge_slot_spec.md): 定案 Cartridge 第 5 槽 bridges 架构契约：仅保留纯血双因子 A⊗B->C（砍除单因子 A->C 特例），支持 L12->L18 具象桥与 L15->L18 处境桥、同源层批量 GEMM 探头、平时 ppl_ratio=1.0000 短路及 Phase 1 单轮无状态边界。
- [第 5 槽原生炼桥工坊实测规律与潜空间概念覆写边界 (#012)](book_to_bridges_core_concept_findings.md): 记录 #012 原生炼桥工坊在 Qwen3-8B + Qwen-Scope W64K 上的实测结论：保留目标层 anchor_aliases、2x2 正交提纯、s_bridge 高置信 Top-K 冷启动锚点点火、L18 四槽边际限幅解挤，以及连续语义极性翻转（猴面包树）与跨界具象设定（火山热早点）的物理边界。
- [Cartridge v2.3「双引擎机身 × 四真槽卡带」终局正交架构宪章](two_engine_chassis_and_four_slot_charter.md): 定案 Cartridge v2.3「双引擎机身（Gearbox v2 + Afterglow）× 四真槽卡带（Style + Cognition + Attitude + Concepts）」终局正交架构：将跨轮余温下沉机身、保留常驻 Cognition 透镜、将条件价值态度移回 invoker 原研、第 4 槽聚焦棱镜切面+单轮即焚微胶囊。
- [槽 4 Concepts 真机 PoC (#018) 实证总结与 invoker 原研移交边界](slot4_concepts_poc_findings_and_invoker_handoff.md): 总结 Cartridge #018 乔治·韦斯莱真机 PoC 结果：冻结已验证的 Turn-Local 即焚微胶囊承载通路（ppl_ratio=1.0, 28/28单测, 0跨轮残留），揭示路由脆弱、排除词黑名单/仅扫最新轮断链、负向阶段盾幻觉与电报体误读 4 项缺口，正式暂缓 #011 并移交 invoker 原研。
- [Gearbox v2 Single-Clutch Runtime Update](gearbox_v2_single_clutch_contract.md): Updates Cartridge Gearbox v2 runtime contract from multi-gear 1-of-N to strict single pure-structure P_prose clutch (gearbox_v2_clutch).
- [Slot 4 Concepts v2 原子胶囊数据层规范与两阶段解耦炼囊架构 (#022)](slot4_concepts_v2_capsule_data_layer_spec.md): 定案 Slot 4 Concepts v2 原子胶囊数据层契约、两阶段解耦炼囊架构（world_base + 独立 persona_overlay）、粉红大象正向受限信念与 Linter 门禁规范，及移交 #011 的运行时实测边界。
- [Cartridge v2.4 制卡机制全链路技术规范（Card-Forging Mechanism SSOT）](card_forging_mechanism_v2_4.md): Cartridge v2.4 四真槽卡带制卡机制全链路技术规范（聚焦槽 1 Style、槽 2 Cognition、预留槽 3 Attitude 与槽 4 Concepts v2 解耦炼囊；机身部分另案演进暂不展开）。
- [Slot 3 Attitude 来源 1（全书四体裁正反双极）制卡数据层规范与实测规律 (#030)](slot3_attitude_route1_dual_pole_data_layer_spec.md): 定案 Slot 3 Attitude 来源 1（全书四体裁正反双极）制卡数据层规范、6 维真迹防剧透 Linter、纯客观 D_off 库，及《小王子》实采 94/94 真迹在 Qwen3-8B + invoker ValueTree + gemini-4-hydrogen 双轨盲评上的实证规律与移交 #028 约束。
- [BookSoulLedger 统一书魂母库协议与 Slot 2/3 双槽派生规范 (#034)](unified_book_soul_ledger_dual_slot_spec.md): 定案「读一遍书填满两个槽」BookSoulLedger v1 统一书魂母库契约、Slot 2/3 双投影规则、基于 #032 345 句《小王子》的零重挖扩量 Pack (LittlePrince_attitude_v2)，及 invoker 实载兼容边界。
- [Cartridge v2.6 零合成 Slot 2 × Slot 3 Value Forest 解耦共栖架构与实机验收规范 (#033)](slot2_slot3_v2_6_decoupled_cohab_spec.md): 定案 Cartridge v2.6 零合成 Slot 2 (#043/#046) × 零-SAE Slot 3 Value Forest / Token-0 (#049/#050 v2) 解耦共栖架构、Mode A/B 演进动因与实机表现对照、Manifest v2.6 硬校验及 Qwen3-8B 8-bit MLX 实机验收基线。
