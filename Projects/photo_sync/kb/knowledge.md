# Photo Sync Agent Knowledge Base

This document serves as the index for all architectural constraints.

## Constraints
1. **Schema-First**: `core_schema.rb` is strictly read-only for agents. It dictates the Database DDL and the memory entities. Do not alter it dynamically.
2. **Data Flow**: External inputs -> `dry-struct` (Entity) -> Amber Context -> Sequel Repo.
3. **Anti-Corruption**: Amber rules must use `src/adapters/` and `src/repositories/` to execute external side effects.
- [PhotoSync 架构、双库设计与运行环境拓扑](architecture_and_env.md): PhotoSync 三层架构实际目录布局、PG+SQLite 双库设计、独立 PVE + Mutagen 同步隔离规范及凭证安全配置。
