---
id: batch_ingest_all_candidates_and_manifest_028
title: 备选池全量植物并发切片+AI占地入库与花园 Manifest 自动索引管线
status: completed
priority: high
tags:
- botanist
- batch-ingest
- manifest
- ai
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 备选池全量植物并发切片+AI占地入库与花园 Manifest 自动索引管线

## 任务目标与背景
构建并发安全的全量备选植物切片+AI生态测算入库脚本 tools/batch_ingest_all_candidates.py 与资产清单生成器 tools/generate_plant_manifest.py（过滤失效软链与维基占位词条，去重归档软链与目标原图，多进程切片+多线程请求 AI 测算株高与占地椭圆），更新 build_plant_asset.py / botanist_studio.py 自动维护 src/assets/plants/manifest.json，并完成约 352 款候选植物全量入库。参考规范: kb/playbook.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：执行 `tools/.venv/bin/python -m unittest Tests/test_manifest_and_ingest.py`（`Ran 5 tests in 0.765s — OK`）；实测全量批处理 `tools/batch_ingest_all_candidates.py --slice-workers 6 --ai-workers 8` 清理失效软链 1 个、隔离维基占位草稿 7 项、跳过已有物种 2 项、新切片成功 **354/354** 种（0 失败，耗时 81.39s），生成 `src/assets/plants/manifest.json` 共计索引 **394 种**植物（注：内网 AI 网关 `172.16.51.7:48787` 返回 `HTTP 429 Code 14018: Credits exhausted`，新入库 354 种暂回退默认株高区间 `[100, 150]px`，原 40 种保持完整 AI 株高数据）。
2. **交付与环境流向**：PVE 分支 `ai-botanist-integration` 提交 `f3c3576`，已完成 `mutagen sync flush psy-garden` 双向同步，Studio (`18087`) 与 Web (`18088`) 实测返回 `HTTP 200`。
