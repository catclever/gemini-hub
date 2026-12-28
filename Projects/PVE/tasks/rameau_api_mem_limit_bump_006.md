---
id: rameau_api_mem_limit_bump_006
title: 放宽 CT 107 rameau-api 内存上限至 1.5 GiB
status: completed
priority: high
tags:
- ct107
- docker
- oom-fix
session: conversation://6265424f-dbbe-40f9-94eb-172cc5bb1afa
---

# 放宽 CT 107 rameau-api 内存上限至 1.5 GiB

## 变更概述
将 CT 107 (DepotShip) 内 rameau-api 内存上限从 512m 放宽至 1536m (1.5 GiB，swap 上限 2048m)：已完成 live docker update（零停机）及 /opt/stacks/rameau/docker-compose.yml 修改（提示用户后续在 Rameau 源仓库提交该 1 行变更以免 Mutagen/git 覆盖）。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量与功能验证**：
  - `docker update --memory 1536m --memory-swap 2048m rameau-api` → 退出码 `0`（零停机生效）
  - `docker stats --no-stream rameau-api rameau-worker` → `rameau-api` `365.9MiB / 1.5GiB (23.82%)`，`rameau-worker` `41.61MiB / 2GiB (2.03%)`
  - `git -C /opt/stacks/rameau diff docker-compose.yml` → 仅 1 行变更：`-    mem_limit: 512m` → `+    mem_limit: 1536m`
- **交付与环境流向**：
  - `/opt/stacks/rameau`（CT 107）为独立 Git + Mutagen 仓库（HEAD `ae04ffa`），未替其 commit，需在 Rameau 项目侧确认并提交该 1 行修改
