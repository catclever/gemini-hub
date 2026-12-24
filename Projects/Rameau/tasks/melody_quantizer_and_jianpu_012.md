---
id: melody_quantizer_and_jianpu_012
title: T6：音符量化、首调简谱引擎与三行弹唱谱
status: completed
completed_at: 2026-12-24T09:07:13.874Z
priority: high
tags:
- quantizer
- jianpu
- melody
- t6
session: conversation://9b1ec537-65ba-4f06-9bee-455defcf0637
---

# T6：音符量化、首调简谱引擎与三行弹唱谱

## 任务目标与背景
T6 音符切分量化与首调简谱（含和弦+简谱+歌词三行谱，依赖 T5）：
- 实现 engines/quantizer.py（将 CREPE 连续 f0 曲线切分为离散 NoteEvent，结合 librosa 节拍追踪吸附至 8 分/16 分音符网格，消除颤音与碎音）
- 实现 services/jianpu.py（结合调性映射为首调数字简谱 1-7、升降号、高低音点、增减时线与小节线，支持 JSON / 纯文本与三行谱融合）
- 扩展 chord_sheet.py 支持可选简谱行（和弦 / 简谱 / 歌词 三行弹唱谱）及独立接口
- 在 PVE 上拿真实清唱录音与真歌 Rudolph（分离人声后）实测并导出三行谱验证
参考知识库：kb/architecture_and_topology.md、kb/crepe_onnx_pve_setup.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 阶段验证进展（待恢复 PVE 内网后补提交与真歌三行谱导出）
- T6 全部 6 个文件已通过 `merger` 合入并同步至 PVE `/root/Projects/Rameau`。
- PVE 全量测试：`cd /root/Projects/Rameau/backend && /root/.local/bin/uv run pytest -v && /root/.local/bin/uv run ruff check src tests` → **`82 passed in 26.57s`**，**`All checks passed!`（0 errors）**（含新增 9 个 `test_jianpu.py` 测试，覆盖首调简谱映射、量化切分、*Rudolph* 合成旋律识别 `5 6 5 3 1 6 5`、三行弹唱谱 HTML/文本与 `POST /api/v1/melody/jianpu`）。
- 随后 Mac 休眠恢复后当前无法连接内网 `172.16.51.19`（`Network is unreachable`），暂未执行 PVE `git commit/push` 及真歌 `Rudolph_Children` 的 `Kim_Vocal_2` 分离三行谱导出；待连通 PVE 内网后立即补完。

## 最终验证结论
1. **质量与功能验证**：
   - PVE 全量测试：`cd /root/Projects/Rameau/backend && /root/.local/bin/uv run pytest -v && /root/.local/bin/uv run ruff check src tests` → **`82 passed in 26.57s`**，**`All checks passed!`（0 errors）**。
   - PVE 真歌全链路实测（`Rudolph_Children` 125s 320K MP3）：
     - `Kim_Vocal_2.onnx`（22 chunks）纯 CPU 分离耗时 `111.0s`，`CREPE + Quantizer` 耗时 `7.4s`（`278 notes`, `143.6 BPM`）。
     - 提取出的首调简谱与原曲几乎逐音吻合：`Rudolph the Red-Nosed Reindeer` → `5_ 6 5_ 3_ 1' 6 5`；`And all of the other reindeer` → `5_ 6 5_ 3 1' 6 5`；`They never let poor Rudolph` → `4_ 5 4_ 2 7 6 5`。
     - 附加验证：用分离后的纯净 `vocals.wav` 对齐公主 9 秒清唱录音，Subsequence DTW 精准定位到 `71.19–74.63s` 副歌段，输出 `shift=-6`（`raw=-17.80`, `oct=-1`, `target=F# Major`）。
2. **交付与环境流向**：
   - Commit SHA：`15a370b`（已从 PVE 推送至 `origin/main` -> `https://github.com/catclever/Rameau`），`worker.py` 未改动。
   - 已导出并拷贝 `rudolph_children_3line.html` 与 `rudolph_children_3line.txt` 至本地 `scratch/exports/`（配同目录 `./rudolph_children.mp3`）供浏览器试听验收。
