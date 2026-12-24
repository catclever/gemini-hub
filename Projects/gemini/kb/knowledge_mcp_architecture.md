---
title: Knowledge Management MCP Architecture
description: Dual-track cross-platform Knowledge Management MCP architecture (knowledge_mcp_server.py
  + agy_meta.py) with domain sectioning, atomic pitfalls-to-graveyard sync, self-pollution-free
  search, and low-noise Top-K kb_audit.
date: '2026-12-24'
---

# Knowledge Management MCP Architecture (`knowledge-manager`)

## 1. Dual-Track Design Philosophy
To guarantee 100% zero-compile portability across local macOS, PVE Linux, and Google Cloud Remote Agent sandboxes (`catclever/gemini-hub`), knowledge governance operates on a dual-track architecture sharing the exact same underlying `~/.gemini/Projects/<project>/kb/` Markdown + YAML Frontmatter format:

1. **Antigravity Ecosystem (`config/scripts/knowledge_mcp_server.py`)**:
   - **Runtime**: Standalone PEP 723 Python script executed via `uv run` (`mcp`, `pyyaml` only), homologous with `kanban_mcp_server.py`.
   - **Project Resolution**: Dynamically loads `agy_meta.py` via `PROJECTS_ROOT`, relative `../../Projects`, and `~/.gemini/Projects`, requiring an explicit `project` parameter (`<project_name>` or `$PWD`) on all tools.
   - **Zero-Compile Cloud Readiness**: Tracked directly inside `catclever/gemini-hub`, enabling instant execution on macOS (`arm64`), PVE (`Linux x86_64`), and Google Cloud Remote Agents without platform-specific Rust binaries.
   - **Flat Physical Path Invariant**: All Active cards remain flat at `kb/<filename>.md` (and Graveyard cards at `kb/graveyard/<filename>.md`), preserving 100% compatibility with `EnginEdge` and relative links while logical domain grouping is maintained via Frontmatter `domain` + `knowledge.md` `## <domain>` sections.
2. **EnginEdge Headless Agent (`EnginEdge` Module K `src/knowledge.rs`)**:
   - Serves standalone headless runs (`enginedge run` / `enginedge bench` via Descartes Watchdog) where EnginEdge operates outside the Antigravity IDE host.

## 2. Standard MCP Tool Matrix (`knowledge-manager`)
- `kb_search(project, query="", scope="all", limit=5, domain="")`:
  - Empty/`"*"` overview mode returns indexes & files in scope (filtered by Frontmatter `domain` & matching `knowledge.md` section when `domain` is set).
  - Keyword search excludes index blobs (`include_indexes=False`) to prevent `knowledge.md` / `grave.md` self-pollution, supports optional `domain` filtering, displays `[scope | domain]` badges, and scores individual `**[Pitfall]**` / orphan bullets from `graveyard/grave.md` when searching graveyard scope without a domain filter.
- `kb_read(project, path)`: Path-traversal-safe (`realpath`-confined) reader for knowledge and graveyard cards.
- `kb_record(project, title, summary, content, scope="active", filename="", domain="", pitfalls=None)`:
  - Atomically writes YAML Frontmatter (`title`, `description`, `date`, optional `domain`) + Markdown body via `.tmp` + `os.replace`.
  - Maintains `kb/knowledge.md` by `## <domain>` sections (also recognizing annotated headers such as `## 7. 中文说明 (\`<domain>\`)`), moving cards cleanly across sections without duplicates and keeping uncategorized insertions before the first `##` heading on sectioned indexes.
  - When `pitfalls: list[str]` is provided, atomically syncs `- **[Pitfall]** ... *(来源: [title](../<filename>.md))*` entries into `kb/graveyard/grave.md` (idempotently replacing prior pitfalls for the same source link; leaving existing pitfalls untouched when omitted).
- `kb_audit(project, proposal, top_k=8, domain="")`:
  - Pre-presentation gateway auditing proposals against ALL graveyard cards + inline pitfalls (deduplicated via `_parse_grave_index` so each grave card fires at most once) and relevance-ranked Top-K Active architectural constraints (optionally filtered by `domain`).
  - Applies English + curated Chinese stopwords (`同时/方案/新增/研究/阶段` 等) and CJK grammatical-particle splitting before bigram extraction.
  - Eliminates full `knowledge.md` verbatim dumping (replaced with a compact `## Knowledge Base Coverage` summary) and caps `graveyard/grave.md` preview at 3,500 chars to prevent 50KB context bloat.
