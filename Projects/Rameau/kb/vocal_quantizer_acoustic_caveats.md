---
title: Vocal Quantizer Acoustic Caveats & Pending Refinements
description: 'Empirical acoustic caveats in quantizer.py: silence-floor noise welding
  in 3rd-harmonic folding, upward portamento scoop fragmentation, and verified scale-snap/vibrato
  calibrations.'
date: '2026-12-27'
---

# Vocal Quantizer Acoustic Caveats & Pending Refinements

Empirically verified on CT 107 (`I Am the Music Man`, `vocals.wav` + `crepe-tiny.onnx` `vocal_pitch.npy`):

## 1. Silence-Floor Noise Bridging in 3rd-Harmonic Folding (`quantizer.py`)
- **Symptom**: Inside a `0.12s` silent consonant gap (`16.74–16.85s`, `rms ≈ 0.005–0.007`), two whisper-quiet noise frames (`rms = 0.0070` barely above `gate_thresh = 0.0068`, `conf = 0.53`, `midi = 84.7`) landed `+17.6st` above neighboring `G4 = 67.1` notes — matching `_suppress_octave_jump_segments`'s `+17.5..20.5st` 3rd-harmonic window (`gap <= 0.12s`) and **welding two separate words across a silent gap** (`16.72–17.18s`), causing the onset splitter to misplace the first note across silence.
- **Root Fix**: Restrict `+19st` 3rd-harmonic folding/merging strictly to sustained high-energy vocal segments (`dur >= 0.06s`, `conf >= 0.60`, strong RMS relative to `p90_rms`), and drop `<= 0.05s` low-confidence/low-RMS spikes instead of bridging across `>= 0.04s` unvoiced gaps.

## 2. Large Upward Portamento / Vocal Scoop Fragmentation
- **Symptom**: A theatrical `+4st` upward scoop on a single syllable (`"I"`, `16.55–16.73s`: `63.2 -> 65.1 -> 66.2 -> 67.1`) with two `20ms` unvoiced dips gets split into 4 short `0.02–0.07s` steps by `pitch_change_semitones = 0.75`, so the first 3 steps are dropped below `min_note_sec` and only the final `0.02s` tail survives.
- **Mitigation**: Avoid splitting off the last `<= 0.03s` upward glide tail from a `0.07s` loud staccato syllable (or allow monotonic short onset scoops `<= 0.12s` to merge into their target pitch plateau).

## 3. Verified Improvements Already Deployed (`fb202b3`, `4f8969a`)
- Diatonic Key-Scale Magnetic Snap (`accidental_tol = 0.15st`, `key_name` passed from `original_key`) cut false accidentals on `I Am the Music Man` from `19.4%` to `3.9%`.
- Wide periodic vocal vibrato (`>=4` short segments, `>=2` reversals, `<=2.40st` span, RMS-weighted pitch) + 3rd-harmonic folding (`+19.02st`) restored sustained operatic notes and bright-vowel `3*f0` locks.
- Tightening `_absorb_clean_ornaments` passing-note gap to `<= 0.04s` prevented deleting consonant-gapped articulated steps (e.g., `F4` after `/p/` stop in `"I play piano"`).
