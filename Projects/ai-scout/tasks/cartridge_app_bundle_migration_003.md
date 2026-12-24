---
id: cartridge_app_bundle_migration_003
title: 实现 AppBundle 包内容逆向战术卡带 (迁移并升级 v0 拆包能力)
status: backlog
priority: high
tags:
- phase2
- julia
- cartridge
- bundle
session: null
---

# 实现 AppBundle 包内容逆向战术卡带 (迁移并升级 v0 拆包能力)

## 任务目标与背景
基于 Julia 多重派发 (Multiple Dispatch) 重构并升级祖传包内容逆向探索能力：支持 macOS .app (Electron .asar/.pack 解包 + Info.plist URL Types / sdef 提取)，输出带 source_file:line 原行证据锚点的情报简报与可执行建议命令卡 (如 open "scheme://...")。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
