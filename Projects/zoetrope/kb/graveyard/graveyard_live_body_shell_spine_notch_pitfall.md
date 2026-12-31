---
title: _build_live_body_shell 布尔删面导致文胸背面脊柱方口缺角 (#109)
description: _build_live_body_shell binary centroid filtering carves rectangular spine-valley
  notches on bralette back bands (#109); use polar-ring loft (n_ang=64) instead and
  avoid coarse-shell innerChestFloorM over-push.
date: '2026-12-31'
domain: wardrobe_stacking_ui_physics
---

在 `parts/build_parts.py` 中，`_build_live_body_shell` 仅按原始低模 `hm08` 面质心做布尔删面（`cz < z_min` / `poly_filter`），无边裁剪或极坐标放样，导致紧身文胸（`underwear_halter_bralette`、`underwear_bralette`）在脊柱正中处整块丢弃跨界四边形，在背面形成 `-17.5~-21.3 mm` 上缘方口与 `+19.1 mm` 下缘矩形缺角（`SUBSURF L1` 无法消除）。应统一采用 `_build_contoured_bralette_band_loft`（`n_ang=64, n_rings=18` 极坐标环带放样）生成连续光滑边界，且光滑网格不再需要针对粗糙壳层的 `innerChestFloorM=0.0112` 过量前推（`0.0050` 即满足零穿入与 `minCos > 0.72`）。
