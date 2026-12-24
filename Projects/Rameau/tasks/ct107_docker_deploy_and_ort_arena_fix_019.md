---
id: ct107_docker_deploy_and_ort_arena_fix_019
title: 优化 ONNX 内存池并常驻部署至 CT 107 Docker (9517)
status: completed
priority: high
tags:
- docker
- deploy
- ct107
- memory
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 优化 ONNX 内存池并常驻部署至 CT 107 Docker (9517)

## 任务目标与背景
为 Rameau 添加 ONNX CPU 内存池优化（将 Kim_Vocal_2.onnx 跑后常驻内存从 2.46 GiB 降至 ~98 MiB，峰值从 2.64 GiB 降至 ~1.28 GiB），编写通用多阶段 Dockerfile + docker-compose.yml + .dockerignore + .env.example，并常驻部署至 PVE CT 107（/opt/stacks/rameau/，端口 9517，Dockge 可管，restart: unless-stopped）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - `Antigravity` 后端回归：`uv run ruff check src tests` **All checks passed**；`uv run pytest` **97 passed, 0 failed**（23.89s）。
  - CT 107 Docker 常驻实测：
    - `rameau-api`：`healthy`，空载 **`57.45 MiB / 512 MiB`**（11.22%），`0.13% CPU`
    - `rameau-worker`：`Up`，空载 **`28.59 MiB / 2 GiB`**（1.40%），`0.06% CPU`；**合计常驻仅 86.04 MiB**
    - 镜像 `rameau:local`（`ab0ade10c0a0`）：519 MB compressed / 2.06 GB unpacked
    - 端到端：`GET /` `200`（SPA）、`GET /api/v1/nope` `404`、`GET /api/v1/health` `{"status":"ok","db_ok":true,"queued_jobs":0}`、QQ 搜歌 `晴天 - 周杰伦`（`lx://tx/0039MnYb0qxYhV`）正常；`/app/models` 已挂载 `Kim_Vocal_2.onnx`（64M）与 `crepe-tiny.onnx`（1.9M），`vamp`/`chord_extractor`/`onnxruntime 1.32.0`/`librosa`/`soundfile`/`yt_dlp` 均导入成功。
- **交付与环境流向**：
  - `origin/main` Commits：`438cc3e`（ORT 内存池优化 + Docker 文件）、`c16a93f` & `8c0b1a0`（升级 `uv:0.12` 并启用 BuildKit 缓存挂载）。
  - CT 107 部署路径：`/opt/stacks/rameau/`（端口 **`9517`**，`restart: unless-stopped`，Dockge 可管）。
  - Mac `env-manager` 已注册纯 SSH 端口转发 `tunnel`（`127.0.0.1:8000` → `172.16.51.7:9517`，未启动）。
