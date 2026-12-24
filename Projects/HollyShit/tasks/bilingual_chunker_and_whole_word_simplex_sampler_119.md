---
id: bilingual_chunker_and_whole_word_simplex_sampler_119
title: Phase 4 v4.5 双语分拍器与整词锁定重排采样器升级
status: completed
priority: high
tags:
- phase4
- v45
- bilingual
- sampler
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Phase 4 v4.5 双语分拍器与整词锁定重排采样器升级

## 任务目标与背景
Build Phase 4 v4.5 bilingual semantic-density micro-chunking & whole-word inference sampler upgrades (100% backward-compatible opt-in flags, zero parameter shape changes, strict #097 non-AR inside beat):
1. `model/phase4_v43_utf8_utils.py`:
   - Add `split_into_bilingual_micro_chunks` (CJK 10-12 tokens / ASCII-English whole-word 28-36 tokens, lossless, protects embedded Latin proper nouns inside Chinese clauses).
   - Add deterministic zero-network English lexicon (`model/data/en_lexicon_v45.txt.gz` + inflection normalization + verbatim prompt/context allowlist so proper nouns/acronyms/numbers like AAPL, Buggati, 2008 are never penalized) and `en_lexicon_penalty_weight` + `context_allowlist_texts` + `whole_word_lock` pass-through in `sample_simplex_best_of_k_p1`.
2. `model/phase4_v43_simplex_flow_cuda.py`:
   - Add opt-in `whole_word_lock: bool = False` in `_revisable_round_rerank` & `SimplexFlowBrocaV43.sample_batch_revisable` so ASCII word spans lock/unlock atomically across the 4 Mask-Predict rounds.
   - Add opt-in `boost_alnum_ptr: bool = False`, `ptr_loss_scale: float = 1.0`, and per-row `len_loss_weights: Optional[torch.Tensor] = None` in `SimplexFlowBrocaV43.compute_loss` to fix digit/acronym (`0-9`, `A-Z`) copy-gate suppression and enable dual sharp/coarse length weighting.
3. `tests/test_phase4_v45_bilingual_sampler.py`: comprehensive unit tests verifying losslessness, CJK/EN/mixed chunking, whole-word locking, lexicon penalty + allowlist, alnum pointer boost, `max_canvas_len=40` compatibility with frozen #098/v4.4 weights, and default backward compatibility.

Relevant KB:
- `~/.gemini/Projects/HollyShit/kb/left_brain_non_autoregressive_design_constraint_097.md`
- `~/.gemini/Projects/HollyShit/kb/phase4_v43_simplex_1p6m_graduation_098.md`
- `~/.gemini/Projects/HollyShit/kb/phase4_v44_coarse_left_brain_a1_118.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：合并后执行规范单测 `/Users/kael/workbench/HollyShit/.venv/bin/python -m unittest -v tests/test_phase4_v45_bilingual_sampler.py tests/test_phase4_v43_utf8_and_prod.py tests/test_phase4_v43_simplex_flow.py`，**17/17 PASS (`0.549s`, exit 0)**；词典 `model/data/en_lexicon_v45.txt.gz` 含 `234,889` 词（`718.4 KB`，冷加载 `33.3 ms`），13 个真实 v6 Jabberwocky 假词全检出，prompt/`a_ids` 专名白名单保护 `AAPL/Buggati/DeltaNet`，`max_canvas_len=40` 与 `#098`/`v4.4` 权重形状 100% 兼容。
2. **交付与环境流向**：已由 `merger` 合并至 `model/phase4_v43_utf8_utils.py`、`model/phase4_v43_simplex_flow_cuda.py`、新增 `model/data/en_lexicon_v45.txt.gz` 与 `tests/test_phase4_v45_bilingual_sampler.py`，待与 `#120` 一并提交推送至 `origin/main`。

- **Commit SHA**: `c6b21d6d20977ad8d79b2f168f75783f9a9bb7ec` (`origin/main`)
