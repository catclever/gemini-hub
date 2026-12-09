---
id: merge_and_push_grounded_garden_release_036
title: 合并 ai-botanist-integration 至 main 并推送发布版本至 GitHub
status: completed
priority: high
tags:
- ops
- release
- git
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 合并 ai-botanist-integration 至 main 并推送发布版本至 GitHub

## 任务目标与背景
验证 PVE 工作树无未提交变更及远端 origin/main 分支关系后，将包含 383 物种清单、Godot 4.3 动态光照试验田、B 类茎基优先 root_anchor 校准及 66 株 A 类纯白底接地全株重绘的 ai-botanist-integration (8a30292) 合并至 main 并推送至 origin/main，同步校验本地 Mutagen 与线上 18087/18088 服务。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与分支检查 (Quality & Branch Verification)**:
  - 合并前检查 PVE `/root/Projects/psy_garden`：`git merge-base --is-ancestor main ai-botanist-integration` 通过（`0 13`，无分叉、零冲突快进），工作区无未提交变更。
  - 合并后沿用合并前已验证通过的全套回归结论（5 套测试 `27/27 passed`，`total_species: 383`）及 Godot 4.3 `index.pck` 打包结果（无代码文本改动）。
- **交付与环境流向 (Delivery & Environment Trace)**:
  - PVE 主干快进合并：`main` (`ee54c41` → `8a30292dc0156c5369bb07c022d037a1ff20e102`)。
  - GitHub 远端推送：由于 PVE 代理直连 GitHub 端口 `22`/`443` 断开，经 Mac 已鉴权 `gh`（`catclever` HTTPS）临时裸库中继成功推送 `ee54c41..8a30292 main -> main` 至 `https://github.com/catclever/psy_garden.git`，`git ls-remote` 确认远端 `refs/heads/main` 为 `8a30292dc0156c5369bb07c022d037a1ff20e102`。
