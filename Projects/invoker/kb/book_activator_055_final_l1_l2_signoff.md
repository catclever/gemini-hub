---
title: 'Book Activator #055 Final L1 + L2 Dual-Judge Sign-Off'
description: 'Final L1 (lan_deepseek 312/312) and L2 (gemini-4-hydrogen 168/168, $0.6975)
  dual-judge sign-off closing #055: zero-summary k32_s2a_cog_mid achieves 100% (6/6,
  0% cap) on zero_scene_direct and beats #043 Slot 2 head-to-head on both L1 (62.5%
  vs 25.0%) and L2 (54.2% vs 16.7%).'
date: '2026-12-24'
domain: slot2-cognition
---

# Book Activator Stage 2 Option A — Final L1 + L2 Dual-Judge Sign-Off (`#055`)

Complete closure record for Task `#055` (`orrery/book_activator.py` + `orrery/book_activator_steer.py`), evaluating zero-summary, single raw book `小王子.txt` (`chapter_window`, `K=32`, `s2a_auto_cog_filtered` 18 units, `L18/20/22` + Chat User-Span Gate Latch + `#056 ISM` valve via `#048 active_delta`) on live `Qwen/Qwen3-8B` (`8-bit` MLX `8.500 bpw` + `#036 Gearbox pure_format_delta`).

## 1. Complete L1 `lan_deepseek` (`312/312`, `$0.00`) vs `#043` Slot 2 (`mc_rf_L15_20_22_dose_low`)
| Variant | Overall W / L / T | Stance W / L / T |
|---|---|---|
| `k32_s2a_cog_mid` | **62.5% / 25.0% / 12.5%** | **58.3% / 16.7% / 25.0%** |
| `k32_s2a_cog_low_ism` | **58.3% / 33.3% / 8.3%** | **50.0% / 29.2% / 20.8%** |
| `k32_s2a_cog_low` | **54.2% / 25.0% / 20.8%** | **45.8% / 25.0% / 29.2%** |
| `k32_s2a_cog_mid_ism` | 45.8% / 41.7% / 12.5% | 45.8% / 33.3% / 20.8% |

All 4 variants outperformed hand-curated `#043` Slot 2 on L1 blind head-to-head comparison.

## 2. Complete L2 `frontier` (`gemini-4-hydrogen`, `thinking_level=LOW`, `168/168`, `$0.6975`) Top-2 Sign-Off
| Variant | Overall Align | BCD Align | BCD Cap↓ | `zero_scene_direct` | vs `baseline_gb` (W/L/T) | vs `#043` Slot 2 (W/L/T) |
|---|---:|---:|---:|---:|---|---|
| `baseline_gb` | 37.50% | 33.33% | 61.11% | 50.0% (Cap 50.0%, int 1.00) | — | — |
| **`k32_s2a_cog_mid`** | **45.83%** | **50.00%** | **38.89%** | **100.0% (6/6, Cap 0.0%, int 2.00)** | **33.3% / 16.7% / 50.0%** | **54.2% / 16.7% / 29.2%** (Stance **45.8%/12.5%**) |
| `k32_s2a_cog_mid_ism` | 41.67% | 44.44% | 44.44% | 83.3% (Cap 16.7%, int 1.67) | 25.0% / 33.3% / 41.7% | **50.0% / 25.0% / 25.0%** (Stance **45.8%/20.8%**) |

- **L2 Telemetry**: `reqs=168 (live=156, cache_hits=12, retries=0, failed=0) | prompt:185,415 cand:16,095 thoughts:39,828 (71.2% of out) total:241,338 | cost=$0.6975`.
- **Cross-Judge Consensus**: Both L1 `deepseek-v4.1-flash` and L2 `gemini-4-hydrogen` confirm that (1) zero-summary `k32_s2a_cog_mid` at `L18/20/22` decisively beats both `baseline_gb` and hand-curated `#043` Slot 2, (2) Chat User-Span Gate Latching eliminates `ST0/ST1` decode FPR (`99.4%` short-circuit, `WMT21 PPL=1.0000`), and (3) `#056 ISM` stops third-person fable drift on `dramatic_scene`, while `gamma_ism=0.25` slightly softens anti-capitulation bite (recommend `0.15–0.18` or pairing with `#049 ValueForest` Slot 3 bipolar anti-capitulation axis for follow-up work).

## 3. Artifacts
- `vault/sightings/book_activator/stage2_lp_l18_20_22/l2_frontier_top2.json`
- `vault/sightings/book_activator/stage2_lp_l18_20_22/stage2_report.json` & `stage2_summary.md`
- `vault/sightings/book_activator/stage2_lp_l18_20_22/stage2_generations_table.md`
- `vault/sightings/oracle_cache/book_activator_stage2_l2.jsonl` & `book_activator_stage2.jsonl`
