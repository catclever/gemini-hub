---
id: refactor_astromancy_and_promote_orrery_023
title: 重构 astrolabe 为 astromancy、升格顶层 orrery 并建立 astromancy.probe 窄门面
status: completed
priority: high
tags:
- refactor
- architecture
- astromancy
- orrery
- probe-facade
session: 2e577f87-1f20-4beb-a8be-15934e19695d
---

## 目标架构与 DAG
建立严格单向无环四层架构：
`arcana/ <- goblins/forage/ <- astromancy/ <- orrery/`

1. **`astrolabe/` 重命名为 `astromancy/`**（统一全仓 `-y` 结尾秘法学科命名，对应历史归档 `alchemy/`、`golemry/`）：
   - 收口母炉锻造（`rings`, `ephemeris`, `flux`, `plate`, `forge`, `chart`）、单层 SAE 钳制与验卡（`tide.py`, `rehearsal.py` 留守 `astromancy/` 彻底消除原 `chart -> orrery.tide` 反向依赖）、基座体检（`sighting/`）与并行星轨（`orbits/`）。
   - `astromancy/__init__.py` 保持 PEP 562 `__getattr__` 延迟导出，**零引用 `orrery`**。
2. **升格顶层 `orrery/`**：
   - 将推理期活体神经回路与机制原研升格至顶层 `orrery/`：`zenith.py`（`#012` 四层垂直探针）、`conjunction.py`（`#014` 跨层条件突触桥 `M_world`）、`alidade.py`（`#018` 照准规 / 后续 `#021` 多档变速箱）、预留 `afterglow.py`（`#013`/`#015` 多时间尺度余温与防自激）及独立测试目录 `orrery/tests/`。
3. **窄探针服务门面 `astromancy/probe.py`**：
   - 定义轻量 `FeatureProbe` `Protocol`，并对外公开约 14 个 SAE 探针原语（`MLXSAEAdapter`, `PretrainedSAEShard`, `load_and_calibrate_qwen_scope_shard`, `encode_token_jumprelu_batched`, `calibrate_topk_to_jumprelu`, `as_f32_1d`, `as_f32_2d`, `check_mlx_gpu`, `PPMSAEConfig`, `PartitionedMatryoshkaSAE`, `CartridgeSliceHook`, `validate_base_model_precision`, `validate_legal_clamp_mode`, `DEFAULT_NORM_CAP_GAMMA`）。
   - `orrery/{zenith,conjunction,alidade}.py` 一律仅通过 `astromancy.probe` 消费 SAE 探针服务（清除 `zenith.py` 原有 6 处遗留 `_` 私有导入），保证 `arcana/` 100% 零 SAE 耦合。

## 保护红线
- 严禁改动并行任务 `#021 Stage 0` 未提交文件：`goblins/forage/__init__.py`、`goblins/forage/gearbox_corpus.py`、`goblins/forage/tests/test_gearbox_corpus.py`。
- 保留 `pyproject.toml` `[project] name = "magician-astrolabe"` 以免 `uv.lock` 漂移，仅更新 `description` 与 `testpaths = ["arcana/tests", "goblins/forage/tests", "astromancy/tests", "orrery/tests"]`。
- 保留 `.safetensors` 键名与 `vault/` 资产路径不变，确保下游 `Cartridge` 100% 兼容。

## 验收标准
1. 全量 `.venv/bin/pytest -q` 全绿（含新增 AST DAG 与窄门面契约单测）；
2. 6 个 CLI 入口（`astromancy.forge`, `astromancy.rehearsal`, `astromancy.orbits.runner`, `orrery.zenith`, `orrery.conjunction`, `orrery.alidade`）通过 `python -W error::RuntimeWarning -m ...` 零警告校验；
3. 全仓现役代码零 `astrolabe` 残留引用、`astromancy/` 零 `orrery` 引用、`arcana/` 零 `astromancy`/`orrery` 引用，且 `#021` `goblins/forage/` 改动原封不动。

## 验证结论
1. **质量与架构验证**：
   - **全量单元测试**：`cd /Users/kael/workbench/magician && .venv/bin/pytest -q`（Exit Code: `0`）—— **`146 passed, 2 skipped in 18.92s`**（覆盖 `arcana/tests`、`goblins/forage/tests`、`astromancy/tests`、`orrery/tests` 含新增 `test_architecture_dag.py` 静态四层无环 DAG、窄门面与 `sys.modules` 懒加载验证）。
   - **6 项零 `RuntimeWarning` CLI 自检（`-W error::RuntimeWarning`）**：`astromancy.forge --dry-run-smoke`（输出 `hygiene_passed: true` + 萧红/沈复/刘鹗三作者冒烟卡）、`astromancy.rehearsal --help`、`astromancy.orbits.runner --help`、`orrery.zenith --help`、`orrery.conjunction --help`、`orrery.alidade --help` 全部退出码 `0`。
   - **隔离与洁净度确认**：并行 `#021 Stage 0` 未提交文件（`goblins/forage/__init__.py`、`goblins/forage/gearbox_corpus.py`、`goblins/forage/tests/test_gearbox_corpus.py`）零改动；旧目录 `astrolabe/` 已删除，无 `_task_023` 或 `.bak` 残留。
2. **交付与环境流向**：
   - 新建/重整顶层包：`astromancy/`（含新增窄门面 `astromancy/probe.py` 与留守去环 `astromancy/{tide,rehearsal}.py`）、`orrery/`（`zenith`, `conjunction`, `alidade`, `tests/`）；
   - 更新文件：`arcana/{__init__,conduit,metrics}.py`、`arcana/tests/{__init__,test_conduit_backends}.py`、`alchemy/README.md`、`goblins/README.md`、`pyproject.toml`（保留 `name = "magician-astrolabe"`）；
   - 元数据同步：已更新 `/Users/kael/.gemini/Projects/invoker/IRON_RULES.md`、`kb/magician_arcane_architecture_charter.md`、`kb/playbook.md`；
   - 当前为未提交待验收态（`in_review`），`dev` 子代理挂起留存，待公主确认后本地 `git commit` 并结项。

- **门面模块更名为 `astromancy/oculus.py`（目镜）**：已按用户反馈将 `astromancy/probe.py` 更名为 `astromancy/oculus.py`（`astromancy.oculus`），同步更新 9 处源码与单测引用，清除旧 `probe.py`；复测 `.venv/bin/pytest -q` -> **`146 passed, 2 skipped in 19.48s`**（零 `astromancy.probe` 残留），并同步更新 `IRON_RULES.md`、`kb/magician_arcane_architecture_charter.md`、`kb/playbook.md`。

- **本地交付 Commit**：`main@b19893f`（`50 files changed, 689 insertions(+), 510 deletions(-)`；保留 `#021` 在 `goblins/forage/*` 的工作区改动未暂存，仅本地提交未推送远端）。
