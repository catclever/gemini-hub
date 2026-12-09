---
id: complete_yike_and_web_inbox_002
title: 补全并打通一刻相册执行链路与 Web 收件箱功能
status: completed
priority: high
tags:
- feature
- yike
- web
session: null
---

# 补全并打通一刻相册执行链路与 Web 收件箱功能

## 任务目标与背景
补全并打通两个半成品链路：
1. 一刻相册（/yike）：补建 bin/workers/worker_yike.rb 并接入 bin/daemon.rb（支持 yike_upload）；修复 lib/yike_photo/uploader.rb 文件句柄泄漏与 web/app.rb 借用 reason 字段被清空的问题；在 web/views/index.erb 增加 /yike 导航；
2. Web 收件箱（/inbox）：在 web/app.rb 补全 config_loader/time 依赖、文件名 File.basename 安全过滤、落盘目录改为含中文命名以适配 daemon 监听，并补上 /inbox 导航与 completed 状态计数。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 拆分与范围聚焦（2026-11-24）
原任务已按讨论拆分为 3 张独立卡片，本卡聚焦 **卡 A：打通一刻相册上传链路与 Web 控制台导航**（拉取能力与 iOS 收件箱已独立拆至后续 backlog 卡片）：
1. 升级 `lib/yike_photo/`：`Uploader` 改为 4MB 分片上传 + 正确关闭文件句柄 + 进度回调、`Client` 超时保护、`Album.find_by_id` 反查 `tid`、`Item#download` 重定向与状态码检查；
2. 补建 `bin/workers/worker_yike.rb`，接入 `bin/daemon.rb`（`yike_upload` 分支）并在 `bin/cli.rb` 收口 `submit yike` 子命令；
3. 修复 `web/views/yike.erb` 漏传 `tid` 与 `web/app.rb` 字段污染/路径越权/相册分组显示问题，补全 `web/views/index.erb` 导航栏（`/yike`、`/inbox`）与 `completed` 状态计数；
4. 编写本地零依赖单元测试 `test/yike_upload_test.rb`，并在本地用 1 张测试图实测一刻真实上传（如用户确认）。

## 验证结论
- **质量与功能验证（复用 `dev` 沙箱单次实测）**：
  - 全量纯 Ruby `--disable-gems` 单元测试回归：**28 passed, 0 failed**（`test/yike_upload_test.rb` 12 passed、`test/upload_progress_test.rb` 10 passed、`test/data_pipeline_and_runtime_test.rb` 6 passed），覆盖 4MB 多分片上传/前 256KB `slice_md5`/FD 零泄漏/秒传/错误校验、`Item#download` 重定向与残缺清理、`YikeTaskKey` 编解码、`YikeUploadWorker` 自动补齐 `tid`、`SchedulerDaemon#build_worker_command` 调度分派。
  - 全仓库 37 个 `.rb` 文件 `ruby --disable-gems -c` 全部 `Syntax OK`（0 errors）；`index.erb` / `yike.erb` / `inbox.erb` 三个 ERB 模板编译语法检查全部通过；`web/app.rb` Helpers（路径穿越拦截 / `format_target` / `group_name`）冒烟校验通过；敏感信息扫描 `SECRET_SCAN_CLEAN`；受保护文件 0 改动。
- **交付与环境流向**：
  - Git Commit：`22d4bc9` (`main`)
  - 已推送至 GitHub 私有仓库：`https://github.com/catclever/photo_sync` (`04d8c12..22d4bc9 main -> main`)

### 线上实盘验证补充（2026-11-24）
- **实测方法**：新建临时隔离相册 `PS临时测试7079`（不触碰任何既有相册），调用真实 `bin/workers/worker_yike.rb --no-db` 依次上传 356B 单分片 JPEG 与 **4,494,660B（4.5MB）两片分片 JPEG**。
- **实测结果**：
  - 单分片上传 + 挂载相册：`exit 0`（`fsid=637317532787192`）
  - 4.5MB 两片 `superfile2` 分片上传 + `create` + 挂载相册：`exit 0`（`fsid=1088461679298496`）
  - 云端相册回查 `Album#items`：`count=2`，两张 `fsid` 全部精准挂载。
- **副作用零残留确认**：调用 `album/v1/delete`（`delete_origin_image=1`，`errno=0`）+ `file/v1/delete`（`errno=0`）+ 删除本地 `/tmp` 测试文件，复查 `Album.list` 总数精确保持 `148`，临时相册 `still_exists=false`。
