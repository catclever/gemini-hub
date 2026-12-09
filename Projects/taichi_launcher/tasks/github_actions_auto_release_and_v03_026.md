---
id: github_actions_auto_release_and_v03_026
title: 配置 GitHub Actions 自动打包工作流并发布 v0.3 Release
status: completed
priority: high
tags:
- ci/cd
- github-actions
- release
session: conversation://fb869cad-5fa3-4b7e-b0be-02a05c81dff8
---

# 配置 GitHub Actions 自动打包工作流并发布 v0.3 Release

## 任务目标与背景
为 TaiChi 项目配置 GitHub Actions 自动构建与发布工作流 (.github/workflows/release.yml)，完善 build_app.sh 打包产物生成能力，并在本地编译验证、发布 v0.3 GitHub Release。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与功能实测
- **本地构建实测**: 执行 `bash build_app.sh --dmg 0.3`，Swift 编译 0 errors 成功，本地完成 ad-hoc 签名并生成 `releases/TaiChi.dmg` (4.3MB) 与 `releases/TaiChi.zip` (3.9MB)。
- **云端 CI 实测**: GitHub Actions Run ID `43138775711` (`macos-latest`) 构建全流程耗时 1m40s，无错误通过，自动挂载打包资产到 Release。

### 2. 交付流向凭据
- **Commit SHA**: `d8972ab` (`main` 分支已推送至 GitHub `origin/main`)
- **Release 标签**: `v0.3` (已推送至 `origin/refs/tags/v0.3`)
- **发布产物**: `TaiChi.dmg` (3.79 MB) 与 `TaiChi.zip` (3.34 MB)
- **Release 页面**: https://github.com/catclever/taichi/releases/tag/v0.3
