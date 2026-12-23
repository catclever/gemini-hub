---
id: tri_instrument_chord_voicings_008
title: 三乐器（吉他/乌克丽丽/钢琴）和弦指法引擎与 HTML 联动
status: completed
priority: high
tags:
- voicings
- svg
- guitar
- ukulele
- piano
session: conversation://9b1ec537-65ba-4f06-9bee-455defcf0637
---

# 三乐器（吉他/乌克丽丽/钢琴）和弦指法引擎与 HTML 联动

## 任务目标与背景
构建正式可复用的三乐器（吉他/乌克丽丽/钢琴）和弦指法引擎，并接入交互式 HTML 看谱页：
- 新增 services/chord_voicings.py：吉他 6 弦（开放和弦库 + CAGED E/A 型可移动横按推算 + 常见转位）、乌克丽丽 4 弦（开放 + 可移动）、钢琴 2 八度琴键（内置 Voice Leading 就近转位），并提供纯净 SVG 渲染器（勃艮第 #722F37 + 铜绿 #2F6E62 根音高亮）
- 新增独立接口 GET /api/v1/chords/voicing?chord=...&instrument=guitar|ukulele|piano|all&include_svg=true
- 在 chord_sheet.py 交互 HTML 看谱页中集成乐器切换器（吉他/乌克丽丽/钢琴/关闭）、本曲和弦指法一览 SVG 区、移调/Capo 实时重绘指法、悬停/播放同步高亮当前和弦指法（保持轻量 ./xxx.mp3，不做 base64 膨胀）
- 编写完整单元测试并在 PVE 实测后重新导出 3 份带指法图的真歌 HTML 看谱页
参考知识库：kb/architecture_and_topology.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - PVE 全量单测：`cd /root/Projects/Rameau/backend && /root/.local/bin/uv run pytest -v` → **`53 passed`**（含 6 个新增 `test_chord_voicings.py` 测试，覆盖吉他开放/斜杠/CAGED 可移动横按、乌克丽丽开放+可移动、钢琴 2 八度 Voice Leading、SVG 渲染与 `GET /api/v1/chords/voicing`；加上 `dev` 沙箱全覆盖验证 12 根音 × 16 和弦类型 × 3 乐器 = 576 组指法音级 100% 校验及 Node 无头 DOM 7 项交互仿真通过）。
   - 代码风格：`uv run ruff check --fix --unsafe-fixes src tests && uv run ruff check src tests` → **`6 fixed, 0 remaining, All checks passed!`**。
2. **交付与环境流向**：
   - Commit SHA：`7a5f1f0`（已从 PVE 推送至 `origin/main` -> `https://github.com/catclever/Rameau`），Mutagen 已 flush，`worker.py` 未改动。
   - 已重新导出 3 份带三乐器指法图与 `./xxx.mp3` 联动的轻量化 `.html`（78–90 KB）拷至本地 `scratch/exports/` 供浏览器试听验收。
