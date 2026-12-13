---
title: Blender 5.0 macOS Cycles Metal path_cache_get 启动竞态崩溃防坑
description: Blender 5.0 macOS >=15.4 Cycles Metal startup crash (NSInvalidArgumentException
  in MetalKernelPipeline::compile) caused by lockless std::string UAF race in ccl::path_cache_get()
  when XDG_CACHE_HOME >= 23 bytes; fix by setting CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1
  before first render.
date: '2026-12-13'
---

# Blender 5.0 macOS Cycles Metal `path_cache_get()` 启动竞态崩溃防坑（NSInvalidArgumentException）

## 症状
在 macOS >= 15.4 上使用 Blender 5.0 Python 模块（`bpy`）启用 Cycles `METAL` GPU 渲染时，首帧随机触发进程中止（exit 134）：
```
*** Terminating app due to uncaught exception 'NSInvalidArgumentException', reason: '*** -[NSURL initFileURLWithPath:]: nil string parameter'
ccl::MetalKernelPipeline::compile()
ccl::ShaderCache::compile_thread_func()
```

## 根因（ARM64 反汇编实证）
- 上游 Blender 5.0 `ccl::path_cache_get()`（`intern/cycles/util/path.cpp`）对静态 `std::string cached_cache_path` 未加互斥锁；
- macOS >= 15.4 默认开启 `MTLBinaryArchive` 磁盘缓存，首帧多个 `ShaderCache` 编译线程并发读取 `XDG_CACHE_HOME`（当路径长度 `>= 23` 字节超过 libc++ SSO 阈值时走堆分配），触发并发 `operator delete` UAF 产生非法 UTF-8 字节，导致 `[NSString stringWithUTF8String:]` 返回 `nil` 并使 `[NSURL fileURLWithPath:nil]` 抛异常崩溃。

## 铁律避坑方案
在进程首次执行 Cycles Metal 渲染前（例如 `_configure_cycles_device()` 中），务必设置：
```python
import os
os.environ.setdefault("CYCLES_METAL_DISABLE_BINARY_ARCHIVES", "1")
```
该开关令 `MetalKernelPipeline::should_use_binary_archive()` 直接返回 `false`，彻底绕开 `ccl::path_cache_get()` 与 `[NSURL fileURLWithPath:]`，零性能损耗且保留完整的进程内 Metal ShaderCache 复用。
