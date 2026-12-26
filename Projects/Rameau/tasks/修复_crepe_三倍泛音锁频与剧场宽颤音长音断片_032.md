---
id: 修复_crepe_三倍泛音锁频与剧场宽颤音长音断片_032
title: 修复 CREPE 三倍泛音锁频与剧场宽颤音长音断片
status: completed
priority: medium
tags: []
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 修复 CREPE 三倍泛音锁频（+19 半音飙高音）与剧场宽颤音长音断片

## 根因定位（`I play piano` 实测）
1. **三倍泛音锁频**：`17.55–17.76s` 处歌手唱明亮元音 `/a/`，CREPE 将 `3×f0 = 967 Hz`（`MIDI 82.6 = 7'`，比真实基音 `322 Hz = E4` 恰好高 `+19` 半音）锁定了 `0.21s`，超出此前仅针对 `≤0.10s` `±12` 半音的八度去刺门限；
2. **宽颤音长音断片**：`17.89–18.91s` 尾音 `-no` 持续整整 1 秒（`2` 拍 `C4 = 1`），但剧场式宽颤音峰谷摆动达 `±1.05` 半音（`58.5 ↔ 60.5`，跨度 `2.1` 半音），超过此前 `1.35` 半音颤音合并上限，被切碎并删成 `7,` + 空档 + `1` 两段残片。

## 改动内容
- 在 `backend/src/rameau/engines/quantizer.py` 扩展 `_suppress_octave_jump_segments`，对 `≤0.45s` 且双邻音落在同一音区的 `±12` 半音（二倍频）与 `+19.02` 半音（三倍频 `3×f0`）泛音锁频自动折回基音并自然合并；
- 在 `_coalesce_vibrato_segments` 中新增周期性宽颤音合并分支（`≥4` 段、`≥2` 次正反折返、`≤2.40` 半音峰谷跨度），并对宽颤音长音采用 **RMS 能量加权均值**定音高（避免被较轻的颤音谷底拉偏半音）；
- 在 `backend/tests/test_jianpu.py` 新增宽颤音（`±1.05` 半音）与三倍泛音锁频（`+19` 半音持续 `0.22s`）两项回归单测。

## 验证结论
- **质量验证**：
  - PVE `Antigravity`：`uv run ruff check src tests` 0 errors；`uv run pytest tests/test_jianpu.py -q` `14 passed in 8.08s`。
  - CT 107 真实曲目热重算实测（*I Am the Music Man*）：
    - `L5 'I play piano'` 由畸变的 `5 4 3 7' 7, 1` 完整还原为 **`5 · 5 · 3 (1拍) · 1 - (2拍, 17.89–18.91s)`**；
    - `L1..L4` 与 `L6` 均无任何回归（`L3/L4` 保持 `5 5 5 6 5`，`L6` 保持 `3 3 3 5`）。
- **交付链路**：
  - Git Commit：`fb202b3`（已推送至 `origin/main`）；
  - CT 107 Docker 栈已完成拉取重建与热重算，`rameau-api`（`:9517`, healthy）与 `rameau-worker` 运行正常。
