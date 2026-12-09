---
id: fix_data_pipeline_and_runtime_bugs_003
title: 修复数据管线格式遗漏、修图覆盖与运行时健壮性问题
status: completed
priority: medium
tags:
- bugfix
- stability
- security
session: null
---

# 修复数据管线格式遗漏、修图覆盖与运行时健壮性问题

## 任务目标与背景
修复数据层正确性与运行时健壮性隐患：
1. file_system_adapter.rb 与 web/app.rb 补齐 .cr3 后缀（统一读取配置），修复多版本修图副本（_v1/_v2）重命名互相覆盖的问题；
2. 评估并纳入 edited_jpg 至 gallery_rules.rb 与 upload_rules.rb，排查 core_schema.rb pg_json 与 serialization :json 冲突及 sync_edits_rules.rb nil.merge/回传键名不一致；
3. 补齐缺失 require（securerandom/time/UTF-8）、外部命令改为数组参数防注入、daemon 启动回收僵尸 running 任务与透传真实异常。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证（复用 `dev` 沙箱单次实测）**：
  - 新增数据管线与运行时单测 `ruby --disable-gems test/data_pipeline_and_runtime_test.rb`：**6 passed, 0 failed**（覆盖 `.cr3` 识别、多版本修图防覆盖与二次扫描 100% 幂等、`ExifParser` 特殊字符文件名防注入与 `Time.parse`、`ImageMagick` 数组传参及失败抛错、`SchedulerDaemon` 僵尸 `running` 回收与 Amber 原始异常解包）。
  - 既有上传进度回归单测 `ruby --disable-gems test/upload_progress_test.rb`：**10 passed, 0 failed**。
  - 全仓库 34 个 `.rb` 文件 `ruby --disable-gems -c` 全部 `Syntax OK`（0 errors）；`rules/` 与 `src/utils/exif_parser.rb` 扫描裸 shell 拼接 0 命中；`core_schema.rb` / `data/tasks.sqlite3` / `config.yml` / `cookie.txt` 0 改动。
- **交付与环境流向**：
  - Git Commit：`04d8c12` (`main`)
  - 已推送至 GitHub 私有仓库：`https://github.com/catclever/photo_sync` (`cbd342f..04d8c12 main -> main`)
