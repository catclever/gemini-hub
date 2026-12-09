# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "mcp",
#     "pyyaml"
# ]
# ///

import os
import sys
import glob
import re
import yaml
from mcp.server.mcpserver import MCPServer
from typing import Literal

# Ensure agy_meta can be imported across Mac, PVE Linux, and Cloud containers
for _candidate_path in (
    os.environ.get("PROJECTS_ROOT"),
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../../Projects")),
    "/workspace/gemini-hub/Projects",
    os.path.expanduser("~/.gemini/Projects"),
):
    if _candidate_path and _candidate_path not in sys.path:
        sys.path.append(_candidate_path)

import agy_meta

# Enforced strict schemas
StatusEnum = Literal['backlog', 'active', 'in_review', 'completed']
PriorityEnum = Literal['low', 'medium', 'high']

VALID_STATUSES = {'backlog', 'active', 'in_review', 'completed'}

STATUS_MAPPING = {
    # Backlog synonyms
    "todo": "backlog", "to-do": "backlog", "to_do": "backlog", "pending": "backlog",
    "open": "backlog", "planned": "backlog", "draft": "backlog", "queued": "backlog",
    "new": "backlog", "blocked": "backlog",

    # Active synonyms
    "in_progress": "active", "in-progress": "active", "in progress": "active",
    "progress": "active", "doing": "active", "running": "active", "wip": "active",
    "started": "active", "ongoing": "active",

    # In Review synonyms
    "review": "in_review", "reviewing": "in_review", "in-review": "in_review",
    "in review": "in_review", "testing": "in_review", "qa": "in_review",
    "verify": "in_review", "verifying": "in_review",

    # Completed synonyms
    "done": "completed", "finished": "completed", "complete": "completed",
    "closed": "completed", "resolved": "completed", "merged": "completed",
    "success": "completed", "passed": "completed"
}

def normalize_status_value(raw: any) -> str:
    if raw is None:
        return "backlog"
    norm = str(raw).strip().lower().replace(" ", "_").replace("-", "_")
    if norm in VALID_STATUSES:
        return norm
    if norm in STATUS_MAPPING:
        return STATUS_MAPPING[norm]
    return "backlog"

SESSION_UUID_RE = re.compile(
    r"^(?:conversation://)?([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\Z",
    re.IGNORECASE,
)

def normalize_session_value(raw: any) -> str | None:
    """Validate and canonicalize a task session identifier.

    Accepts None, empty/null-like strings ('', 'null', '~', 'none'), a raw UUID,
    or 'conversation://<uuid>' (case-insensitive). Valid values are canonicalized
    to 'conversation://<uuid-lower>'. Raises ValueError for invalid non-empty strings.
    """
    if raw is None:
        return None

    s = str(raw).strip()
    while len(s) >= 2 and s[0] == s[-1] and s[0] in ("'", '"'):
        s = s[1:-1].strip()

    if not s or s.lower() in ("null", "~", "none"):
        return None

    match = SESSION_UUID_RE.match(s)
    if not match:
        raise ValueError(
            f"Invalid session identifier {raw!r}. "
            "Expected a UUID (e.g. 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx') "
            "or 'conversation://<uuid>'."
        )

    return f"conversation://{match.group(1).lower()}"

mcp = MCPServer("KanbanTaskManager")

def resolve_project_tasks_dir(project: str) -> tuple[str, str]:
    if not project or not str(project).strip():
        raise ValueError("Project identifier or workspace path cannot be empty.")
    
    meta_dir = agy_meta.get_meta_dir(project)
    if not meta_dir or not os.path.exists(meta_dir):
        valid_projects = agy_meta.list_valid_projects()
        sample = ", ".join(valid_projects[:10]) + ("..." if len(valid_projects) > 10 else "")
        raise ValueError(
            f"Invalid project or workspace path '{project}'. "
            f"Could not resolve canonical metadata directory via agy_meta.py. "
            f"Available valid projects: [{sample}]"
        )
    
    canonical_name = os.path.basename(meta_dir)
    tasks_dir = os.path.join(meta_dir, "tasks")
    os.makedirs(tasks_dir, exist_ok=True)
    return canonical_name, tasks_dir

def parse_frontmatter(content: str):
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)", content, re.DOTALL)
    if match:
        return yaml.safe_load(match.group(1)) or {}, match.group(2)
    return {}, content

def format_frontmatter(metadata: dict, body: str) -> str:
    fm = yaml.dump(metadata, sort_keys=False, allow_unicode=True)
    body_str = body.strip()
    if body_str:
        return f"---\n{fm}---\n\n{body_str}\n"
    return f"---\n{fm}---\n"

def generate_default_task_body(title: str, status: str, description: str = "") -> str:
    """Generates standard Markdown body for a task card."""
    t = title.strip() or "Untitled Task"
    desc = description.strip() if description else ""
    
    if desc:
        if desc.startswith("#"):
            return f"{desc}\n"
        if status == "completed":
            return (
                f"# {t}\n\n"
                f"## 变更概述\n"
                f"{desc}\n\n"
                f"## 验证结论\n"
                f"- [x] 核心逻辑已实现并通过验证\n"
            )
        else:
            return (
                f"# {t}\n\n"
                f"## 任务目标与背景\n"
                f"{desc}\n\n"
                f"## 实施要点\n"
                f"<!-- 涉及的核心模块、关键逻辑或接口定义 -->\n\n"
                f"## 交付验收清单\n"
                f"- [ ] 核心实现步骤 1\n"
            )
    else:
        if status == "completed":
            return (
                f"# {t}\n\n"
                f"## 变更概述\n"
                f"完成核心功能改造与验证。\n\n"
                f"## 验证结论\n"
                f"- [x] 核心逻辑已实现并通过验证\n"
            )
        else:
            return (
                f"# {t}\n\n"
                f"## 任务目标与背景\n"
                f"待补充具体需求背景。\n\n"
                f"## 实施要点\n"
                f"<!-- 涉及的核心模块、关键逻辑或接口定义 -->\n\n"
                f"## 交付验收清单\n"
                f"- [ ] 核心实现步骤 1\n"
            )

def _extract_task_number(filename: str) -> int | None:
    """Extracts the integer task sequence number from a task .md filename (basename or path)."""
    base = os.path.basename(filename)
    if not base.endswith(".md"):
        return None
    # Check suffix like _056.md or -056.md
    m = re.search(r"[-_](\d+)\.md$", base)
    if m:
        return int(m.group(1))
    # Check prefix like task_001_...md or 001_...md
    m = re.search(r"^(?:task[-_]?)?(\d+)[-_]", base, re.IGNORECASE)
    if m:
        return int(m.group(1))
    return None

def _iter_hot_task_files(tasks_dir: str):
    """Yields full paths of task .md files in tasks_dir root (non-recursive)."""
    if not os.path.isdir(tasks_dir):
        return
    for fname in sorted(os.listdir(tasks_dir)):
        if not fname.endswith(".md"):
            continue
        full_path = os.path.join(tasks_dir, fname)
        if os.path.isfile(full_path):
            yield full_path

def _iter_archive_task_files(tasks_dir: str):
    """Yields full paths of task .md files recursively inside tasks_dir/archive, skipping index.md."""
    archive_dir = os.path.join(tasks_dir, "archive")
    if not os.path.isdir(archive_dir):
        return
    for root, dirs, files in os.walk(archive_dir):
        dirs.sort()
        for fname in sorted(files):
            if not fname.endswith(".md") or fname.lower() == "index.md":
                continue
            yield os.path.join(root, fname)

def _is_in_archive(tasks_dir: str, file_path: str) -> bool:
    """Returns True if file_path resides inside tasks_dir/archive."""
    archive_dir = os.path.abspath(os.path.join(tasks_dir, "archive"))
    abs_file_path = os.path.abspath(file_path)
    try:
        return os.path.commonpath([archive_dir, abs_file_path]) == archive_dir
    except ValueError:
        return False

def _resolve_non_colliding_path(target_dir: str, filename: str, tag: str = "restored") -> str:
    """Returns target_dir/filename if available, otherwise disambiguates with a prefix preserving trailing _NNN.md."""
    candidate = os.path.join(target_dir, filename)
    if not os.path.exists(candidate):
        return candidate
    counter = 1
    while os.path.exists(candidate):
        candidate = os.path.join(target_dir, f"{tag}{counter}_{filename}")
        counter += 1
    return candidate

def _escape_md_cell(value: any) -> str:
    """Formats and escapes a value for safe inclusion in a Markdown table cell."""
    if value is None:
        return ""
    text = str(value).replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
    return text.replace("|", "\\|").strip()

def _update_archive_index(tasks_dir: str) -> str | None:
    """Rebuilds tasks_dir/archive/index.md from all archived task markdown files."""
    archive_dir = os.path.join(tasks_dir, "archive")
    if not os.path.isdir(archive_dir):
        return None

    entries = []
    for file_path in _iter_archive_task_files(tasks_dir):
        stem = os.path.basename(file_path)[:-3]
        num = _extract_task_number(file_path)
        rel_path = os.path.relpath(file_path, archive_dir).replace(os.sep, "/")

        meta = {}
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                meta, _ = parse_frontmatter(f.read())
        except Exception:
            meta = {}

        if not isinstance(meta, dict):
            meta = {}

        task_id = meta.get("id") or stem
        title = meta.get("title") or "Untitled"
        raw_tags = meta.get("tags")
        if isinstance(raw_tags, list):
            tags_str = ", ".join(str(t) for t in raw_tags if t is not None)
        elif raw_tags:
            tags_str = str(raw_tags)
        else:
            tags_str = ""
        session = meta.get("session") or ""

        num_display = f"{num:03d}" if num is not None else "-"
        entries.append((
            num if num is not None else -1,
            rel_path,
            (
                _escape_md_cell(num_display),
                _escape_md_cell(task_id),
                _escape_md_cell(title),
                _escape_md_cell(tags_str),
                _escape_md_cell(session),
                _escape_md_cell(rel_path),
            ),
        ))

    entries.sort(key=lambda item: (item[0], item[1]), reverse=True)

    lines = [
        "# Archived Tasks Index",
        "",
        f"Total archived tasks: {len(entries)}",
        "",
        "| # | ID | Title | Tags | Session | File |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for _, _, row in entries:
        lines.append(f"| {' | '.join(row)} |")

    index_path = os.path.join(archive_dir, "index.md")
    with open(index_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return index_path

@mcp.tool()
def list_tasks(project: str) -> str:
    """List all tasks and their exact statuses for a specific project or workspace path."""
    try:
        canonical_name, tasks_dir = resolve_project_tasks_dir(project)
    except ValueError as e:
        return f"Error: {e}"
    
    results = []
    for file_path in sorted(glob.glob(os.path.join(tasks_dir, "*.md"))):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            meta, _ = parse_frontmatter(content)
        except Exception as e:
            sys.stderr.write(f"[KanbanMCP] Skipping unreadable/malformed task {file_path}: {e}\n")
            continue
        if isinstance(meta, dict) and meta:
            task_id = meta.get("id", os.path.basename(file_path).replace(".md", ""))
            status = meta.get("status", "unknown")
            title = meta.get("title", "Untitled")
            results.append(f"[{task_id}] {title} (Status: {status})")
    return "\n".join(results) if results else f"No tasks found for project '{canonical_name}'."

def clean_task_slug(task_id: str, title: str = "") -> str:
    """Strips manual task numbers, prefixes, suffixes, and normalizes into a clean snake_case slug."""
    if not task_id:
        slug = ""
    else:
        s = str(task_id).strip().lower()
        # Remove file extension if present
        s = re.sub(r"\.md$", "", s)
        # Remove prefix numbers like task_001_, task-001-, 001_, t-001_, etc.
        s = re.sub(r"^(?:task|t)?[-_]?\d+[-_]?", "", s)
        # Remove suffix numbers like _001, -001, _1, -1, _056, etc.
        s = re.sub(r"[-_](?:task|t)?\d+$", "", s)
        # Replace non-alphanumeric (except underscores and hyphens) with underscore
        s = re.sub(r"[^\w\-]+", "_", s)
        # Normalize multiple underscores/hyphens
        s = re.sub(r"[-_]+", "_", s).strip("_-")
        slug = s

    if not slug and title:
        # Fallback to slugifying title
        s = str(title).strip().lower()
        s = re.sub(r"[^\w\s\-]+", "", s)
        s = re.sub(r"[\s\-]+", "_", s).strip("_-")
        slug = s

    return slug or "task"

def get_next_task_number(tasks_dir: str) -> int:
    """Finds the highest sequence number across tasks_dir and tasks_dir/archive and returns next number (max + 1)."""
    max_num = 0
    if not os.path.exists(tasks_dir):
        return 1

    for file_path in (*_iter_hot_task_files(tasks_dir), *_iter_archive_task_files(tasks_dir)):
        num = _extract_task_number(file_path)
        if num is not None:
            max_num = max(max_num, num)

    return max_num + 1

def _find_task_in_files(file_paths: list[str], clean_id: str) -> tuple[str | None, str | None]:
    """Searches a list of task .md paths by exact stem, numeric sequence, or bare slug."""
    # 1. Exact match
    for file_path in file_paths:
        stem = os.path.basename(file_path)[:-3]
        if stem == clean_id:
            return stem, file_path

    # 2. Numeric match: e.g. "057" or "57", or "task_057"
    num_match = re.match(r"^(?:task[-_]?)?(\d+)$", clean_id, re.IGNORECASE)
    if num_match:
        target_num = int(num_match.group(1))
        for file_path in file_paths:
            num = _extract_task_number(file_path)
            if num is not None and num == target_num:
                stem = os.path.basename(file_path)[:-3]
                return stem, file_path
        # Pure numeric queries should not fall back to slug matching (which turns digits into "task")
        return None, None

    # 3. Slug match: e.g. "backend_temp_card_expiration" -> backend_temp_card_expiration_*.md
    slug = clean_task_slug(clean_id)
    matches = []
    for file_path in file_paths:
        stem = os.path.basename(file_path)[:-3]
        if clean_task_slug(stem) == slug:
            matches.append((stem, file_path))

    if len(matches) == 1:
        return matches[0]
    elif len(matches) > 1:
        # BUGFIX (numeric sort for duplicate slug matches):
        # 1. Problem: Previously sorted matching task stems lexicographically (`x[0]` descending),
        #    causing zero-padded 3-digit IDs like `slug_999` to rank newer than 4-digit `slug_1000`
        #    ("9" > "1") once task numbers cross 999.
        # 2. Resolution: Sort by `(extracted_number, stem)` descending using `_extract_task_number`,
        #    mapping unnumbered files (`None`) to `-1` so numeric ordering always wins and ties fall back to stem.
        # 3. Caveats: Assumes task sequence numbers are embedded in filenames via supported prefix/suffix
        #    patterns; unnumbered files sort below `#0` (`-1`) and rely on lexicographical stem order.
        matches.sort(
            key=lambda x: (
                num if (num := _extract_task_number(x[1])) is not None else -1,
                x[0],
            ),
            reverse=True,
        )
        return matches[0]

    return None, None

def find_task_file(tasks_dir: str, task_id: str) -> tuple[str | None, str | None]:
    """
    Locates task file in tasks_dir (hot tier first, then recursive tasks_dir/archive fallback).
    Returns (actual_task_id, file_path) or (None, None).
    Supports:
    1. Exact match: task_id.md
    2. Number match: e.g. "057" or "57" -> *_057.md
    3. Slug match: e.g. "backend_temp_card_expiration" -> backend_temp_card_expiration_*.md
    """
    if not os.path.exists(tasks_dir):
        return None, None

    clean_id = str(task_id).strip()
    if clean_id.endswith(".md"):
        clean_id = clean_id[:-3]
    if not clean_id:
        return None, None

    hot_files = list(_iter_hot_task_files(tasks_dir))
    found_id, found_path = _find_task_in_files(hot_files, clean_id)
    if found_path:
        return found_id, found_path

    archive_files = list(_iter_archive_task_files(tasks_dir))
    return _find_task_in_files(archive_files, clean_id)

@mcp.tool()
def update_task_status(
    project: str,
    task_id: str,
    status: StatusEnum,
    session: str = None,
) -> str:
    """Update the status (and optionally bind/update the session) of a specific task.

    Args:
        project: Project name or workspace path.
        task_id: Task ID, bare slug, or task sequence number.
        status: Strict status enum ('backlog', 'active', 'in_review', 'completed').
        session: Optional session identifier (UUID or 'conversation://<uuid>').
            Bind the active Main Conversation ID here when moving a 'backlog' task to 'active'.
            If omitted, None, or whitespace-only, the existing session is preserved.
            Pass 'null', '~', or 'none' to explicitly clear the session (cannot bind a new non-null session while status=='backlog').
    """
    update_session = session is not None and str(session).strip() != ""
    norm_session = None
    backlog_session_cleared = False
    if update_session:
        try:
            norm_session = normalize_session_value(session)
        except ValueError as e:
            return f"Error: {e}"
        if status == "backlog" and norm_session is not None:
            norm_session = None
            backlog_session_cleared = True

    try:
        canonical_name, tasks_dir = resolve_project_tasks_dir(project)
    except ValueError as e:
        return f"Error: {e}"
    
    actual_task_id, file_path = find_task_file(tasks_dir, task_id)
    if not file_path or not os.path.exists(file_path):
        return f"Error: Task '{task_id}' not found in project '{canonical_name}' ({tasks_dir})."
    
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    meta, body = parse_frontmatter(content)
    meta["status"] = status
    if update_session:
        meta["session"] = norm_session
    
    new_content = format_frontmatter(meta, body)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(new_content)

    restored_basename = None
    if _is_in_archive(tasks_dir, file_path):
        if status != "completed":
            dest_path = _resolve_non_colliding_path(tasks_dir, os.path.basename(file_path))
            os.replace(file_path, dest_path)
            restored_basename = os.path.basename(dest_path)
        _update_archive_index(tasks_dir)

    notices = []
    if restored_basename:
        notices.append(f"(auto-restored from archive to {restored_basename})")
    if update_session:
        if backlog_session_cleared:
            notices.append("(backlog task: cleared supplied session; bind session when moving to 'active')")
        elif norm_session:
            notices.append(f"(session: {norm_session})")
        else:
            notices.append("(session cleared)")
    suffix = f" {' '.join(notices)}" if notices else ""

    return f"Successfully updated [{canonical_name}] {actual_task_id} status to '{status}'{suffix}."

@mcp.tool()
def create_task(
    project: str,
    task_id: str = "",
    title: str = "",
    status: StatusEnum = 'backlog',
    priority: PriorityEnum = 'medium',
    tags: list[str] = None,
    session: str = None,
    description: str = ""
) -> str:
    """Create a new task in the Kanban board with strictly enforced schema, automatic sequence numbering, and rich markdown scaffolding.
    NOTE: Do NOT manually write task sequence numbers (e.g. _001, _042) in task_id;
    the MCP server will automatically strip any manual numbers and assign the next sequential number.
    Session rule: Unstarted 'backlog' tasks MUST leave session empty (any supplied session is omitted/cleared to None when status=='backlog').
    Pass session (UUID or 'conversation://<uuid>', canonicalized to 'conversation://<uuid>') only when creating 'active'/'in_review'/'completed' tasks, or bind it later via update_task_status upon starting work."""
    try:
        normalized_session = normalize_session_value(session)
        canonical_name, tasks_dir = resolve_project_tasks_dir(project)
    except ValueError as e:
        return f"Error: {e}"

    backlog_session_omitted = False
    if status == 'backlog' and normalized_session is not None:
        normalized_session = None
        backlog_session_omitted = True
    
    clean_slug = clean_task_slug(task_id, title)
    next_num = get_next_task_number(tasks_dir)
    final_task_id = f"{clean_slug}_{next_num:03d}"
    
    # Avoid collision in rare edge cases
    while (
        os.path.exists(os.path.join(tasks_dir, f"{final_task_id}.md"))
        or os.path.exists(os.path.join(tasks_dir, "archive", f"{final_task_id}.md"))
    ):
        next_num += 1
        final_task_id = f"{clean_slug}_{next_num:03d}"
    
    file_path = os.path.join(tasks_dir, f"{final_task_id}.md")
    final_title = title or clean_slug.replace("_", " ").title()
    
    meta = {
        "id": final_task_id,
        "title": final_title,
        "status": status,
        "priority": priority,
        "tags": tags or [],
        "session": normalized_session
    }
    
    body = generate_default_task_body(final_title, status, description)
    new_content = format_frontmatter(meta, body)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(new_content)
        
    notice = (
        " (backlog task: omitted session; bind session via update_task_status when moving to 'active')"
        if backlog_session_omitted
        else ""
    )
    return f"Successfully created task [{canonical_name}] {final_task_id} (assigned #{next_num:03d}).{notice}"

@mcp.tool()
def update_task_content(
    project: str,
    task_id: str,
    content: str,
    mode: Literal['append', 'replace'] = 'append'
) -> str:
    """Update or append markdown content to an existing task card.
    
    Args:
        project: Project name or workspace path.
        task_id: Task ID, bare slug, or task sequence number.
        content: Markdown content to append or replace.
        mode: 'append' to add to existing content, 'replace' to overwrite the markdown body.
    """
    try:
        canonical_name, tasks_dir = resolve_project_tasks_dir(project)
    except ValueError as e:
        return f"Error: {e}"
        
    actual_task_id, file_path = find_task_file(tasks_dir, task_id)
    if not file_path or not os.path.exists(file_path):
        return f"Error: Task '{task_id}' not found in project '{canonical_name}' ({tasks_dir})."
        
    with open(file_path, "r", encoding="utf-8") as f:
        file_text = f.read()
        
    meta, body = parse_frontmatter(file_text)
    
    if mode == 'replace':
        new_body = content.strip() + "\n"
    else:
        existing = body.strip()
        addition = content.strip()
        if existing:
            new_body = f"{existing}\n\n{addition}\n"
        else:
            title = meta.get("title", actual_task_id)
            new_body = f"# {title}\n\n{addition}\n"
            
    new_content = format_frontmatter(meta, new_body)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(new_content)
        
    return f"Successfully updated content for [{canonical_name}] {actual_task_id} (mode: {mode})."

@mcp.tool()
def archive_tasks(project: str, keep_recent: int = 30, dry_run: bool = False) -> str:
    """Archive older completed tasks from tasks/ into tasks/archive/ and refresh tasks/archive/index.md."""
    if keep_recent < 0:
        return f"Error: keep_recent must be >= 0 (got {keep_recent})."

    try:
        canonical_name, tasks_dir = resolve_project_tasks_dir(project)
    except ValueError as e:
        return f"Error: {e}"

    completed_tasks = []
    for file_path in _iter_hot_task_files(tasks_dir):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                meta, _ = parse_frontmatter(f.read())
        except Exception as e:
            sys.stderr.write(f"[KanbanMCP] Skipping unreadable/malformed task {file_path}: {e}\n")
            continue
        if isinstance(meta, dict) and meta.get("status") == "completed":
            num = _extract_task_number(file_path)
            mtime = os.path.getmtime(file_path)
            filename = os.path.basename(file_path)
            task_id = meta.get("id") or filename[:-3]
            completed_tasks.append((
                num if num is not None else -1,
                mtime,
                filename,
                task_id,
                file_path,
            ))

    completed_tasks.sort(key=lambda item: (item[0], item[1], item[2]), reverse=True)
    kept_tasks = completed_tasks[:keep_recent]
    to_archive = completed_tasks[keep_recent:]

    if dry_run:
        lines = [
            f"[Dry Run] Project '{canonical_name}': found {len(completed_tasks)} completed hot-tier task(s); "
            f"would keep {len(kept_tasks)} and archive {len(to_archive)}."
        ]
        if to_archive:
            lines.append("Would archive:")
            for _, _, filename, task_id, _ in to_archive:
                lines.append(f" - {task_id} ({filename})")
        if kept_tasks:
            lines.append("Would keep in hot tier:")
            for _, _, filename, task_id, _ in kept_tasks:
                lines.append(f" - {task_id} ({filename})")
        return "\n".join(lines)

    if not to_archive:
        if os.path.isdir(os.path.join(tasks_dir, "archive")):
            _update_archive_index(tasks_dir)
        return (
            f"No completed tasks archived for [{canonical_name}] "
            f"(kept all {len(kept_tasks)} completed task(s) in hot tier; keep_recent={keep_recent})."
        )

    archive_dir = os.path.join(tasks_dir, "archive")
    os.makedirs(archive_dir, exist_ok=True)

    archived_ids = []
    for _, _, filename, task_id, src_path in to_archive:
        dest_path = _resolve_non_colliding_path(archive_dir, filename, tag="archived")
        os.replace(src_path, dest_path)
        archived_ids.append(task_id)

    index_path = _update_archive_index(tasks_dir)
    preview = ", ".join(archived_ids[:10]) + ("..." if len(archived_ids) > 10 else "")
    return (
        f"Successfully archived {len(archived_ids)} completed task(s) for [{canonical_name}] "
        f"(kept {len(kept_tasks)} in hot tier; index updated at {index_path}): {preview}"
    )

@mcp.tool()
def normalize_all_tasks() -> str:
    """Scan all project task markdown files across ~/.gemini/Projects and fix invalid status fields, missing frontmatters, and empty bodies."""
    if hasattr(agy_meta, "_resolve_gemini_roots"):
        projects_root, _ = agy_meta._resolve_gemini_roots()
    else:
        projects_root = os.path.expanduser("~/.gemini/Projects")
    pattern = os.path.join(projects_root, "*", "tasks", "*.md")
    files = glob.glob(pattern)
    
    fixed_count = 0
    total_count = len(files)
    details = []

    for file_path in files:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            meta, body = parse_frontmatter(content)
            modified = False

            if not meta:
                task_id = os.path.basename(file_path).replace(".md", "")
                title_match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
                title = title_match.group(1).strip() if title_match else task_id
                
                checked_boxes = content.count("- [x]")
                unchecked_boxes = content.count("- [ ]")
                status = "completed" if (checked_boxes > 0 and unchecked_boxes == 0) else "backlog"

                meta = {
                    "id": task_id,
                    "title": title,
                    "status": status,
                    "priority": "medium",
                    "tags": []
                }
                body = content.strip() if content.strip() else generate_default_task_body(title, status)
                modified = True
                details.append(f"Synthesized frontmatter for {os.path.relpath(file_path, projects_root)} (status: {status})")
            else:
                task_id = os.path.basename(file_path).replace(".md", "")
                if not meta.get("id"):
                    meta["id"] = task_id
                    modified = True
                    details.append(f"Injected missing id '{task_id}' into {os.path.relpath(file_path, projects_root)}")

                current_status = meta.get("status")
                normalized_status = normalize_status_value(current_status)

                raw_status_match = re.search(r"^status:\s*(.+)$", content, re.MULTILINE)
                raw_val = raw_status_match.group(1).strip() if raw_status_match else ""

                if current_status != normalized_status or raw_val != normalized_status:
                    meta["status"] = normalized_status
                    modified = True
                    details.append(f"Normalized {os.path.relpath(file_path, projects_root)}: '{raw_val or current_status}' -> '{normalized_status}'")

                # Auto-heal empty body
                if not body or not body.strip():
                    title = meta.get("title", task_id)
                    body = generate_default_task_body(title, normalized_status)
                    modified = True
                    details.append(f"Synthesized body scaffold for {os.path.relpath(file_path, projects_root)}")

            if modified:
                new_content = format_frontmatter(meta, body)
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(new_content)
                fixed_count += 1
        except Exception as e:
            sys.stderr.write(f"[KanbanMCP] Error processing {file_path}: {e}\n")

    summary = f"Scanned {total_count} tasks across all projects; normalized {fixed_count} task(s)."
    if details:
        summary += "\n" + "\n".join(f" - {d}" for d in details)
    sys.stderr.write(f"[KanbanMCP Startup] {summary}\n")
    return summary

if __name__ == "__main__":
    normalize_all_tasks()
    mcp.run()
