---
id: geo_configure_amap_api_key_211
title: Configure AMap Web Service API Key in Finnegan geo config
status: completed
priority: low
tags:
- config
- geo
session: c1672485-6e37-4151-b40f-453866902a63
---

# Configure AMap Web Service API Key in Finnegan geo config

## 变更概述
Configure geo.amap_api_key (masked: 862c...cf39) in ~/Documents/Finnegan/.finnegan/config.yml referenced via override_config in ~/Library/Application Support/Finnegan/finnegan.yml, keeping provider: auto for domestic AMap priority with overseas fallback.

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **Quality Verification**:
  - Verified `/Users/kael/Library/Application Support/Finnegan/finnegan.yml` points via `override_config` to `~/Documents/Finnegan/.finnegan/config.yml`.
  - Updated lines 31–38 of `/Users/kael/Documents/Finnegan/.finnegan/config.yml` and re-read lines 31–40 to confirm `geo.amap_api_key` is populated (`862c...cf39`), `geo.enabled: true`, `geo.provider: "auto"`.
- **Delivery Trace**:
  - Config saved in `/Users/kael/Documents/Finnegan/.finnegan/config.yml`; user needs to restart Finnegan so `LoadConfig()` picks up the new `geo.amap_api_key`.
