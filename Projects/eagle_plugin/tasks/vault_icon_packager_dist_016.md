---
id: vault_icon_packager_dist_016
title: 生成云端保险箱图标、零依赖 .eagleplugin 打包器与全量集成校验
status: in_review
priority: high
tags:
- eagle_cloud_vault
- packaging
- eagleplugin
session: conversation://3a75cd15-06ba-4205-98c0-c63bf9a33ee9
---

# 生成云端保险箱图标、零依赖 .eagleplugin 打包器与全量集成校验

## 任务目标与背景
为 `eagle_cloud_vault` 实现 128×128 RGBA PNG 图标生成器、零依赖 PKZIP 打包脚本 scripts/pack.js（输出 dist/eagle_cloud_vault.eagleplugin）、tests/pack.test.js 自动化校验套件，并集成至仓库根目录 package.json 测试与打包脚本。参考规范：kb/eagle_dist_eagleplugin.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- 质量与功能验证：`node eagle_cloud_vault/scripts/pack.js && node --test eagle_cloud_vault/tests/pack.test.js` -> **1 suite, 8 passed, 0 failed**（耗时 257ms），完整验证 128×128 RGBA PNG 图标魔数与 IHDR/IDAT/IEND、manifest 生产守卫（`id: EAGLECLOUDVAULT`, `devTools: false`, `serviceMode: true`）、PKZIP 中央目录解压探测 15 个白名单文件字节级一致且零黑名单泄露。
- 交付产物：已生成正式安装包 `eagle_cloud_vault/dist/eagle_cloud_vault.eagleplugin`（`80,988 bytes`，15 个文件）与 `eagle_cloud_vault/logo.png`，并更新根目录 `package.json` 挂载 `test` / `test:vault` / `pack:vault`。
