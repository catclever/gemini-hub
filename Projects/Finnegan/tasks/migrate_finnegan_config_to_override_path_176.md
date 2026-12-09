---
id: migrate_finnegan_config_to_override_path_176
title: 将 Finnegan 本地配置迁移至 .finnegan/config.yml 并启用 override_config 指针
status: completed
priority: low
tags:
- config
- environment
session: c2c46d28-826e-476d-9425-d0da10d349b1
---

# 将 Finnegan 本地配置迁移至 .finnegan/config.yml 并启用 override_config 指针

## 变更概述
将 Finnegan 全局配置从 ~/Library/Application Support/Finnegan/finnegan.yml 迁移至 ~/Documents/Finnegan/.finnegan/config.yml，并在 finnegan.yml 中配置 override_config 指针。

## 验证结论
1. 质量验证：通过 Python 读取并校验迁移后两份文件的内容与字节大小（finnegan.yml 61 bytes 指向 override_config；config.yml 765 bytes 完整保留 data_dir/default_llm/llms/jina/bugu/keywords）。
2. 交付痕迹：本地用户配置文件迁移完成（无代码仓库改动）。

## 验证结论
- [x] 核心逻辑已实现并通过验证
