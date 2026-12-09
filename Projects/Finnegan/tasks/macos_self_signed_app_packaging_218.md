---
id: macos_self_signed_app_packaging_218
title: Finnegan macOS 自签代码签名与 /Applications 独立打包安装
status: completed
priority: medium
tags:
- macos
- build
- codesign
session: conversation://ebc42c03-ab02-467f-8b48-2422dc6daca2
---

# Finnegan macOS 自签代码签名与 /Applications 独立打包安装

## 任务目标与背景
为 Finnegan.app 接入 macOS 本地自签代码签名证书，完善 scripts/build_finnegan.sh（支持 codesign 自签、构建 agora.plugin 及 --install 安装到 /Applications/Finnegan.app），确保从 /Applications 直接双击启动时 PATH、配置与签名权限稳定生效。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与功能验证**：
  - `GOCACHE=/tmp/finnegan-gocache go vet .` 通过（exit 0）；`./scripts/build_finnegan.sh --all --install` 完整构建前端、Wails `darwin/arm64` 产线包、`curio.plugin` 与 `agora.plugin` 均成功退出（exit 0）。
  - `codesign --verify --deep --strict /Applications/Finnegan.app` 及 `codesign --verify --strict`（`curio.plugin`、`agora.plugin`）全部校验通过，`codesign -dvvv` 确认 `Authority=Finnegan Self-Signed`、`Identifier=com.wails.Finnegan`。
  - `open -a /Applications/Finnegan.app && sleep 2 && pgrep -l -x Finnegan` 验证从 `/Applications` 直接启动并常驻运行成功（PID `51099`）。
- **交付与环境流向**：
  - 本地证书：本机 `login.keychain-db` 新增并信任自签代码签名证书 `Finnegan Self-Signed`（SHA-1: `8CF043AC5F97578D86457B071CD6DD365C906758`）。
  - 修改/新增代码：`main.go`（`ensureMacOSPath()`）、`scripts/build_finnegan.sh`（自动自签、`agora.plugin` 构建与 `--install`）、`scripts/build_plugin_agora.sh`（待由 PVE 统一提交 Git）。
  - 产物路径：`/Users/kael/Projects/Finnegan/build/bin/Finnegan.app`、`/Applications/Finnegan.app`、`/Users/kael/Documents/Finnegan/.finnegan/plugins/{curio,agora}.plugin`。
