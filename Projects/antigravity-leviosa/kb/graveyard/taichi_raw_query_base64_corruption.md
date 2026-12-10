---
title: TaiChi Worker Base64 Query 参数未 URL 解码导致字节流移位损毁
description: TaiChi Worker 传入未解码 query 参数时直接对 Base64 做 Buffer.from 会跳过 % 并吞入 2B/2F/3D，引发
  6-bit 移位与 U+FFFD 文件损毁。
date: '2026-12-10'
---

# TaiChi Worker Base64 Query 参数未 URL 解码导致字节流移位损毁

## 现象
内置文件编辑器（`web/file_editor.js`）保存包含 `+`/`/`/`=`（Base64 字符）的文件时，前几个纯字母数字编码字节（如 `data_dir: "`，共 11 字节）完好，从第 12 字节对应的 `%2B`/`%2F`/`%3D` 开始，后续全部变成移位二进制字节流并大量出现 `U+FFFD`（``）替换字符，直接覆写损毁磁盘文件。

## 根因
1. 前端使用 `encodeURIComponent(b64)` 或 `new URLSearchParams(...)` 传递 Base64 参数，将 `+`、`/`、`=` 编码为 `%2B`、`%2F`、`%3D`。
2. TaiChi 本地 Worker 网关（`127.0.0.1:9216`）传入的 `query.*` **不会自动执行 `decodeURIComponent`**。
3. 后端仅做了 `.replace(/ /g, '+')` 而未在含 `%` 时执行 `decodeURIComponent`；Node.js `Buffer.from(..., 'base64')` 会静默跳过 `%` 并把 `2B`/`2F`/`3D` 当作有效 Base64 字符，每出现一次即造成 6-bit 移位。
4. 解码后未校验字符集与严格 UTF-8（`fatal: true`），也未使用临时文件原子替换，导致 `.toString('utf-8')` 将非法字节转为 `U+FFFD` 后直接覆盖原文件。

## 规范约束
所有通过 URL query 接收 Base64 的 TaiChi Worker（如 `worker/antigravity_file_api.js`、`worker/antigravity_kitty_api.js`、`worker/model_search_prefs_api.js`）必须：
1. 若参数包含 `%`，先 `decodeURIComponent`，再 `.replace(/ /g, '+').trim()`；
2. 校验 Base64 合法字符集（`/^[A-Za-z0-9+/]*={0,2}$/`）与长度模 4；
3. 对文本写入使用 `new TextDecoder('utf-8', { fatal: true })`，解码失败立即返回错误；
4. 写盘必须采用同目录临时文件 + `fs.renameSync` 原子写入。
