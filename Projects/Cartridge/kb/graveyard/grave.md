# The Graveyard (Negative Knowledge Index)

- [Cartridge v2 旧协议反模式（全局 softplus 托底 / 错减 b_dec / 仅调 c_t 水位）](v2_deprecated_softplus_and_b_dec_fold.md): 记录 Cartridge v2 中已被 Invoker #005/#012 实证推翻的三条旧实现假设（盲减 b_dec、全局 softplus_floor、仅靠微弱 c_t 留痕），防止回滚或重复踩坑。
- [Slot 2 × Slot 3 v2.6 共栖与制卡已证伪禁区 (#033)](v2_6_slot2_slot3_cohab_pitfalls.md): 禁止回退旧 SAE Slot 2、将文学/`sieved_neutral`压入死区、在 L20/22 裸叠 Slot 2×3，以及 Hook 遗漏 TurnProbeIsolationSpec 字典归一化。
- [Slot 4 灰区半透明偏置默认化、焦点污染、无索引兜底放松与长度惩罚禁区 (#041 / invoker #054)](slot4_grayzone_bias_zero_prior_cliff_and_focus_leak.md): 严禁将 #041 PoC 的 bias=-1.5 或 [0.35,0.50) 灰区半透明偏置设为 Cartridge Slot 4 默认门控（高先验 IP 50–75% 半截幻觉+33–67% 强同名泄漏，零先验世界撞失明悬崖）；同步封禁灰区写焦点槽 (F0/F2)、放松无索引 wp>=0.65 兜底及 eta>0 对数长度惩罚（承接 invoker #054 双层裁判定案）。
- [书魂对话（无 OOC 场景）下禁用 Chassis ISM 视角阀 (#056)](ism_hurts_book_soul_dialogue_without_ooc.md): 记录 Cartridge 书魂对话（无 OOC 场景）下 #056 Chassis ISM 视角阀的实证净负收益（Cartridge token_rep4 2.7x、前提篡改、排比回环，及上游 #055 L2 vs Base 从净胜翻净负），明确禁止再接。
