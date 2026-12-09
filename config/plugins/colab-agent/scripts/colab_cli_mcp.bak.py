# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "mcp",
# ]
# ///

from __future__ import annotations

import asyncio
import base64
from dataclasses import dataclass
from datetime import datetime
import glob
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import shlex
import shutil
import subprocess
import sys
import time
from typing import Any, Literal, Optional
import uuid

from mcp.server.mcpserver import MCPServer

AuthMode = Literal["default", "oauth2", "adc"]
GpuType = Literal["T4", "L4", "G4", "A100", "H100"]
TpuType = Literal["v5e1", "v6e1"]
SyncMode = Literal["auto", "mutagen", "rsync"]
WorkerTier = Literal["dev", "ops", "pro"]

MAX_OUTPUT_CHARS = 32768
HEAD_KEEP_CHARS = 8192
TAIL_KEEP_CHARS = 24000

PVE_HOST = os.environ.get("COLAB_PVE_HOST", "Antigravity").strip() or "Antigravity"
PVE_STAGING_ROOT = (
    os.environ.get("COLAB_PVE_STAGING_ROOT", "/root/colab_staging").strip()
    or "/root/colab_staging"
)

_SSH_CONTROL_PATH = "/tmp/colab_pve_ssh_%r@%h:%p"
_PVE_COLAB_ENV_PREFIX = (
    'export PATH="/root/.local/bin:/usr/local/bin:/usr/bin:/bin:$PATH"; '
    "export NO_COLOR=1 TERM=dumb CLICOLOR=0 PYTHONUNBUFFERED=1 "
    "OAUTHLIB_RELAX_TOKEN_SCOPE=1;"
)
_PLAINTEXT_KEYRING_RC = (
    "[backend]\ndefault-keyring=keyrings.alt.file.PlaintextKeyring\n"
)

DEFAULT_SYNC_EXCLUDES: tuple[str, ...] = (
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "*.pyc",
    ".pytest_cache",
    "node_modules",
    ".DS_Store",
    "dist",
    "build",
    "target",
    "*.safetensors",
    "*.pt",
    "*.ckpt",
    "*.bin",
    "*.pth",
)

TIER_MODEL_MAP: dict[str, list[str]] = {
    "dev": ["gemini-4-hydrogen-high", "gemini-3.8-flash-high", "gemini-3.8-flash"],
    "ops": [
        "gemini-3.8-flash-medium",
        "gemini-4-hydrogen-medium",
        "gemini-4-hydrogen-low",
        "gemini-4-hydrogen-high",
        "gemini-3.8-flash",
    ],
    "pro": [
        "gemini-4-carbon-high",
        "gemini-4-argon-high",
        "gemini-4-hydrogen-xhigh",
        "gemini-4-hydrogen-high",
        "gemini-3.1-pro-high",
    ],
}

_ANSI_RE = re.compile(
    r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\r"
)

mcp = MCPServer("ColabCLI")


# ---------------------------------------------------------------------------
# Multi-Account Config & Profile Resolution (Dynamic Fresh Read)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ColabAccountProfile:
    name: str
    email: str
    tier: str
    pve_home: str
    local_home: str
    notes: str = ""
    is_legacy_home: bool = False
    is_default: bool = False


def resolve_exec_mode() -> str:
    """Resolve execution mode (`local` vs `pve_bridge`) with env override and recursion guard."""
    override = os.environ.get("COLAB_EXEC_MODE", "").strip().lower()
    if override in ("local", "pve_bridge"):
        return override
    return "pve_bridge" if sys.platform == "darwin" else "local"


def get_accounts_config_path() -> Path:
    """Return the path to `accounts.json`, honoring `COLAB_ACCOUNTS_CONFIG` if set."""
    override = os.environ.get("COLAB_ACCOUNTS_CONFIG", "").strip()
    if override:
        return Path(os.path.expanduser(override))
    return Path(__file__).resolve().parent.parent / "accounts.json"


def load_accounts_config() -> dict[str, Any]:
    """Read `accounts.json` freshly from disk on every call (never cached)."""
    cfg_path = get_accounts_config_path()
    if not cfg_path.is_file():
        return {}
    raw_text = cfg_path.read_text(encoding="utf-8")
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Malformed JSON in accounts config {cfg_path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(
            f"Invalid accounts config at {cfg_path}: expected a JSON object at top level."
        )
    accounts = data.get("accounts")
    if accounts is not None and not isinstance(accounts, dict):
        raise ValueError(
            f"Invalid accounts config at {cfg_path}: `accounts` must be a JSON object."
        )
    return data


def is_legacy_profile_home(
    profile: ColabAccountProfile | dict[str, Any], exec_mode: str
) -> bool:
    """Return True if the profile targets the legacy home (`/root` on PVE or `~` locally)."""
    if isinstance(profile, ColabAccountProfile):
        pve_home = (profile.pve_home or "").strip()
        local_home = (profile.local_home or "").strip()
    else:
        pve_home = str(profile.get("pve_home", "") or "").strip()
        local_home = str(profile.get("local_home", "") or "").strip()

    mode = (exec_mode or resolve_exec_mode()).strip().lower()
    if mode == "pve_bridge":
        pve_norm = pve_home.rstrip("/") if pve_home != "/" else "/"
        return pve_norm in ("", "/root", "~")

    if local_home in ("", "~", "~/"):
        return True
    try:
        return Path(os.path.expanduser(local_home)).resolve() == Path.home().resolve()
    except OSError:
        return False


def _format_valid_accounts_list(accounts_map: dict[str, Any]) -> str:
    parts: list[str] = []
    for name, entry in accounts_map.items():
        if isinstance(entry, dict) and str(entry.get("email", "") or "").strip():
            parts.append(f"{name} ({str(entry['email']).strip()})")
        else:
            parts.append(str(name))
    return ", ".join(parts) if parts else "(none)"


def _lookup_account_entry(
    accounts_map: dict[str, Any], selector: str
) -> Optional[tuple[str, dict[str, Any]]]:
    sel_lower = selector.strip().lower()
    if not sel_lower:
        return None
    for name, entry in accounts_map.items():
        if not isinstance(entry, dict):
            continue
        if name.strip().lower() == sel_lower:
            return name, entry
    for name, entry in accounts_map.items():
        if not isinstance(entry, dict):
            continue
        email = str(entry.get("email", "") or "").strip().lower()
        if email and email == sel_lower:
            return name, entry
    return None


def resolve_colab_account(colab_account: str = "") -> ColabAccountProfile:
    """Resolve a Google Colab account profile dynamically from `accounts.json`.

    Resolution priority:
      1. Explicit `colab_account` (case-insensitive alias or email; fails fast if unknown)
      2. `COLAB_ACCOUNT` env var (fails fast if invalid)
      3. `default_account` in `accounts.json` (fails fast if invalid)
      4. Synthetic legacy `/root` / `~` fallback ONLY when `accounts.json` does not exist
         and no explicit/env account was requested.
    """
    cfg_path = get_accounts_config_path()
    explicit = (colab_account or "").strip()
    env_acct = os.environ.get("COLAB_ACCOUNT", "").strip()
    exec_mode = resolve_exec_mode()

    if not cfg_path.is_file():
        if explicit and explicit.lower() != "default":
            raise ValueError(
                f"Unknown colab_account {explicit!r}: accounts config not found at {cfg_path}. "
                "Configured accounts: (none)."
            )
        if env_acct and env_acct.lower() != "default":
            raise ValueError(
                f"Unknown COLAB_ACCOUNT {env_acct!r}: accounts config not found at {cfg_path}. "
                "Configured accounts: (none)."
            )
        return ColabAccountProfile(
            name="default",
            email="",
            tier="",
            pve_home="/root",
            local_home="~",
            notes="Synthetic legacy fallback (accounts.json not found)",
            is_legacy_home=True,
            is_default=True,
        )

    config = load_accounts_config()
    accounts_map = config.get("accounts")
    if not isinstance(accounts_map, dict) or not accounts_map:
        raise ValueError(
            f"Accounts config at {cfg_path} defines no accounts under `accounts`."
        )

    valid_str = _format_valid_accounts_list(accounts_map)
    config_default = str(config.get("default_account", "") or "").strip()

    # Determine effective default name for the `is_default` marker
    effective_default_name = ""
    if env_acct and env_acct.lower() != "default":
        env_match = _lookup_account_entry(accounts_map, env_acct)
        if env_match is not None:
            effective_default_name = env_match[0]
    elif config_default:
        cfg_match = _lookup_account_entry(accounts_map, config_default)
        if cfg_match is not None:
            effective_default_name = cfg_match[0]

    # Priority 1: Explicit parameter
    if explicit and explicit.lower() != "default":
        matched = _lookup_account_entry(accounts_map, explicit)
        if matched is None:
            raise ValueError(
                f"Unknown colab_account {explicit!r}. Valid accounts: {valid_str} "
                f"(config: {cfg_path})."
            )
    # Priority 2: COLAB_ACCOUNT env var
    elif env_acct and env_acct.lower() != "default":
        matched = _lookup_account_entry(accounts_map, env_acct)
        if matched is None:
            raise ValueError(
                f"Unknown COLAB_ACCOUNT {env_acct!r}. Valid accounts: {valid_str} "
                f"(config: {cfg_path})."
            )
    # Priority 3: accounts.json default_account
    else:
        if not config_default:
            raise ValueError(
                f"No `default_account` configured in {cfg_path}. Valid accounts: {valid_str}."
            )
        matched = _lookup_account_entry(accounts_map, config_default)
        if matched is None:
            raise ValueError(
                f"Configured default_account {config_default!r} not found in {cfg_path}. "
                f"Valid accounts: {valid_str}."
            )

    canonical_name, entry = matched
    profile_dict = {
        "pve_home": str(entry.get("pve_home", "") or "").strip(),
        "local_home": str(entry.get("local_home", "") or "").strip(),
    }
    return ColabAccountProfile(
        name=canonical_name,
        email=str(entry.get("email", "") or "").strip(),
        tier=str(entry.get("tier", "") or "").strip(),
        pve_home=profile_dict["pve_home"],
        local_home=profile_dict["local_home"],
        notes=str(entry.get("notes", "") or "").strip(),
        is_legacy_home=is_legacy_profile_home(profile_dict, exec_mode),
        is_default=(
            bool(effective_default_name)
            and canonical_name.lower() == effective_default_name.lower()
        ),
    )


def _validate_colab_account_or_error(
    colab_account: str,
) -> tuple[Optional[ColabAccountProfile], Optional[str]]:
    try:
        return resolve_colab_account(colab_account), None
    except ValueError as exc:
        return None, f"exit_code: 2\nerror: [ERROR] {exc}"


def _profile_login_cmd(profile_name: str, exec_mode: str) -> str:
    if exec_mode == "pve_bridge":
        return f"ssh {PVE_HOST} -t 'colab-as {profile_name} usage'"
    return f"colab-as {profile_name} usage"


def _detect_auth_required(stdout: str, stderr: str) -> bool:
    combined = f"{stdout or ''}\n{stderr or ''}"
    if "Enter the authorization code:" in combined:
        return True
    if "accounts.google.com/o/oauth2" in combined and "EOF" in combined:
        return True
    return False


def _format_auth_required_hint(profile: ColabAccountProfile) -> str:
    email_part = f" ({profile.email})" if profile.email else ""
    return (
        f"[AUTH_REQUIRED] Colab profile '{profile.name}'{email_part} is not authenticated yet on PVE. "
        f"Ask the user to run once: ssh {PVE_HOST} -t 'colab-as {profile.name} usage'"
    )


def _build_pve_profile_bootstrap_cmd(pve_home: str) -> str:
    home_clean = pve_home.strip().rstrip("/")
    cfg_dir = f"{home_clean}/.config"
    data_dir = f"{home_clean}/.local/share"
    kr_cfg_dir = f"{cfg_dir}/python_keyring"
    kr_data_dir = f"{data_dir}/python_keyring"
    colab_cfg_dir = f"{cfg_dir}/colab-cli"
    kr_rc = f"{kr_cfg_dir}/keyringrc.cfg"
    return (
        f"mkdir -p {shlex.quote(kr_cfg_dir)} {shlex.quote(colab_cfg_dir)} "
        f"{shlex.quote(kr_data_dir)} && chmod 700 {shlex.quote(home_clean)} && "
        f"(test -f {shlex.quote(kr_rc)} || "
        f"(printf '[backend]\\ndefault-keyring=keyrings.alt.file.PlaintextKeyring\\n' "
        f"> {shlex.quote(kr_rc)} && chmod 600 {shlex.quote(kr_rc)}))"
    )


def _ensure_local_profile_dirs(target_home: str) -> None:
    home_clean = os.path.abspath(os.path.expanduser(target_home))
    cfg_dir = os.path.join(home_clean, ".config")
    colab_cfg_dir = os.path.join(cfg_dir, "colab-cli")
    os.makedirs(colab_cfg_dir, exist_ok=True)
    try:
        os.chmod(home_clean, 0o700)
    except OSError:
        pass
    if sys.platform.startswith("linux"):
        kr_cfg_dir = os.path.join(cfg_dir, "python_keyring")
        kr_data_dir = os.path.join(home_clean, ".local", "share", "python_keyring")
        os.makedirs(kr_cfg_dir, exist_ok=True)
        os.makedirs(kr_data_dir, exist_ok=True)
        kr_rc = os.path.join(kr_cfg_dir, "keyringrc.cfg")
        if not os.path.isfile(kr_rc):
            with open(kr_rc, "w", encoding="utf-8") as f:
                f.write(_PLAINTEXT_KEYRING_RC)
            try:
                os.chmod(kr_rc, 0o600)
            except OSError:
                pass


def resolve_colab_bin() -> str:
    """Resolve the installed `colab` CLI executable across host and uv tool paths."""
    candidates = [
        os.environ.get("COLAB_BIN", "").strip(),
        shutil.which("colab") or "",
        os.path.expanduser("~/.local/bin/colab"),
        "/root/.local/bin/colab",
        "/opt/homebrew/bin/colab",
        "/usr/local/bin/colab",
    ]
    for cand in candidates:
        if cand and os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    raise FileNotFoundError(
        "Could not locate executable `colab` binary. Checked COLAB_BIN, PATH, "
        "~/.local/bin/colab, /root/.local/bin/colab, /opt/homebrew/bin/colab, "
        "/usr/local/bin/colab. Install via `uv tool install google-colab-cli`."
    )


def _build_subprocess_env(
    profile: Optional[ColabAccountProfile] = None,
) -> dict[str, str]:
    env = os.environ.copy()
    extra_paths = [
        os.path.expanduser("~/.local/bin"),
        "/root/.local/bin",
        "/opt/homebrew/bin",
        "/usr/local/bin",
        "/usr/bin",
        "/bin",
    ]
    current_parts = [p for p in env.get("PATH", "").split(os.pathsep) if p]
    merged_parts: list[str] = []
    for p in extra_paths + current_parts:
        if p not in merged_parts:
            merged_parts.append(p)
    env["PATH"] = os.pathsep.join(merged_parts)
    env["NO_COLOR"] = "1"
    env["TERM"] = "dumb"
    env["CLICOLOR"] = "0"
    env["PYTHONUNBUFFERED"] = "1"
    env["OAUTHLIB_RELAX_TOKEN_SCOPE"] = "1"

    if profile is not None and not is_legacy_profile_home(profile, "local"):
        target_home = os.path.abspath(os.path.expanduser(profile.local_home.strip()))
        _ensure_local_profile_dirs(target_home)
        env["HOME"] = target_home
        env["XDG_CONFIG_HOME"] = os.path.join(target_home, ".config")
        env["XDG_DATA_HOME"] = os.path.join(target_home, ".local", "share")
        env["OAUTHLIB_RELAX_TOKEN_SCOPE"] = "1"

    return env


def _truncate_text(text: str, limit: int = MAX_OUTPUT_CHARS) -> str:
    if len(text) <= limit:
        return text
    omitted = len(text) - (HEAD_KEEP_CHARS + TAIL_KEEP_CHARS)
    return (
        f"{text[:HEAD_KEEP_CHARS]}\n\n"
        f"... [TRUNCATED {omitted} chars; showing first {HEAD_KEEP_CHARS} + last {TAIL_KEEP_CHARS} chars] ...\n\n"
        f"{text[-TAIL_KEEP_CHARS:]}"
    )


def _strip_ansi(text: str) -> str:
    return _ANSI_RE.sub("", text or "")


def _condense_probe_output(text: str, max_lines: int = 6, max_chars: int = 400) -> str:
    cleaned = _strip_ansi(text or "")
    lines = [ln.strip() for ln in cleaned.splitlines() if ln.strip()]
    return "\n".join(lines[:max_lines])[:max_chars]


def _json_dumps(payload: Any) -> str:
    return json.dumps(payload, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# SSH & Rsync Transport Helpers (pve_bridge)
# ---------------------------------------------------------------------------


def _build_ssh_base_cmd(use_control_master: bool = True) -> list[str]:
    """Build non-interactive SSH base command with keepalive and optional ControlMaster."""
    cmd = [
        "ssh",
        "-o",
        "BatchMode=yes",
        "-o",
        "ConnectTimeout=10",
        "-o",
        "ServerAliveInterval=15",
        "-o",
        "ServerAliveCountMax=3",
    ]
    if use_control_master:
        cmd.extend(
            [
                "-o",
                "ControlMaster=auto",
                "-o",
                "ControlPersist=60",
                "-o",
                f"ControlPath={_SSH_CONTROL_PATH}",
            ]
        )
    else:
        cmd.extend(["-o", "ControlMaster=no"])
    return cmd


def _cleanup_ssh_control_sockets() -> None:
    for sock_path in glob.glob("/tmp/colab_pve_ssh_*"):
        try:
            os.unlink(sock_path)
        except OSError:
            pass


def _run_ssh(
    remote_cmd: str,
    *,
    stdin_text: Optional[str] = None,
    timeout_sec: int = 120,
    retries: int = 1,
) -> subprocess.CompletedProcess[str]:
    """Execute a command on PVE over SSH, auto-recovering from stale ControlMaster sockets."""
    timeout = max(5, int(timeout_sec))
    max_retries = max(0, int(retries))

    for attempt in range(max_retries + 1):
        use_cm = attempt == 0
        cmd = [*_build_ssh_base_cmd(use_control_master=use_cm), PVE_HOST, remote_cmd]
        run_kwargs: dict[str, Any] = {
            "capture_output": True,
            "text": True,
            "encoding": "utf-8",
            "errors": "replace",
            "timeout": timeout,
        }
        if stdin_text is None:
            run_kwargs["stdin"] = subprocess.DEVNULL
        else:
            run_kwargs["input"] = stdin_text

        try:
            proc = subprocess.run(cmd, **run_kwargs)
        except subprocess.TimeoutExpired:
            if use_cm and attempt < max_retries:
                _cleanup_ssh_control_sockets()
                continue
            raise

        if proc.returncode == 255 and use_cm and attempt < max_retries:
            _cleanup_ssh_control_sockets()
            continue
        return proc

    raise RuntimeError("Unreachable SSH retry termination")


def _rsync_ssh_transport() -> str:
    return (
        "ssh -o BatchMode=yes -o ConnectTimeout=10 "
        "-o ServerAliveInterval=15 -o ServerAliveCountMax=3"
    )


def _rsync_to_pve(
    local_path: str,
    remote_dest: str,
    *,
    excludes: Optional[list[str]] = None,
    is_dir: bool = False,
    timeout_sec: int = 300,
) -> subprocess.CompletedProcess[str]:
    """Rsync a local file or directory to PVE, creating destination directories cleanly."""
    expanded = os.path.expanduser(local_path.strip())
    dest_clean = remote_dest.rstrip("/") or "/"
    mkdir_target = dest_clean if is_dir else (posixpath.dirname(dest_clean) or "/")
    mkdir_proc = _run_ssh(f"mkdir -p {shlex.quote(mkdir_target)}", timeout_sec=30)
    if mkdir_proc.returncode != 0:
        raise RuntimeError(
            f"Failed to create PVE directory {mkdir_target!r} (rc={mkdir_proc.returncode}): "
            f"{mkdir_proc.stderr or mkdir_proc.stdout}"
        )

    cmd = ["rsync", "-az", "-e", _rsync_ssh_transport()]
    for pat in excludes or []:
        if pat:
            cmd.extend(["--exclude", pat])

    if is_dir:
        src_arg = f"{expanded.rstrip(os.sep)}/"
        dst_arg = f"{PVE_HOST}:{dest_clean}/"
    else:
        src_arg = expanded
        dst_arg = f"{PVE_HOST}:{dest_clean}"

    cmd.extend([src_arg, dst_arg])
    proc = subprocess.run(
        cmd,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=max(10, int(timeout_sec)),
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"rsync to PVE failed (rc={proc.returncode}): {proc.stderr or proc.stdout}"
        )
    return proc


def _rsync_from_pve(
    remote_src: str,
    local_dest: str,
    *,
    is_dir: bool = False,
    timeout_sec: int = 300,
) -> subprocess.CompletedProcess[str]:
    """Rsync a file or directory from PVE back to the local host."""
    expanded = os.path.expanduser(local_dest.strip())
    src_clean = remote_src.rstrip("/") or "/"

    if is_dir:
        os.makedirs(expanded, exist_ok=True)
        src_arg = f"{PVE_HOST}:{src_clean}/"
        dst_arg = f"{expanded.rstrip(os.sep) or os.sep}{os.sep}"
    else:
        parent = os.path.dirname(os.path.abspath(expanded))
        if parent:
            os.makedirs(parent, exist_ok=True)
        src_arg = f"{PVE_HOST}:{src_clean}"
        dst_arg = expanded

    cmd = ["rsync", "-az", "-e", _rsync_ssh_transport(), src_arg, dst_arg]
    proc = subprocess.run(
        cmd,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=max(10, int(timeout_sec)),
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"rsync from PVE failed (rc={proc.returncode}): {proc.stderr or proc.stdout}"
        )
    return proc


# ---------------------------------------------------------------------------
# Track 1 Helpers (16 colab_* tools + colab_accounts)
# ---------------------------------------------------------------------------


def _is_pve_path(path: str) -> bool:
    return path.strip().startswith("/root/")


def _stage_direct_file(local_path: str) -> str:
    """Stage a local Mac file to PVE under `<PVE_STAGING_ROOT>/_direct/<hash12>/<basename>`."""
    expanded = os.path.expanduser(local_path.strip())
    if _is_pve_path(expanded):
        return expanded
    digest = hashlib.sha256(os.path.abspath(expanded).encode("utf-8")).hexdigest()[:12]
    basename = os.path.basename(expanded) or "file"
    remote_dest = posixpath.join(PVE_STAGING_ROOT, "_direct", digest, basename)
    _rsync_to_pve(expanded, remote_dest, is_dir=False, timeout_sec=300)
    return remote_dest


def _make_pve_download_temp(local_path: str) -> tuple[str, str]:
    expanded_local = os.path.expanduser(local_path.strip())
    run_id = uuid.uuid4().hex[:12]
    basename = os.path.basename(expanded_local) or "artifact"
    remote_temp = posixpath.join(PVE_STAGING_ROOT, "_downloads", run_id, basename)
    return remote_temp, expanded_local


def _cleanup_pve_temp_parent(remote_temp: str) -> None:
    parent = posixpath.dirname(remote_temp)
    if not parent or parent == "/":
        return
    try:
        _run_ssh(f"rm -rf {shlex.quote(parent)}", timeout_sec=30)
    except Exception:
        pass


def _build_global_args(
    auth: AuthMode = "default", config_path: str = "", *, expand_config: bool = True
) -> list[str]:
    args: list[str] = []
    if auth in ("oauth2", "adc"):
        args.extend(["--auth", auth])
    cfg = (config_path or "").strip()
    if cfg:
        args.extend(["--config", os.path.expanduser(cfg) if expand_config else cfg])
    return args


def _format_exec_result(
    proc: subprocess.CompletedProcess[str],
    profile: Optional[ColabAccountProfile] = None,
) -> str:
    raw_stdout = proc.stdout or ""
    raw_stderr = proc.stderr or ""
    stdout_clean = _truncate_text(raw_stdout.rstrip(), MAX_OUTPUT_CHARS // 2)
    stderr_clean = _truncate_text(raw_stderr.rstrip(), MAX_OUTPUT_CHARS // 2)
    out = (
        f"exit_code: {proc.returncode}\n"
        f"stdout:\n{stdout_clean or '(empty)'}\n\n"
        f"stderr:\n{stderr_clean or '(empty)'}"
    )
    if profile is not None and _detect_auth_required(raw_stdout, raw_stderr):
        out += f"\n\n{_format_auth_required_hint(profile)}"
    return out


def _run_colab_cmd(
    subcommand_args: list[str],
    *,
    auth: AuthMode = "default",
    config_path: str = "",
    stdin_text: Optional[str] = None,
    timeout_sec: int = 120,
    colab_account: str = "",
) -> str:
    profile, err = _validate_colab_account_or_error(colab_account)
    if err is not None or profile is None:
        return err or "exit_code: 2\nerror: [ERROR] Invalid Colab account."

    mode = resolve_exec_mode()
    timeout = max(5, int(timeout_sec))

    if mode == "pve_bridge":
        full_args = [
            *_build_global_args(auth=auth, config_path=config_path, expand_config=False),
            *subcommand_args,
        ]
        quoted_args = " ".join(shlex.quote(a) for a in full_args)
        devnull_suffix = " < /dev/null" if stdin_text is None else ""

        if is_legacy_profile_home(profile, "pve_bridge"):
            remote_cmd = f"{_PVE_COLAB_ENV_PREFIX} colab {quoted_args}{devnull_suffix}"
        else:
            pve_home = profile.pve_home.strip().rstrip("/")
            bootstrap_cmd = _build_pve_profile_bootstrap_cmd(pve_home)
            env_prefix = (
                f"env HOME={shlex.quote(pve_home)} "
                f"XDG_CONFIG_HOME={shlex.quote(f'{pve_home}/.config')} "
                f"XDG_DATA_HOME={shlex.quote(f'{pve_home}/.local/share')} "
                f"OAUTHLIB_RELAX_TOKEN_SCOPE=1"
            )
            remote_cmd = (
                f"{_PVE_COLAB_ENV_PREFIX} {bootstrap_cmd} && "
                f"{env_prefix} colab {quoted_args}{devnull_suffix}"
            )

        try:
            proc = _run_ssh(remote_cmd, stdin_text=stdin_text, timeout_sec=timeout)
        except subprocess.TimeoutExpired as exc:
            raw_out = str(exc.stdout or "")
            raw_err = str(exc.stderr or "")
            out_part = _truncate_text(raw_out.strip(), MAX_OUTPUT_CHARS // 2)
            err_part = _truncate_text(raw_err.strip(), MAX_OUTPUT_CHARS // 2)
            msg = (
                f"exit_code: -1 (timeout after {timeout}s)\n"
                f"command: ssh {PVE_HOST} colab {quoted_args}\n"
                f"stdout:\n{out_part or '(empty)'}\n\n"
                f"stderr:\n{err_part or '(empty)'}"
            )
            if _detect_auth_required(raw_out, raw_err):
                msg += f"\n\n{_format_auth_required_hint(profile)}"
            return msg
        except (OSError, RuntimeError) as exc:
            return f"exit_code: -1\ncommand: ssh {PVE_HOST} colab {quoted_args}\nerror: {exc}"
        return _format_exec_result(proc, profile=profile)

    try:
        colab_bin = resolve_colab_bin()
    except FileNotFoundError as exc:
        return f"exit_code: 127\nerror: {exc}"

    cmd = [
        colab_bin,
        *_build_global_args(auth=auth, config_path=config_path, expand_config=True),
        *subcommand_args,
    ]
    run_kwargs: dict[str, Any] = {
        "capture_output": True,
        "text": True,
        "encoding": "utf-8",
        "errors": "replace",
        "env": _build_subprocess_env(profile),
        "timeout": timeout,
    }
    if stdin_text is None:
        run_kwargs["stdin"] = subprocess.DEVNULL
    else:
        run_kwargs["input"] = stdin_text

    try:
        proc = subprocess.run(cmd, **run_kwargs)
    except subprocess.TimeoutExpired as exc:
        raw_out = str(exc.stdout or "")
        raw_err = str(exc.stderr or "")
        out_part = _truncate_text(raw_out.strip(), MAX_OUTPUT_CHARS // 2)
        err_part = _truncate_text(raw_err.strip(), MAX_OUTPUT_CHARS // 2)
        msg = (
            f"exit_code: -1 (timeout after {timeout}s)\n"
            f"command: {' '.join(cmd)}\n"
            f"stdout:\n{out_part or '(empty)'}\n\n"
            f"stderr:\n{err_part or '(empty)'}"
        )
        if _detect_auth_required(raw_out, raw_err):
            msg += f"\n\n{_format_auth_required_hint(profile)}"
        return msg
    except OSError as exc:
        return f"exit_code: -1\ncommand: {' '.join(cmd)}\nerror: {exc}"

    return _format_exec_result(proc, profile=profile)


_run_colab = _run_colab_cmd


# ---------------------------------------------------------------------------
# Live Multi-Account Probing Helpers (Non-Blocking)
# ---------------------------------------------------------------------------


def _has_plaintext_keyring_token(home_dir: str) -> bool:
    kp = os.path.join(
        home_dir.rstrip("/"), ".local", "share", "python_keyring", "keyring_pass.cfg"
    )
    if not os.path.isfile(kp):
        return False
    try:
        if os.path.getsize(kp) <= 0:
            return False
        with open(kp, "r", encoding="utf-8", errors="replace") as f:
            txt = f.read().lower()
        # keyrings.alt.file.PlaintextKeyring escapes '-' -> '_2D' and '_' -> '_5f'
        # (producing `[google_2Dcolab_2Dcli]` and `oauth_5ftoken`).
        return any(
            marker in txt
            for marker in (
                "google-colab-cli",
                "google_2dcolab_2dcli",
                "oauth_token",
                "oauth_5ftoken",
            )
        )
    except OSError:
        return False


def _probe_accounts_pve(
    account_entries: list[dict[str, Any]],
) -> tuple[dict[str, dict[str, Any]], str]:
    probe_specs = [
        {
            "name": item["name"],
            "pve_home": item["pve_home"],
            "is_legacy_home": bool(item["is_legacy_home"]),
        }
        for item in account_entries
    ]
    encoded = base64.b64encode(json.dumps(probe_specs).encode("utf-8")).decode("ascii")
    remote_script = (
        "import base64, json, os, re, shutil, subprocess\n"
        f"specs = json.loads(base64.b64decode({encoded!r}).decode('utf-8'))\n"
        "colab_bin = shutil.which('colab') or ''\n"
        "for cand in ('/root/.local/bin/colab', '/usr/local/bin/colab'):\n"
        "    if not colab_bin and os.path.isfile(cand) and os.access(cand, os.X_OK):\n"
        "        colab_bin = cand\n"
        "ansi_re = re.compile(r'\\x1b\\[[0-9;?]*[A-Za-z]|\\x1b\\][^\\x07\\x1b]*(?:\\x07|\\x1b\\\\)|\\r')\n"
        "def condense(txt, max_lines=6, max_chars=400):\n"
        "    cleaned = ansi_re.sub('', txt or '')\n"
        "    lines = [ln.strip() for ln in cleaned.splitlines() if ln.strip()]\n"
        "    return '\\n'.join(lines[:max_lines])[:max_chars]\n"
        "def is_auth_prompt(out, err):\n"
        "    comb = (out or '') + '\\n' + (err or '')\n"
        "    return ('Enter the authorization code:' in comb) or ('accounts.google.com/o/oauth2' in comb and 'EOF' in comb)\n"
        "results = {}\n"
        "for sp in specs:\n"
        "    name = sp['name']\n"
        "    is_legacy = bool(sp['is_legacy_home'])\n"
        "    eff_home = '/root' if is_legacy else sp['pve_home'].strip().rstrip('/')\n"
        "    kp = os.path.join(eff_home, '.local', 'share', 'python_keyring', 'keyring_pass.cfg')\n"
        "    has_token = False\n"
        "    if os.path.isfile(kp) and os.path.getsize(kp) > 0:\n"
        "        try:\n"
        "            with open(kp, 'r', encoding='utf-8', errors='replace') as f:\n"
        "                kt = f.read().lower()\n"
        "            has_token = any(m in kt for m in ('google-colab-cli', 'google_2dcolab_2dcli', 'oauth_token', 'oauth_5ftoken'))\n"
        "        except OSError:\n"
        "            has_token = False\n"
        "    if not has_token:\n"
        "        results[name] = {\n"
        "            'authenticated': False,\n"
        "            'needs_login': True,\n"
        "            'live_email': '',\n"
        "            'usage_summary': '',\n"
        "            'sessions_summary': '',\n"
        "            'probe_error': '',\n"
        "        }\n"
        "        continue\n"
        "    if not colab_bin:\n"
        "        results[name] = {\n"
        "            'authenticated': False,\n"
        "            'needs_login': True,\n"
        "            'live_email': '',\n"
        "            'usage_summary': '',\n"
        "            'sessions_summary': '',\n"
        "            'probe_error': 'colab binary not found on PVE',\n"
        "        }\n"
        "        continue\n"
        "    env = os.environ.copy()\n"
        "    env['PATH'] = '/root/.local/bin:/usr/local/bin:/usr/bin:/bin:' + env.get('PATH', '')\n"
        "    env['NO_COLOR'] = '1'\n"
        "    env['TERM'] = 'dumb'\n"
        "    env['CLICOLOR'] = '0'\n"
        "    env['PYTHONUNBUFFERED'] = '1'\n"
        "    env['OAUTHLIB_RELAX_TOKEN_SCOPE'] = '1'\n"
        "    if not is_legacy:\n"
        "        kr_rc = os.path.join(eff_home, '.config', 'python_keyring', 'keyringrc.cfg')\n"
        "        if not os.path.isfile(kr_rc):\n"
        "            try:\n"
        "                os.makedirs(os.path.dirname(kr_rc), exist_ok=True)\n"
        "                with open(kr_rc, 'w', encoding='utf-8') as rf:\n"
        "                    rf.write('[backend]\\ndefault-keyring=keyrings.alt.file.PlaintextKeyring\\n')\n"
        "                os.chmod(kr_rc, 0o600)\n"
        "            except OSError:\n"
        "                pass\n"
        "        env['HOME'] = eff_home\n"
        "        env['XDG_CONFIG_HOME'] = os.path.join(eff_home, '.config')\n"
        "        env['XDG_DATA_HOME'] = os.path.join(eff_home, '.local', 'share')\n"
        "    def run_one(sub):\n"
        "        try:\n"
        "            p = subprocess.run([colab_bin, sub], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf-8', errors='replace', env=env, timeout=25)\n"
        "            return p.returncode, p.stdout or '', p.stderr or ''\n"
        "        except subprocess.TimeoutExpired:\n"
        "            return -1, '', 'timeout running colab ' + sub\n"
        "        except OSError as exc:\n"
        "            return -1, '', str(exc)\n"
        "    w_rc, w_out, w_err = run_one('whoami')\n"
        "    if is_auth_prompt(w_out, w_err):\n"
        "        results[name] = {\n"
        "            'authenticated': False,\n"
        "            'needs_login': True,\n"
        "            'live_email': '',\n"
        "            'usage_summary': '',\n"
        "            'sessions_summary': '',\n"
        "            'probe_error': '',\n"
        "        }\n"
        "        continue\n"
        "    w_comb = w_out + '\\n' + w_err\n"
        "    m_email = re.search(r'Email:\\s*(\\S+)', w_comb)\n"
        "    if not m_email and w_rc == 0:\n"
        "        m_email = re.search(r'([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,})', w_comb)\n"
        "    live_email = m_email.group(1).strip() if m_email else ''\n"
        "    s_rc, s_out, s_err = run_one('sessions')\n"
        "    u_rc, u_out, u_err = run_one('usage')\n"
        "    if is_auth_prompt(s_out, s_err) or is_auth_prompt(u_out, u_err):\n"
        "        results[name] = {\n"
        "            'authenticated': False,\n"
        "            'needs_login': True,\n"
        "            'live_email': live_email,\n"
        "            'usage_summary': '',\n"
        "            'sessions_summary': '',\n"
        "            'probe_error': '',\n"
        "        }\n"
        "        continue\n"
        "    authed = bool(live_email) or (w_rc == 0) or (u_rc == 0 and s_rc == 0)\n"
        "    err_parts = [e for rc, e in ((w_rc, w_err), (s_rc, s_err), (u_rc, u_err)) if rc != 0 and e.strip()]\n"
        "    results[name] = {\n"
        "        'authenticated': authed,\n"
        "        'needs_login': not authed,\n"
        "        'live_email': live_email,\n"
        "        'usage_summary': condense(u_out or u_err),\n"
        "        'sessions_summary': condense(s_out or s_err),\n"
        "        'probe_error': condense('; '.join(err_parts), max_lines=3, max_chars=240) if not authed else '',\n"
        "    }\n"
        "print(json.dumps(results, ensure_ascii=False))\n"
    )
    timeout_sec = max(60, 30 * max(1, len(account_entries)))
    try:
        proc = _run_ssh(f"python3 -c {shlex.quote(remote_script)}", timeout_sec=timeout_sec)
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        return {}, f"PVE live probe SSH error: {exc}"
    if proc.returncode != 0:
        return {}, (
            f"PVE live probe failed (rc={proc.returncode}): "
            f"{(proc.stderr or proc.stdout or '').strip()}"
        )
    try:
        parsed = json.loads((proc.stdout or "{}").strip())
        if not isinstance(parsed, dict):
            return {}, "PVE live probe returned non-dict JSON."
        return parsed, ""
    except json.JSONDecodeError as exc:
        return {}, f"PVE live probe returned invalid JSON: {exc}"


def _probe_accounts_local(
    account_entries: list[dict[str, Any]],
) -> tuple[dict[str, dict[str, Any]], str]:
    try:
        colab_bin = resolve_colab_bin()
    except FileNotFoundError as exc:
        return {}, str(exc)

    results: dict[str, dict[str, Any]] = {}
    is_linux = sys.platform.startswith("linux")
    cmd_timeout = 25 if is_linux else 15

    for item in account_entries:
        name = item["name"]
        profile = ColabAccountProfile(
            name=name,
            email=item["email"],
            tier=item["tier"],
            pve_home=item["pve_home"],
            local_home=item["local_home"],
            notes=item.get("notes", ""),
            is_legacy_home=bool(item["is_legacy_home"]),
            is_default=bool(item["is_default"]),
        )
        eff_home = (
            str(Path.home())
            if profile.is_legacy_home
            else os.path.abspath(os.path.expanduser(profile.local_home.strip()))
        )

        if is_linux and not _has_plaintext_keyring_token(eff_home):
            results[name] = {
                "authenticated": False,
                "needs_login": True,
                "live_email": "",
                "usage_summary": "",
                "sessions_summary": "",
                "probe_error": "",
            }
            continue

        env = _build_subprocess_env(profile)

        def _run_local_sub(sub: str) -> tuple[int, str, str]:
            try:
                p = subprocess.run(
                    [colab_bin, sub],
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    env=env,
                    timeout=cmd_timeout,
                )
                return p.returncode, p.stdout or "", p.stderr or ""
            except subprocess.TimeoutExpired:
                return -1, "", f"timeout running colab {sub}"
            except OSError as exc:
                return -1, "", str(exc)

        w_rc, w_out, w_err = _run_local_sub("whoami")
        if _detect_auth_required(w_out, w_err):
            results[name] = {
                "authenticated": False,
                "needs_login": True,
                "live_email": "",
                "usage_summary": "",
                "sessions_summary": "",
                "probe_error": "",
            }
            continue

        w_comb = f"{w_out}\n{w_err}"
        m_email = re.search(r"Email:\s*(\S+)", w_comb)
        if not m_email and w_rc == 0:
            m_email = re.search(
                r"([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})", w_comb
            )
        live_email = m_email.group(1).strip() if m_email else ""

        s_rc, s_out, s_err = _run_local_sub("sessions")
        u_rc, u_out, u_err = _run_local_sub("usage")
        if _detect_auth_required(s_out, s_err) or _detect_auth_required(u_out, u_err):
            results[name] = {
                "authenticated": False,
                "needs_login": True,
                "live_email": live_email,
                "usage_summary": "",
                "sessions_summary": "",
                "probe_error": "",
            }
            continue

        authed = bool(live_email) or (w_rc == 0) or (u_rc == 0 and s_rc == 0)
        err_parts = [
            e
            for rc, e in ((w_rc, w_err), (s_rc, s_err), (u_rc, u_err))
            if rc != 0 and e.strip()
        ]
        results[name] = {
            "authenticated": authed,
            "needs_login": not authed,
            "live_email": live_email,
            "usage_summary": _condense_probe_output(u_out or u_err),
            "sessions_summary": _condense_probe_output(s_out or s_err),
            "probe_error": (
                _condense_probe_output("; ".join(err_parts), max_lines=3, max_chars=240)
                if not authed
                else ""
            ),
        }

    return results, ""


# ---------------------------------------------------------------------------
# Tool #24 — Multi-Account Inspection (`colab_accounts`)
# ---------------------------------------------------------------------------


@mcp.tool()
def colab_accounts(probe_live: bool = False) -> str:
    """List configured Google Colab accounts from `accounts.json` and optionally probe live auth/usage/sessions.

    Reads `accounts.json` freshly on every call (no restart needed after changing `default_account`).
    Pass `probe_live=True` for a non-blocking check of OAuth auth status, live email, sessions, and compute units.
    """
    cfg_path = get_accounts_config_path()
    cfg_exists = cfg_path.is_file()
    exec_mode = resolve_exec_mode()
    env_override = os.environ.get("COLAB_ACCOUNT", "").strip()

    if not cfg_exists:
        fallback_entry: dict[str, Any] = {
            "name": "default",
            "email": "",
            "tier": "",
            "pve_home": "/root",
            "local_home": "~",
            "is_default": True,
            "is_legacy_home": True,
            "notes": "Synthetic legacy fallback (accounts.json not found)",
            "login_cmd": _profile_login_cmd("default", exec_mode),
        }
        account_entries = [fallback_entry]
        payload: dict[str, Any] = {
            "status": "ok",
            "config_path": str(cfg_path),
            "config_exists": False,
            "default_account": "default",
            "config_default_account": "",
            "env_override": env_override,
            "exec_mode": exec_mode,
            "accounts": account_entries,
        }
    else:
        try:
            config = load_accounts_config()
        except ValueError as exc:
            return _json_dumps(
                {
                    "status": "error",
                    "config_path": str(cfg_path),
                    "config_exists": True,
                    "default_account": "",
                    "config_default_account": "",
                    "env_override": env_override,
                    "exec_mode": exec_mode,
                    "accounts": [],
                    "error": str(exc),
                }
            )

        accounts_map = config.get("accounts")
        if not isinstance(accounts_map, dict):
            return _json_dumps(
                {
                    "status": "error",
                    "config_path": str(cfg_path),
                    "config_exists": True,
                    "default_account": "",
                    "config_default_account": str(
                        config.get("default_account", "") or ""
                    ).strip(),
                    "env_override": env_override,
                    "exec_mode": exec_mode,
                    "accounts": [],
                    "error": f"Invalid accounts config at {cfg_path}: missing `accounts` object.",
                }
            )

        config_default = str(config.get("default_account", "") or "").strip()
        effective_default = ""
        resolution_error = ""
        try:
            effective_default = resolve_colab_account("").name
        except ValueError as exc:
            resolution_error = str(exc)

        account_entries = []
        for name, entry in accounts_map.items():
            if not isinstance(entry, dict):
                continue
            pve_home = str(entry.get("pve_home", "") or "").strip()
            local_home = str(entry.get("local_home", "") or "").strip()
            account_entries.append(
                {
                    "name": name,
                    "email": str(entry.get("email", "") or "").strip(),
                    "tier": str(entry.get("tier", "") or "").strip(),
                    "pve_home": pve_home,
                    "local_home": local_home,
                    "is_default": (
                        bool(effective_default)
                        and name.lower() == effective_default.lower()
                    ),
                    "is_legacy_home": is_legacy_profile_home(
                        {"pve_home": pve_home, "local_home": local_home}, exec_mode
                    ),
                    "notes": str(entry.get("notes", "") or "").strip(),
                    "login_cmd": _profile_login_cmd(name, exec_mode),
                }
            )

        payload = {
            "status": "error" if resolution_error else "ok",
            "config_path": str(cfg_path),
            "config_exists": True,
            "default_account": effective_default,
            "config_default_account": config_default,
            "env_override": env_override,
            "exec_mode": exec_mode,
            "accounts": account_entries,
        }
        if resolution_error:
            payload["error"] = resolution_error

    if probe_live and account_entries:
        if exec_mode == "pve_bridge":
            probe_map, probe_err = _probe_accounts_pve(account_entries)
        else:
            probe_map, probe_err = _probe_accounts_local(account_entries)

        if probe_err:
            payload["probe_error"] = probe_err
        for item in account_entries:
            live = probe_map.get(item["name"])
            if isinstance(live, dict):
                item.update(live)

    return _json_dumps(payload)


# ---------------------------------------------------------------------------
# Track 1 — All 16 Existing `colab_*` Tools (100% Backward-Compatible + Multi-Account)
# ---------------------------------------------------------------------------


@mcp.tool()
def colab_sessions(
    config_path: str = "",
    auth: AuthMode = "default",
    colab_account: str = "",
) -> str:
    """List all active Colab runtime sessions and prune stale local session state.

    `colab_account` selects which configured Google account profile to use (e.g. `"kaelina"`
    or `"catclever"`); defaults to `COLAB_ACCOUNT` env var or `default_account` in `accounts.json`.
    """
    return _run_colab_cmd(
        ["sessions"],
        auth=auth,
        config_path=config_path,
        timeout_sec=60,
        colab_account=colab_account,
    )


@mcp.tool()
def colab_usage(
    auth: AuthMode = "default",
    colab_account: str = "",
) -> str:
    """Show the authenticated Colab account's compute-unit balance and usage rate.

    `colab_account` selects which configured Google account profile to use (e.g. `"kaelina"`
    or `"catclever"`); defaults to `COLAB_ACCOUNT` env var or `default_account` in `accounts.json`.
    """
    return _run_colab_cmd(
        ["usage"],
        auth=auth,
        timeout_sec=60,
        colab_account=colab_account,
    )


@mcp.tool()
def colab_status(
    session: str = "",
    config_path: str = "",
    auth: AuthMode = "default",
    colab_account: str = "",
) -> str:
    """Show hardware, shape, kernel IDLE/BUSY state, and metadata for a Colab session.

    `colab_account` selects which configured Google account profile to use (e.g. `"kaelina"`
    or `"catclever"`); defaults to `COLAB_ACCOUNT` env var or `default_account` in `accounts.json`.
    """
    args = ["status"]
    if session.strip():
        args.extend(["-s", session.strip()])
    return _run_colab_cmd(
        args,
        auth=auth,
        config_path=config_path,
        timeout_sec=60,
        colab_account=colab_account,
    )


@mcp.tool()
def colab_new(
    session: str,
    gpu: Optional[GpuType] = None,
    tpu: Optional[TpuType] = None,
    high_mem: bool = False,
    config_path: str = "",
    auth: AuthMode = "default",
    colab_account: str = "",
) -> str:
    """Provision a new Colab CPU, GPU (T4/L4/G4/A100/H100), or TPU runtime session.

    Always pass a descriptive `session` name. Remember to call `colab_stop` when done
    to avoid burning compute units, after verifying checkpoint flush/backup (#064).
    `colab_account` selects which configured Google account profile to use (e.g. `"kaelina"`
    or `"catclever"`); defaults to `COLAB_ACCOUNT` env var or `default_account` in `accounts.json`.
    """
    sess = session.strip()
    if not sess:
        return "exit_code: 2\nerror: `session` must be a non-empty session name."
    if gpu and tpu:
        return "exit_code: 2\nerror: Specify at most one of `gpu` or `tpu`, not both."

    args = ["new", "-s", sess]
    if gpu:
        args.extend(["--gpu", gpu])
    if tpu:
        args.extend(["--tpu", tpu])
    if high_mem:
        args.append("--high-mem")
    return _run_colab_cmd(
        args,
        auth=auth,
        config_path=config_path,
        timeout_sec=180,
        colab_account=colab_account,
    )


@mcp.tool()
def colab_exec(
    session: str = "",
    code: str = "",
    file_path: str = "",
    env_vars: Optional[list[str]] = None,
    output_image: str = "",
    idle_timeout_sec: float = 120.0,
    subprocess_timeout_sec: int = 600,
    config_path: str = "",
    auth: AuthMode = "default",
    colab_account: str = "",
) -> str:
    """Execute Python code (inline `code` or local `.py`/`.ipynb` via `file_path`) in a Colab session.

    Kernel state (imports, variables) persists across `colab_exec` calls on the same session.
    Pass `env_vars` as `["KEY=VALUE", ...]` to inject tokens (e.g. `HF_TOKEN`) cleanly without secrets UI.
    Set `idle_timeout_sec=0` for long silent computations up to `subprocess_timeout_sec`.
    `colab_account` selects which configured Google account profile to use (defaults to `COLAB_ACCOUNT` or `accounts.json`).
    """
    has_code = bool(code and code.strip())
    has_file = bool(file_path and file_path.strip())
    if has_code == has_file:
        return "exit_code: 2\nerror: Provide exactly one of `code` or `file_path`."

    for item in env_vars or []:
        if "=" not in item:
            return f"exit_code: 2\nerror: Invalid env_vars entry {item!r}; expected 'KEY=VALUE'."

    _, acct_err = _validate_colab_account_or_error(colab_account)
    if acct_err is not None:
        return acct_err

    mode = resolve_exec_mode()
    args = ["exec"]
    if session.strip():
        args.extend(["-s", session.strip()])

    if has_file:
        raw_file = file_path.strip()
        if mode == "pve_bridge" and not _is_pve_path(raw_file):
            try:
                effective_file = _stage_direct_file(raw_file)
            except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
                return f"exit_code: -1\nerror: Failed staging file_path to PVE: {exc}"
        else:
            effective_file = os.path.expanduser(raw_file) if mode == "local" else raw_file
        args.extend(["-f", effective_file])

    remote_img_temp = ""
    local_img_dest = ""
    if output_image.strip():
        raw_img = output_image.strip()
        if mode == "pve_bridge" and not _is_pve_path(raw_img):
            remote_img_temp, local_img_dest = _make_pve_download_temp(raw_img)
            try:
                _run_ssh(
                    f"mkdir -p {shlex.quote(posixpath.dirname(remote_img_temp))}",
                    timeout_sec=30,
                )
            except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
                return f"exit_code: -1\nerror: Failed preparing PVE output_image dir: {exc}"
            args.extend(["--output-image", remote_img_temp])
        else:
            args.extend(
                [
                    "--output-image",
                    os.path.expanduser(raw_img) if mode == "local" else raw_img,
                ]
            )

    args.extend(["--timeout", str(float(idle_timeout_sec))])
    for item in env_vars or []:
        args.extend(["--env", item])

    try:
        result = _run_colab_cmd(
            args,
            auth=auth,
            config_path=config_path,
            stdin_text=code if has_code else None,
            timeout_sec=max(30, int(subprocess_timeout_sec)),
            colab_account=colab_account,
        )
        if remote_img_temp and result.startswith("exit_code: 0\n"):
            try:
                check = _run_ssh(f"test -f {shlex.quote(remote_img_temp)}", timeout_sec=15)
                if check.returncode == 0:
                    _rsync_from_pve(remote_img_temp, local_img_dest, is_dir=False)
            except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
                result += f"\n\nwarning: failed to pull output_image from PVE: {exc}"
        return result
    finally:
        if remote_img_temp:
            _cleanup_pve_temp_parent(remote_img_temp)


@mcp.tool()
def colab_run(
    script_path: str,
    script_args: Optional[list[str]] = None,
    session: str = "",
    gpu: Optional[GpuType] = None,
    tpu: Optional[TpuType] = None,
    high_mem: bool = False,
    keep: bool = False,
    env_vars: Optional[list[str]] = None,
    idle_timeout_sec: float = 120.0,
    subprocess_timeout_sec: int = 600,
    config_path: str = "",
    auth: AuthMode = "default",
    colab_account: str = "",
) -> str:
    """Provision a fresh Colab VM, run a local Python script with argv, and tear down the VM.

    Pass `keep=True` to preserve the session for follow-up inspection via `colab_exec`.
    `colab_account` selects which configured Google account profile to use (defaults to `COLAB_ACCOUNT` or `accounts.json`).
    """
    raw_script = (script_path or "").strip()
    if not raw_script:
        return "exit_code: 2\nerror: `script_path` is required."
    if gpu and tpu:
        return "exit_code: 2\nerror: Specify at most one of `gpu` or `tpu`, not both."
    for item in env_vars or []:
        if "=" not in item:
            return f"exit_code: 2\nerror: Invalid env_vars entry {item!r}; expected 'KEY=VALUE'."

    _, acct_err = _validate_colab_account_or_error(colab_account)
    if acct_err is not None:
        return acct_err

    mode = resolve_exec_mode()
    if mode == "pve_bridge" and not _is_pve_path(raw_script):
        try:
            script = _stage_direct_file(raw_script)
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
            return f"exit_code: -1\nerror: Failed staging script_path to PVE: {exc}"
    else:
        script = os.path.expanduser(raw_script) if mode == "local" else raw_script

    args = ["run"]
    if session.strip():
        args.extend(["-s", session.strip()])
    if gpu:
        args.extend(["--gpu", gpu])
    if tpu:
        args.extend(["--tpu", tpu])
    if high_mem:
        args.append("--high-mem")
    if keep:
        args.append("--keep")
    args.extend(["--timeout", str(float(idle_timeout_sec))])
    for item in env_vars or []:
        args.extend(["--env", item])
    args.append(script)
    if script_args:
        args.extend(str(a) for a in script_args)

    return _run_colab_cmd(
        args,
        auth=auth,
        config_path=config_path,
        timeout_sec=max(30, int(subprocess_timeout_sec)),
        colab_account=colab_account,
    )


@mcp.tool()
def colab_install(
    packages: Optional[list[str]] = None,
    requirement_file: str = "",
    session: str = "",
    config_path: str = "",
    auth: AuthMode = "default",
    colab_account: str = "",
) -> str:
    """Install Python packages on the remote Colab VM via `uv` (fallback `pip`).

    `colab_account` selects which configured Google account profile to use (defaults to `COLAB_ACCOUNT` or `accounts.json`).
    """
    pkgs = [p.strip() for p in (packages or []) if p and p.strip()]
    req = (requirement_file or "").strip()
    if not pkgs and not req:
        return "exit_code: 2\nerror: Provide at least one package name or `requirement_file`."

    _, acct_err = _validate_colab_account_or_error(colab_account)
    if acct_err is not None:
        return acct_err

    mode = resolve_exec_mode()
    args = ["install"]
    if session.strip():
        args.extend(["-s", session.strip()])
    if req:
        if mode == "pve_bridge" and not _is_pve_path(req):
            try:
                effective_req = _stage_direct_file(req)
            except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
                return f"exit_code: -1\nerror: Failed staging requirement_file to PVE: {exc}"
        else:
            effective_req = os.path.expanduser(req) if mode == "local" else req
        args.extend(["-r", effective_req])
    args.extend(pkgs)
    return _run_colab_cmd(
        args,
        auth=auth,
        config_path=config_path,
        timeout_sec=300,
        colab_account=colab_account,
    )


@mcp.tool()
def colab_drivemount(
    session: str = "",
    path: str = "/content/drive",
    config_path: str = "",
    auth: AuthMode = "default",
    colab_account: str = "",
) -> str:
    """Attempt `colab drivemount` on a session (default `/content/drive`).

    Note: `google-colab-cli` marks `drivemount` as TTY-interactive; if it fails or
    times out waiting for terminal interaction, escalate via `[ESCALATE_TO_PARENT]`
    so the user can run `colab-as <account> drivemount -s <session>` in terminal or attach via `colab_url`.
    Always verify `os.path.ismount('/content/drive')` before Drive writes (#064).
    `colab_account` selects which configured Google account profile to use (defaults to `COLAB_ACCOUNT` or `accounts.json`).
    """
    args = ["drivemount"]
    if session.strip():
        args.extend(["-s", session.strip()])
    if path.strip():
        args.append(path.strip())
    return _run_colab_cmd(
        args,
        auth=auth,
        config_path=config_path,
        stdin_text="",
        timeout_sec=45,
        colab_account=colab_account,
    )


@mcp.tool()
def colab_upload(
    local_path: str,
    remote_path: str,
    session: str = "",
    config_path: str = "",
    auth: AuthMode = "default",
    colab_account: str = "",
) -> str:
    """Upload a local file to a running Colab session VM.

    `colab_account` selects which configured Google account profile to use (defaults to `COLAB_ACCOUNT` or `accounts.json`).
    """
    if not local_path.strip() or not remote_path.strip():
        return "exit_code: 2\nerror: Both `local_path` and `remote_path` are required."

    _, acct_err = _validate_colab_account_or_error(colab_account)
    if acct_err is not None:
        return acct_err

    mode = resolve_exec_mode()
    raw_local = local_path.strip()
    if mode == "pve_bridge" and not _is_pve_path(raw_local):
        try:
            effective_local = _stage_direct_file(raw_local)
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
            return f"exit_code: -1\nerror: Failed staging local_path to PVE: {exc}"
    else:
        effective_local = os.path.expanduser(raw_local) if mode == "local" else raw_local

    args = ["upload"]
    if session.strip():
        args.extend(["-s", session.strip()])
    args.extend([effective_local, remote_path.strip()])
    return _run_colab_cmd(
        args,
        auth=auth,
        config_path=config_path,
        timeout_sec=300,
        colab_account=colab_account,
    )


@mcp.tool()
def colab_download(
    remote_path: str,
    local_path: str,
    session: str = "",
    config_path: str = "",
    auth: AuthMode = "default",
    colab_account: str = "",
) -> str:
    """Download a file from a running Colab session VM to the local machine.

    `colab_account` selects which configured Google account profile to use (defaults to `COLAB_ACCOUNT` or `accounts.json`).
    """
    if not remote_path.strip() or not local_path.strip():
        return "exit_code: 2\nerror: Both `remote_path` and `local_path` are required."

    _, acct_err = _validate_colab_account_or_error(colab_account)
    if acct_err is not None:
        return acct_err

    mode = resolve_exec_mode()
    raw_local = local_path.strip()
    remote_temp = ""
    local_dest = ""
    if mode == "pve_bridge" and not _is_pve_path(raw_local):
        remote_temp, local_dest = _make_pve_download_temp(raw_local)
        try:
            _run_ssh(
                f"mkdir -p {shlex.quote(posixpath.dirname(remote_temp))}",
                timeout_sec=30,
            )
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
            return f"exit_code: -1\nerror: Failed preparing PVE download dir: {exc}"
        effective_local = remote_temp
    else:
        effective_local = os.path.expanduser(raw_local) if mode == "local" else raw_local

    args = ["download"]
    if session.strip():
        args.extend(["-s", session.strip()])
    args.extend([remote_path.strip(), effective_local])

    try:
        result = _run_colab_cmd(
            args,
            auth=auth,
            config_path=config_path,
            timeout_sec=300,
            colab_account=colab_account,
        )
        if remote_temp and result.startswith("exit_code: 0\n"):
            try:
                _rsync_from_pve(remote_temp, local_dest, is_dir=False, timeout_sec=300)
            except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
                return f"exit_code: -1\nerror: Colab download succeeded on PVE, but rsync pull-back failed: {exc}\n\n{result}"
        return result
    finally:
        if remote_temp:
            _cleanup_pve_temp_parent(remote_temp)


@mcp.tool()
def colab_ls(
    path: str = "content",
    session: str = "",
    config_path: str = "",
    auth: AuthMode = "default",
    colab_account: str = "",
) -> str:
    """List files in a remote Colab session directory (default: `content`).

    `colab_account` selects which configured Google account profile to use (defaults to `COLAB_ACCOUNT` or `accounts.json`).
    """
    args = ["ls"]
    if session.strip():
        args.extend(["-s", session.strip()])
    if path.strip():
        args.append(path.strip())
    return _run_colab_cmd(
        args,
        auth=auth,
        config_path=config_path,
        timeout_sec=60,
        colab_account=colab_account,
    )


@mcp.tool()
def colab_rm(
    path: str,
    session: str = "",
    config_path: str = "",
    auth: AuthMode = "default",
    colab_account: str = "",
) -> str:
    """Delete a file on a remote Colab session VM.

    `colab_account` selects which configured Google account profile to use (defaults to `COLAB_ACCOUNT` or `accounts.json`).
    """
    if not path.strip():
        return "exit_code: 2\nerror: `path` is required."
    args = ["rm"]
    if session.strip():
        args.extend(["-s", session.strip()])
    args.append(path.strip())
    return _run_colab_cmd(
        args,
        auth=auth,
        config_path=config_path,
        timeout_sec=60,
        colab_account=colab_account,
    )


@mcp.tool()
def colab_url(
    session: str = "",
    open_browser: bool = False,
    config_path: str = "",
    auth: AuthMode = "default",
    colab_account: str = "",
) -> str:
    """Print (or open) the Colab browser URL attaching the web UI to an existing CLI session.

    `colab_account` selects which configured Google account profile to use (defaults to `COLAB_ACCOUNT` or `accounts.json`).
    """
    args = ["url"]
    if session.strip():
        args.extend(["-s", session.strip()])
    if open_browser:
        args.append("--open")
    return _run_colab_cmd(
        args,
        auth=auth,
        config_path=config_path,
        timeout_sec=60,
        colab_account=colab_account,
    )


@mcp.tool()
def colab_log(
    session: str = "",
    lines: int = 50,
    event_type: str = "",
    output_path: str = "",
    config_path: str = "",
    auth: AuthMode = "default",
    colab_account: str = "",
) -> str:
    """Inspect or export structured Colab CLI session history logs (.ipynb, .md, .txt, .jsonl).

    `colab_account` selects which configured Google account profile to use (defaults to `COLAB_ACCOUNT` or `accounts.json`).
    """
    _, acct_err = _validate_colab_account_or_error(colab_account)
    if acct_err is not None:
        return acct_err

    mode = resolve_exec_mode()
    args = ["log"]
    if session.strip():
        args.extend(["-s", session.strip()])
    if lines > 0:
        args.extend(["-n", str(int(lines))])
    if event_type.strip():
        args.extend(["-t", event_type.strip()])

    remote_temp = ""
    local_dest = ""
    if output_path.strip():
        raw_out = output_path.strip()
        if mode == "pve_bridge" and not _is_pve_path(raw_out):
            remote_temp, local_dest = _make_pve_download_temp(raw_out)
            try:
                _run_ssh(
                    f"mkdir -p {shlex.quote(posixpath.dirname(remote_temp))}",
                    timeout_sec=30,
                )
            except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
                return f"exit_code: -1\nerror: Failed preparing PVE log output dir: {exc}"
            args.extend(["-o", remote_temp])
        else:
            args.extend(
                ["-o", os.path.expanduser(raw_out) if mode == "local" else raw_out]
            )

    try:
        result = _run_colab_cmd(
            args,
            auth=auth,
            config_path=config_path,
            timeout_sec=60,
            colab_account=colab_account,
        )
        if remote_temp and result.startswith("exit_code: 0\n"):
            try:
                _rsync_from_pve(remote_temp, local_dest, is_dir=False, timeout_sec=120)
            except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
                return f"exit_code: -1\nerror: colab log exported on PVE, but rsync pull-back failed: {exc}\n\n{result}"
        return result
    finally:
        if remote_temp:
            _cleanup_pve_temp_parent(remote_temp)


@mcp.tool()
def colab_restart_kernel(
    session: str = "",
    config_path: str = "",
    auth: AuthMode = "default",
    colab_account: str = "",
) -> str:
    """Restart the Jupyter kernel of a running Colab session while keeping the VM.

    `colab_account` selects which configured Google account profile to use (defaults to `COLAB_ACCOUNT` or `accounts.json`).
    """
    args = ["restart-kernel"]
    if session.strip():
        args.extend(["-s", session.strip()])
    return _run_colab_cmd(
        args,
        auth=auth,
        config_path=config_path,
        timeout_sec=60,
        colab_account=colab_account,
    )


@mcp.tool()
def colab_stop(
    session: str = "",
    config_path: str = "",
    auth: AuthMode = "default",
    colab_account: str = "",
) -> str:
    """Terminate a Colab session VM and release its compute resources.

    SAFETY (#064): Before calling `colab_stop` on any training session, verify that
    checkpoints have been downloaded locally, backed up to HF Hub, or flushed after
    `drive.flush_and_unmount()` with `os.path.ismount('/content/drive') == False`.
    `colab_account` selects which configured Google account profile to use (defaults to `COLAB_ACCOUNT` or `accounts.json`).
    """
    args = ["stop"]
    if session.strip():
        args.extend(["-s", session.strip()])
    return _run_colab_cmd(
        args,
        auth=auth,
        config_path=config_path,
        timeout_sec=60,
        colab_account=colab_account,
    )


# ---------------------------------------------------------------------------
# Track 2 Helpers (PVE-Resident Colab Subagent Orchestration)
# ---------------------------------------------------------------------------


def _sanitize_task_id(raw_task_id: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", (raw_task_id or "").strip()).strip("_-")
    if cleaned:
        return cleaned
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"colab_{stamp}_{uuid.uuid4().hex[:4]}"


def _sanitize_project_name(raw_name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", (raw_name or "").strip()).strip("_-")
    return cleaned or "colab_job"


def _merge_excludes(extra: Optional[list[str]]) -> list[str]:
    merged: list[str] = []
    for item in list(DEFAULT_SYNC_EXCLUDES) + list(extra or []):
        pat = (item or "").strip()
        if pat and pat not in merged:
            merged.append(pat)
    return merged


def _detect_mutagen_beta_path(local_dir: str) -> str:
    """Resolve PVE Beta path for `local_dir` from `mutagen sync list`, if available."""
    if not local_dir or not shutil.which("mutagen"):
        return ""
    try:
        target_real = os.path.realpath(os.path.expanduser(local_dir.strip()))
        proc = subprocess.run(
            ["mutagen", "sync", "list"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
        )
        if proc.returncode != 0 or not proc.stdout:
            return ""
    except (OSError, subprocess.TimeoutExpired):
        return ""

    alpha_url = ""
    beta_url = ""
    section = ""

    def _match_block() -> str:
        if not alpha_url or not beta_url:
            return ""
        # Skip remote alpha URLs
        if ":" in alpha_url and not alpha_url.startswith("/"):
            return ""
        if os.path.realpath(os.path.expanduser(alpha_url)) != target_real:
            return ""
        if beta_url.startswith(f"{PVE_HOST}:"):
            pve_path = beta_url[len(PVE_HOST) + 1 :]
            return pve_path if pve_path.startswith("/") else ""
        if ":" in beta_url and not beta_url.startswith("/"):
            _, pve_path = beta_url.split(":", 1)
            return pve_path if pve_path.startswith("/") else ""
        return ""

    for raw_line in proc.stdout.splitlines():
        stripped = raw_line.strip()
        if stripped.startswith("---"):
            matched = _match_block()
            if matched:
                return matched
            alpha_url = ""
            beta_url = ""
            section = ""
            continue
        if stripped == "Alpha:":
            section = "alpha"
            continue
        if stripped == "Beta:":
            section = "beta"
            continue
        if stripped.startswith("URL:"):
            val = stripped[4:].strip()
            if section == "alpha":
                alpha_url = val
            elif section == "beta":
                beta_url = val

    return _match_block()


def _pve_dir_exists(remote_dir: str) -> bool:
    if not remote_dir:
        return False
    proc = _run_ssh(f"test -d {shlex.quote(remote_dir)}", timeout_sec=20)
    return proc.returncode == 0


def _resolve_pve_model(tier: str, explicit_model: str = "") -> str:
    override = (explicit_model or "").strip()
    if override:
        return override

    candidates = TIER_MODEL_MAP.get(tier, TIER_MODEL_MAP["dev"])
    cmd = (
        "unset GEMINI_API_KEY || true; "
        'env -u GEMINI_API_KEY agy --settings \'{"modelProvider":""}\' models'
    )
    try:
        proc = _run_ssh(cmd, timeout_sec=30)
        if proc.returncode == 0 and proc.stdout:
            for cand in candidates:
                pattern = rf"(?<![A-Za-z0-9._-]){re.escape(cand)}(?![A-Za-z0-9._-])"
                if re.search(pattern, proc.stdout):
                    return cand
    except (OSError, RuntimeError, subprocess.TimeoutExpired):
        pass
    return candidates[0]


def _should_omit_effort(model_id: str) -> bool:
    if "3.8-flash" in model_id:
        return True
    return bool(re.search(r"-(low|medium|high|xhigh|max)$", model_id))


def _build_worker_prompt(
    *,
    user_prompt: str,
    task_id: str,
    workdir: str,
    artifact_dir: str,
    report_file: str,
    signal_file: str,
    staged_manifest: list[dict[str, str]],
    colab_profile: Optional[ColabAccountProfile] = None,
) -> str:
    manifest_lines = (
        "\n".join(
            f"  - [{item['type']}] {item['local']} -> {item['pve']}"
            for item in staged_manifest
        )
        or "  - (none; operating directly in PVE workspace)"
    )
    acct_name = colab_profile.name if colab_profile is not None else "default"
    acct_email = (
        colab_profile.email
        if (colab_profile is not None and colab_profile.email)
        else "(default)"
    )
    colab_cmd_prefix = f"/usr/local/bin/colab-as {acct_name}"

    return (
        f"{user_prompt.strip()}\n\n"
        "---\n"
        "# PVE Colab Worker Execution SOP (Mandatory)\n"
        f"- Task ID: `{task_id}`\n"
        f"- PVE Working Directory: `{workdir}`\n"
        f"- Artifact Output Directory: `{artifact_dir}`\n"
        f"- Final Report File: `{report_file}`\n"
        f"- Completion Signal File: `{signal_file}`\n"
        "- Staged Resources:\n"
        f"{manifest_lines}\n"
        f"- **Colab Account Profile**: Assigned Google Colab account is `{acct_name}` (`{acct_email}`). "
        f"You MUST invoke ALL Colab CLI commands through `{colab_cmd_prefix} ...` "
        f"(e.g., `{colab_cmd_prefix} sessions`, `{colab_cmd_prefix} usage`, "
        f"`{colab_cmd_prefix} new -s <session> ...`, `{colab_cmd_prefix} exec ...`, `{colab_cmd_prefix} stop -s <session>`) "
        "instead of bare `colab`, so concurrent PVE workers on separate Google accounts stay 100% isolated. "
        "Do NOT override `HOME` globally in your shell.\n"
        "- **Local Colab CLI**: You are running directly on PVE (`COLAB_EXEC_MODE=local`, "
        f"`COLAB_ACCOUNT={acct_name}`). Ensure `/usr/local/bin` and `/root/.local/bin` remain on `PATH`.\n"
        f"- **Session Hygiene**: Check `{colab_cmd_prefix} sessions` and `{colab_cmd_prefix} usage` before creating new VMs; "
        f"reuse warm sessions when appropriate and pass a descriptive `-s <session>` to `{colab_cmd_prefix} new`. "
        f"Do NOT call `{colab_cmd_prefix} stop` on pre-existing warm sessions unless explicitly instructed.\n"
        "- **Google Drive & Checkpoint Guard (#064)**: Never call `google.colab.drive.mount` inside `colab exec`. "
        "Before writing to `/content/drive/...`, verify `os.path.ismount('/content/drive')`. "
        "Before stopping a training session, ensure outputs are downloaded/backed up or `drive.flush_and_unmount()` completed.\n"
        "- **Deliverables & Exit Protocol**:\n"
        f"  1. Download or copy all generated artifacts (checkpoints, plots, logs, tables) into `{artifact_dir}/`.\n"
        f"  2. Write a concise, accurate Markdown summary of metrics, paths, and verification to `{report_file}`.\n"
        f"  3. As your FINAL step, write `DONE: <one-line summary>` (or `FAILED: <reason>` if blocked/errored) to `{signal_file}`.\n"
    )


def _build_worker_run_sh(
    *,
    workdir: str,
    prompt_file: str,
    model_id: str,
    account: str = "",
    colab_account: str = "",
) -> str:
    settings_json = json.dumps(
        {"modelProvider": "", "trustedWorkspaces": [workdir]},
        separators=(",", ":"),
    )
    settings_quoted = shlex.quote(settings_json)
    prompt_file_quoted = shlex.quote(prompt_file)
    model_quoted = shlex.quote(model_id)

    lines = [
        "#!/usr/bin/env bash",
        "set +e",
        "[ -f /etc/profile ] && source /etc/profile >/dev/null 2>&1 || true",
        "[ -f /root/.bashrc ] && source /root/.bashrc >/dev/null 2>&1 || true",
        "[ -f /etc/environment ] && export $(grep -v '^#' /etc/environment | xargs) >/dev/null 2>&1 || true",
        "set -eo pipefail",
        "",
        'export PATH="/root/.local/bin:/usr/local/bin:/usr/bin:/bin:$PATH"',
        "unset GEMINI_API_KEY || true",
        "export COLAB_EXEC_MODE=local",
        "export NO_COLOR=1",
        "export OAUTHLIB_RELAX_TOKEN_SCOPE=1",
    ]

    if colab_account.strip():
        lines.append(f"export COLAB_ACCOUNT={shlex.quote(colab_account.strip())}")

    lines.append("")

    if account.strip():
        acct_inner = (
            f"/usr/local/bin/agy-account switch {shlex.quote(account.strip())} && sleep 8"
        )
        lines.append(
            f"flock -w 120 /tmp/agy_account_switch.lock bash -c {shlex.quote(acct_inner)}"
        )
        lines.append("")

    # Never override HOME/XDG_* for the outer agy worker process.
    # Never pass --remote-control; omit --effort for effort-suffixed or *3.8-flash* models.
    lines.append(f'PROMPT_CONTENT="$(cat {prompt_file_quoted})"')
    agy_parts = [
        "exec",
        "env",
        "-u",
        "GEMINI_API_KEY",
        "agy",
        "--dangerously-skip-permissions",
        "--model",
        model_quoted,
        "--settings",
        settings_quoted,
    ]
    if not _should_omit_effort(model_id):
        # Kept explicit guard: currently all tier models omit --effort; custom non-suffixed models still run cleanly without forced effort.
        pass
    agy_parts.extend(["-i", '"$PROMPT_CONTENT"'])
    lines.append(" ".join(agy_parts))
    lines.append("")
    return "\n".join(lines)


def _write_pve_task_bundle(
    *,
    task_dir: str,
    artifact_dir: str,
    signal_file: str,
    task_id: str,
    meta: dict[str, Any],
    prompt_text: str,
    run_sh_text: str,
) -> None:
    payload = {
        "task_dir": task_dir,
        "artifact_dir": artifact_dir,
        "signal_file": signal_file,
        "signal_text": f"IN_PROGRESS: Dispatched {task_id}\n",
        "meta_json": json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
        "prompt_text": prompt_text,
        "run_sh_text": run_sh_text,
    }
    encoded = base64.b64encode(json.dumps(payload).encode("utf-8")).decode("ascii")
    remote_py = (
        "python3 -c "
        + shlex.quote(
            "import base64, json, os\n"
            f"d = json.loads(base64.b64decode({encoded!r}).decode('utf-8'))\n"
            "os.makedirs(d['task_dir'], exist_ok=True)\n"
            "os.makedirs(d['artifact_dir'], exist_ok=True)\n"
            "with open(d['signal_file'], 'w', encoding='utf-8') as f: f.write(d['signal_text'])\n"
            "with open(os.path.join(d['task_dir'], 'meta.json'), 'w', encoding='utf-8') as f: f.write(d['meta_json'])\n"
            "with open(os.path.join(d['task_dir'], 'prompt.txt'), 'w', encoding='utf-8') as f: f.write(d['prompt_text'])\n"
            "run_sh = os.path.join(d['task_dir'], 'run.sh')\n"
            "with open(run_sh, 'w', encoding='utf-8') as f: f.write(d['run_sh_text'])\n"
            "os.chmod(run_sh, 0o755)\n"
        )
    )
    proc = _run_ssh(remote_py, timeout_sec=30)
    if proc.returncode != 0:
        raise RuntimeError(
            f"Failed writing PVE task bundle (rc={proc.returncode}): {proc.stderr or proc.stdout}"
        )


def _fetch_pve_task_status_data(task_id: str, tail_lines: int = 40) -> dict[str, Any]:
    safe_id = _sanitize_task_id(task_id)
    task_dir = posixpath.join(PVE_STAGING_ROOT, "_tasks", safe_id)
    tail_n = max(1, int(tail_lines))

    remote_script = (
        "import json, os, subprocess\n"
        f"task_dir = {task_dir!r}\n"
        f"safe_id = {safe_id!r}\n"
        f"tail_n = {tail_n}\n"
        "meta_path = os.path.join(task_dir, 'meta.json')\n"
        "if not os.path.isfile(meta_path):\n"
        "    print(json.dumps({'status': 'not_found', 'task_id': safe_id, 'error': f'Task metadata not found: {meta_path}'}))\n"
        "    raise SystemExit(0)\n"
        "with open(meta_path, 'r', encoding='utf-8', errors='replace') as f:\n"
        "    meta = json.load(f)\n"
        "sig_path = meta.get('signal_file', f'/tmp/colab_{safe_id}.signal')\n"
        "signal = ''\n"
        "if os.path.isfile(sig_path):\n"
        "    with open(sig_path, 'r', encoding='utf-8', errors='replace') as f:\n"
        "        signal = f.read().strip()\n"
        "session_name = meta.get('session_name', '')\n"
        "zellij_state = 'ABSENT'\n"
        "try:\n"
        "    zp = subprocess.run(['zellij', 'list-sessions', '--no-formatting'], capture_output=True, text=True, timeout=10)\n"
        "    if zp.returncode != 0:\n"
        "        zp = subprocess.run(['zellij', 'list-sessions'], capture_output=True, text=True, timeout=10)\n"
        "    for line in (zp.stdout or '').splitlines():\n"
        "        if session_name and session_name in line:\n"
        "            zellij_state = 'EXITED' if 'EXITED' in line else 'RUNNING'\n"
        "            break\n"
        "except Exception:\n"
        "    pass\n"
        "art_dir = meta.get('artifact_dir', os.path.join(task_dir, 'artifacts'))\n"
        "artifacts = []\n"
        "if os.path.isdir(art_dir):\n"
        "    for root, _, files in os.walk(art_dir):\n"
        "        for fn in sorted(files):\n"
        "            fp = os.path.join(root, fn)\n"
        "            try:\n"
        "                st = os.stat(fp)\n"
        "                artifacts.append({'path': os.path.relpath(fp, art_dir), 'size': st.st_size, 'mtime': int(st.st_mtime)})\n"
        "            except OSError:\n"
        "                pass\n"
        "rep_path = meta.get('report_file', os.path.join(task_dir, 'report.md'))\n"
        "report = ''\n"
        "if os.path.isfile(rep_path):\n"
        "    with open(rep_path, 'r', encoding='utf-8', errors='replace') as f:\n"
        "        report = f.read(16384)\n"
        "log_path = meta.get('log_file', f'/tmp/antiverse_colab_{safe_id}.log')\n"
        "log_tail = ''\n"
        "if os.path.isfile(log_path):\n"
        "    with open(log_path, 'r', encoding='utf-8', errors='replace') as f:\n"
        "        lines = f.readlines()\n"
        "    log_tail = ''.join(lines[-tail_n:])\n"
        "print(json.dumps({\n"
        "    'status': 'ok',\n"
        "    'task_id': safe_id,\n"
        "    'signal': signal,\n"
        "    'session_name': session_name,\n"
        "    'zellij_state': zellij_state,\n"
        "    'pve_workdir': meta.get('pve_workdir', ''),\n"
        "    'artifact_dir': art_dir,\n"
        "    'artifact_pull_dir': meta.get('artifact_pull_dir', ''),\n"
        "    'colab_account': meta.get('colab_account', ''),\n"
        "    'colab_account_email': meta.get('colab_account_email', ''),\n"
        "    'artifacts': artifacts,\n"
        "    'report': report,\n"
        "    'log_tail': log_tail,\n"
        "    'meta': meta,\n"
        "}, ensure_ascii=False))\n"
    )
    proc = _run_ssh(f"python3 -c {shlex.quote(remote_script)}", timeout_sec=30)
    if proc.returncode != 0:
        raise RuntimeError(
            f"SSH status query failed (rc={proc.returncode}): {proc.stderr or proc.stdout}"
        )
    data = json.loads((proc.stdout or "{}").strip())
    if data.get("status") != "ok":
        return data

    sig = (data.get("signal") or "").strip()
    if sig.startswith("DONE"):
        state = "DONE"
    elif sig.startswith("FAILED"):
        state = "FAILED"
    elif sig.startswith("IN_PROGRESS"):
        state = "IN_PROGRESS"
    else:
        state = "UNKNOWN"

    data["state"] = state
    data["log_tail"] = _strip_ansi(data.get("log_tail", ""))
    data["zellij_state"] = _strip_ansi(data.get("zellij_state", "ABSENT"))
    meta_obj = data.get("meta") if isinstance(data.get("meta"), dict) else {}
    if not data.get("colab_account") and meta_obj.get("colab_account"):
        data["colab_account"] = meta_obj["colab_account"]
    if not data.get("colab_account_email") and meta_obj.get("colab_account_email"):
        data["colab_account_email"] = meta_obj["colab_account_email"]
    return data


def _pull_pve_artifacts(
    task_id: str, local_dest_dir: str = "", remote_subpath: str = ""
) -> dict[str, Any]:
    safe_id = _sanitize_task_id(task_id)
    status_data = _fetch_pve_task_status_data(safe_id, tail_lines=5)
    if status_data.get("status") != "ok":
        return status_data

    meta = status_data.get("meta", {})
    dest = (local_dest_dir or meta.get("artifact_pull_dir", "")).strip()
    if not dest:
        return {
            "status": "error",
            "task_id": safe_id,
            "error": "No `local_dest_dir` provided and `artifact_pull_dir` is empty in task metadata.",
        }
    expanded_dest = os.path.expanduser(dest)
    pve_workdir = (meta.get("pve_workdir") or "").strip()
    artifact_dir = (meta.get("artifact_dir") or "").strip()

    sub = (remote_subpath or "").strip()
    if sub:
        if sub.startswith("/"):
            return {
                "status": "error",
                "task_id": safe_id,
                "error": f"Invalid `remote_subpath` {sub!r}: absolute paths are forbidden.",
            }
        raw_parts = PurePosixPath(sub).parts
        if ".." in raw_parts:
            return {
                "status": "error",
                "task_id": safe_id,
                "error": f"Invalid `remote_subpath` {sub!r}: path traversal ('..') is forbidden.",
            }
        norm_workdir = posixpath.normpath(pve_workdir)
        resolved = posixpath.normpath(posixpath.join(norm_workdir, sub))
        if not (resolved == norm_workdir or resolved.startswith(norm_workdir + "/")):
            return {
                "status": "error",
                "task_id": safe_id,
                "error": f"Invalid `remote_subpath` {sub!r}: escapes pve_workdir.",
            }

        probe = _run_ssh(
            f"if [ -d {shlex.quote(resolved)} ]; then echo DIR; "
            f"elif [ -f {shlex.quote(resolved)} ]; then echo FILE; "
            f"else echo MISSING; fi",
            timeout_sec=20,
        )
        kind = (probe.stdout or "").strip()
        if kind == "MISSING" or probe.returncode != 0:
            return {
                "status": "error",
                "task_id": safe_id,
                "error": f"Remote path does not exist on PVE: {resolved}",
            }
        is_dir = kind == "DIR"
        local_target = (
            expanded_dest
            if is_dir
            else os.path.join(expanded_dest, posixpath.basename(resolved))
        )
    else:
        resolved = artifact_dir
        is_dir = True
        local_target = expanded_dest

    _rsync_from_pve(resolved, local_target, is_dir=is_dir, timeout_sec=300)

    pulled_files: list[dict[str, Any]] = []
    if is_dir:
        for root, _, files in os.walk(local_target):
            for fn in sorted(files):
                fp = os.path.join(root, fn)
                try:
                    pulled_files.append({"path": fp, "size": os.path.getsize(fp)})
                except OSError:
                    pass
    elif os.path.isfile(local_target):
        pulled_files.append({"path": local_target, "size": os.path.getsize(local_target)})

    return {
        "status": "pulled",
        "task_id": safe_id,
        "remote_src": resolved,
        "local_dest": local_target,
        "file_count": len(pulled_files),
        "files": pulled_files,
    }


# ---------------------------------------------------------------------------
# Track 2 — 7 PVE-Resident Colab Agent Orchestration Tools
# ---------------------------------------------------------------------------


@mcp.tool()
def colab_pve_dispatch(
    prompt: str,
    task_id: str = "",
    project_name: str = "",
    local_project_dir: str = "",
    local_resources: Optional[list[str]] = None,
    pve_workdir: str = "",
    sync_mode: SyncMode = "auto",
    exclude_patterns: Optional[list[str]] = None,
    artifact_pull_dir: str = "",
    tier: WorkerTier = "dev",
    model: str = "",
    account: str = "",
    warm_hours: int = 2,
    colab_account: str = "",
) -> str:
    """Dispatch an autonomous Colab subagent task into a PVE-resident `antiverse-run` Zellij session.

    `account` selects the PVE `agy-account` for the outer Antigravity worker;
    `colab_account` independently selects the Google Colab account profile (defaults to `COLAB_ACCOUNT` or `accounts.json`).
    """
    prompt_clean = (prompt or "").strip()
    if not prompt_clean:
        return _json_dumps({"status": "error", "error": "`prompt` must be non-empty."})
    if sync_mode not in ("auto", "mutagen", "rsync"):
        return _json_dumps({"status": "error", "error": f"Invalid sync_mode: {sync_mode!r}"})
    if tier not in ("dev", "ops", "pro"):
        return _json_dumps({"status": "error", "error": f"Invalid tier: {tier!r}"})

    try:
        colab_profile = resolve_colab_account(colab_account)
    except ValueError as exc:
        return _json_dumps({"status": "error", "error": str(exc)})

    safe_task_id = _sanitize_task_id(task_id)
    local_proj_raw = (local_project_dir or "").strip()
    local_proj_abs = (
        os.path.abspath(os.path.expanduser(local_proj_raw)) if local_proj_raw else ""
    )

    inferred_project = (project_name or "").strip()
    if not inferred_project and local_proj_abs:
        inferred_project = os.path.basename(local_proj_abs.rstrip(os.sep))
    safe_project = _sanitize_project_name(inferred_project)

    # Resolve Mutagen vs Rsync
    resolved_mutagen_dir = ""
    explicit_pve_dir = (pve_workdir or "").strip()
    try:
        if explicit_pve_dir:
            if _pve_dir_exists(explicit_pve_dir):
                resolved_mutagen_dir = explicit_pve_dir
        else:
            if local_proj_abs:
                resolved_mutagen_dir = _detect_mutagen_beta_path(local_proj_abs)
            if not resolved_mutagen_dir:
                candidate_pve = f"/root/Projects/{safe_project}"
                if _pve_dir_exists(candidate_pve):
                    resolved_mutagen_dir = candidate_pve
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        return _json_dumps(
            {"status": "error", "task_id": safe_task_id, "error": f"PVE probe failed: {exc}"}
        )

    if sync_mode == "mutagen":
        if not resolved_mutagen_dir:
            return _json_dumps(
                {
                    "status": "error",
                    "task_id": safe_task_id,
                    "error": (
                        f"sync_mode='mutagen' requested, but no PVE workspace was found for "
                        f"local_project_dir={local_proj_raw!r} / pve_workdir={explicit_pve_dir!r} "
                        f"/ /root/Projects/{safe_project}. Use sync_mode='auto' or 'rsync'."
                    ),
                }
            )
        effective_sync_mode = "mutagen"
        workdir = resolved_mutagen_dir
    elif sync_mode == "rsync":
        effective_sync_mode = "rsync"
        workdir = posixpath.join(PVE_STAGING_ROOT, safe_project, safe_task_id, "workspace")
    else:
        if resolved_mutagen_dir:
            effective_sync_mode = "mutagen"
            workdir = resolved_mutagen_dir
        else:
            effective_sync_mode = "rsync"
            workdir = posixpath.join(PVE_STAGING_ROOT, safe_project, safe_task_id, "workspace")

    merged_excludes = _merge_excludes(exclude_patterns)
    staged_manifest: list[dict[str, str]] = []

    try:
        mk_proc = _run_ssh(f"mkdir -p {shlex.quote(workdir)}", timeout_sec=30)
        if mk_proc.returncode != 0:
            raise RuntimeError(
                f"mkdir workdir failed (rc={mk_proc.returncode}): {mk_proc.stderr or mk_proc.stdout}"
            )

        resources = [r.strip() for r in (local_resources or []) if r and r.strip()]
        if resources:
            for res in resources:
                res_exp = os.path.expanduser(res)
                if os.path.isabs(res_exp):
                    res_abs = os.path.abspath(res_exp)
                elif local_proj_abs:
                    res_abs = os.path.abspath(os.path.join(local_proj_abs, res_exp))
                else:
                    res_abs = os.path.abspath(res_exp)

                if not os.path.exists(res_abs):
                    return _json_dumps(
                        {
                            "status": "error",
                            "task_id": safe_task_id,
                            "error": f"Resource not found on local host: {res_abs}",
                        }
                    )

                inside_project = bool(
                    local_proj_abs
                    and os.path.commonpath([local_proj_abs, res_abs]) == local_proj_abs
                )
                if inside_project:
                    rel = os.path.relpath(res_abs, local_proj_abs).replace(os.sep, "/")
                    remote_dest = workdir if rel == "." else posixpath.join(workdir, rel)
                else:
                    subdir = "_colab_resources" if effective_sync_mode == "mutagen" else "_external"
                    remote_dest = posixpath.join(workdir, subdir, os.path.basename(res_abs))

                if os.path.isfile(res_abs):
                    # Explicit single-file items ALWAYS bypass weight-extension excludes.
                    _rsync_to_pve(res_abs, remote_dest, excludes=None, is_dir=False)
                    staged_manifest.append(
                        {"local": res_abs, "pve": remote_dest, "type": "file"}
                    )
                else:
                    _rsync_to_pve(
                        res_abs, remote_dest, excludes=merged_excludes, is_dir=True
                    )
                    staged_manifest.append(
                        {"local": res_abs, "pve": remote_dest, "type": "dir"}
                    )
        elif effective_sync_mode == "rsync" and local_proj_abs:
            if not os.path.isdir(local_proj_abs):
                return _json_dumps(
                    {
                        "status": "error",
                        "task_id": safe_task_id,
                        "error": f"local_project_dir does not exist: {local_proj_abs}",
                    }
                )
            _rsync_to_pve(
                local_proj_abs, workdir, excludes=merged_excludes, is_dir=True
            )
            staged_manifest.append(
                {"local": local_proj_abs, "pve": workdir, "type": "dir"}
            )
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        return _json_dumps(
            {
                "status": "error",
                "task_id": safe_task_id,
                "error": f"Workspace/resource staging failed: {exc}",
            }
        )

    selected_model = _resolve_pve_model(tier, explicit_model=model)
    task_dir = posixpath.join(PVE_STAGING_ROOT, "_tasks", safe_task_id)
    artifact_dir = posixpath.join(task_dir, "artifacts")
    report_file = posixpath.join(task_dir, "report.md")
    prompt_file = posixpath.join(task_dir, "prompt.txt")
    run_sh = posixpath.join(task_dir, "run.sh")
    signal_file = f"/tmp/colab_{safe_task_id}.signal"
    session_name = f"[{safe_project}] colab-{safe_task_id}"
    log_file = f"/tmp/antiverse_colab_{safe_task_id}.log"
    pull_dir_clean = (
        os.path.expanduser(artifact_pull_dir.strip()) if artifact_pull_dir.strip() else ""
    )

    meta = {
        "task_id": safe_task_id,
        "project_name": safe_project,
        "session_name": session_name,
        "sync_mode": effective_sync_mode,
        "local_project_dir": local_proj_abs,
        "pve_workdir": workdir,
        "artifact_dir": artifact_dir,
        "artifact_pull_dir": pull_dir_clean,
        "signal_file": signal_file,
        "report_file": report_file,
        "log_file": log_file,
        "tier": tier,
        "model": selected_model,
        "account": account.strip(),
        "colab_account": colab_profile.name,
        "colab_account_email": colab_profile.email,
        "warm_hours": max(0, int(warm_hours)),
        "staged_manifest": staged_manifest,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }

    worker_prompt = _build_worker_prompt(
        user_prompt=prompt_clean,
        task_id=safe_task_id,
        workdir=workdir,
        artifact_dir=artifact_dir,
        report_file=report_file,
        signal_file=signal_file,
        staged_manifest=staged_manifest,
        colab_profile=colab_profile,
    )
    run_sh_text = _build_worker_run_sh(
        workdir=workdir,
        prompt_file=prompt_file,
        model_id=selected_model,
        account=account,
        colab_account=colab_profile.name,
    )

    try:
        _write_pve_task_bundle(
            task_dir=task_dir,
            artifact_dir=artifact_dir,
            signal_file=signal_file,
            task_id=safe_task_id,
            meta=meta,
            prompt_text=worker_prompt,
            run_sh_text=run_sh_text,
        )
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        return _json_dumps(
            {
                "status": "error",
                "task_id": safe_task_id,
                "error": f"Failed writing PVE task bundle: {exc}",
            }
        )

    launch_cmd = (
        f"antiverse-run"
        f" --name {shlex.quote(session_name)}"
        f" --tier {shlex.quote(tier)}"
        f" --warm-hours {max(0, int(warm_hours))}"
        f" --signal-file {shlex.quote(signal_file)}"
        f" --log {shlex.quote(log_file)}"
        f" --cwd {shlex.quote(workdir)}"
        f" --force"
        f" -- {shlex.quote(run_sh)}"
    )
    try:
        launch_proc = _run_ssh(launch_cmd, timeout_sec=60)
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        return _json_dumps(
            {
                "status": "error",
                "task_id": safe_task_id,
                "error": f"Failed launching antiverse-run: {exc}",
            }
        )

    if launch_proc.returncode != 0:
        return _json_dumps(
            {
                "status": "error",
                "task_id": safe_task_id,
                "error": f"antiverse-run exited with code {launch_proc.returncode}",
                "stdout": (launch_proc.stdout or "").strip(),
                "stderr": (launch_proc.stderr or "").strip(),
            }
        )

    return _json_dumps(
        {
            "status": "dispatched",
            "task_id": safe_task_id,
            "session_name": session_name,
            "sync_mode": effective_sync_mode,
            "pve_workdir": workdir,
            "artifact_dir": artifact_dir,
            "artifact_pull_dir": pull_dir_clean,
            "signal_file": signal_file,
            "report_file": report_file,
            "log_file": log_file,
            "model": selected_model,
            "account": account.strip(),
            "colab_account": colab_profile.name,
            "colab_account_email": colab_profile.email,
            "staged_manifest": staged_manifest,
            "attach_cmd": f"ssh -t {PVE_HOST} \"antiverse attach '{session_name}'\"",
        }
    )


@mcp.tool()
def colab_pve_status(task_id: str, tail_lines: int = 40) -> str:
    """Inspect status, Zellij session state, artifacts, report, and log tail for a PVE Colab task."""
    if not (task_id or "").strip():
        return _json_dumps({"status": "error", "error": "`task_id` is required."})
    try:
        data = _fetch_pve_task_status_data(task_id, tail_lines=tail_lines)
        return _json_dumps(data)
    except (OSError, RuntimeError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
        return _json_dumps(
            {
                "status": "error",
                "task_id": _sanitize_task_id(task_id),
                "error": f"Failed querying PVE task status: {exc}",
            }
        )


@mcp.tool()
def colab_pve_wait(
    task_id: str,
    max_wait_sec: int = 300,
    poll_interval_sec: int = 15,
    auto_pull_artifacts: bool = True,
) -> str:
    """Poll a PVE Colab task until DONE/FAILED (sleep-resilient), trigger backup reaper, and pull artifacts."""
    if not (task_id or "").strip():
        return _json_dumps({"status": "error", "error": "`task_id` is required."})

    safe_id = _sanitize_task_id(task_id)
    interval = max(1, int(poll_interval_sec))
    deadline = time.monotonic() + max(0, int(max_wait_sec))
    consecutive_ssh_errors = 0
    max_ssh_errors = 5
    last_data: dict[str, Any] = {}

    def _enrich_colab_account(payload: dict[str, Any]) -> dict[str, Any]:
        meta_obj = payload.get("meta") if isinstance(payload.get("meta"), dict) else {}
        if not payload.get("colab_account") and meta_obj.get("colab_account"):
            payload["colab_account"] = meta_obj["colab_account"]
        if not payload.get("colab_account_email") and meta_obj.get("colab_account_email"):
            payload["colab_account_email"] = meta_obj["colab_account_email"]
        return payload

    while True:
        try:
            data = _fetch_pve_task_status_data(safe_id, tail_lines=40)
            consecutive_ssh_errors = 0
        except (OSError, RuntimeError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
            consecutive_ssh_errors += 1
            if consecutive_ssh_errors > max_ssh_errors:
                return _json_dumps(
                    {
                        "status": "error",
                        "task_id": safe_id,
                        "error": (
                            f"Exceeded {max_ssh_errors} consecutive SSH failures while "
                            f"waiting for task {safe_id}: {exc}"
                        ),
                    }
                )
            if time.monotonic() >= deadline:
                return _json_dumps(
                    {
                        "status": "timed_out",
                        "task_id": safe_id,
                        "error": f"Timed out after transient SSH error: {exc}",
                    }
                )
            time.sleep(min(interval, max(0.0, deadline - time.monotonic())))
            continue

        if data.get("status") != "ok":
            return _json_dumps(data)

        last_data = data
        state = data.get("state", "UNKNOWN")
        if state in ("DONE", "FAILED"):
            session_name = data.get("session_name", "")
            if session_name:
                reap_inner = f"sleep 60; antiverse reap {shlex.quote(session_name)}"
                reap_cmd = f"nohup bash -c {shlex.quote(reap_inner)} >/dev/null 2>&1 &"
                try:
                    _run_ssh(reap_cmd, timeout_sec=15)
                except Exception:
                    pass

            pulled_info: Optional[dict[str, Any]] = None
            if auto_pull_artifacts and data.get("artifact_pull_dir"):
                try:
                    pulled_info = _pull_pve_artifacts(
                        safe_id, local_dest_dir=data["artifact_pull_dir"]
                    )
                except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
                    pulled_info = {"status": "error", "error": str(exc)}

            result = _enrich_colab_account(dict(data))
            result["status"] = "completed"
            if pulled_info is not None:
                result["pulled_artifacts"] = pulled_info
            return _json_dumps(result)

        remaining = deadline - time.monotonic()
        if remaining <= 0:
            result = _enrich_colab_account(dict(last_data))
            result["status"] = "timed_out"
            return _json_dumps(result)
        time.sleep(min(interval, remaining))


@mcp.tool()
def colab_pve_send(task_id: str, message: str) -> str:
    """Send follow-up text + Enter (`write-chars` + `write 13`) to a live PVE Colab Zellij session."""
    if not (task_id or "").strip() or not (message or "").strip():
        return _json_dumps(
            {"status": "error", "error": "Both `task_id` and `message` are required."}
        )
    try:
        data = _fetch_pve_task_status_data(task_id, tail_lines=5)
    except (OSError, RuntimeError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
        return _json_dumps({"status": "error", "error": f"Status check failed: {exc}"})

    if data.get("status") != "ok":
        return _json_dumps(data)
    if data.get("zellij_state") != "RUNNING":
        return _json_dumps(
            {
                "status": "error",
                "task_id": data["task_id"],
                "zellij_state": data.get("zellij_state"),
                "error": f"Zellij session {data.get('session_name')!r} is not RUNNING.",
            }
        )

    sess = data["session_name"]
    cmd = (
        f"zellij --session {shlex.quote(sess)} action write-chars {shlex.quote(message)} "
        f"&& zellij --session {shlex.quote(sess)} action write 13"
    )
    try:
        proc = _run_ssh(cmd, timeout_sec=30)
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        return _json_dumps({"status": "error", "error": f"Failed sending message: {exc}"})

    if proc.returncode != 0:
        return _json_dumps(
            {
                "status": "error",
                "task_id": data["task_id"],
                "error": f"zellij write failed (rc={proc.returncode}): {proc.stderr or proc.stdout}",
            }
        )
    return _json_dumps(
        {"status": "sent", "task_id": data["task_id"], "session_name": sess}
    )


@mcp.tool()
def colab_pve_pull(
    task_id: str,
    local_dest_dir: str = "",
    remote_subpath: str = "",
) -> str:
    """Pull artifacts (or a validated subpath under `pve_workdir`) from PVE to local host via rsync."""
    if not (task_id or "").strip():
        return _json_dumps({"status": "error", "error": "`task_id` is required."})
    try:
        res = _pull_pve_artifacts(
            task_id, local_dest_dir=local_dest_dir, remote_subpath=remote_subpath
        )
        return _json_dumps(res)
    except (OSError, RuntimeError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
        return _json_dumps(
            {
                "status": "error",
                "task_id": _sanitize_task_id(task_id),
                "error": f"Pull failed: {exc}",
            }
        )


@mcp.tool()
def colab_pve_list(limit: int = 20) -> str:
    """List PVE Colab tasks sorted newest-first with signal state, `colab_account`, and live Zellij status."""
    lim = max(1, int(limit))
    tasks_root = posixpath.join(PVE_STAGING_ROOT, "_tasks")
    remote_script = (
        "import glob, json, os, subprocess\n"
        f"tasks_root = {tasks_root!r}\n"
        f"lim = {lim}\n"
        "live = {}\n"
        "try:\n"
        "    zp = subprocess.run(['zellij', 'list-sessions', '--no-formatting'], capture_output=True, text=True, timeout=10)\n"
        "    if zp.returncode != 0:\n"
        "        zp = subprocess.run(['zellij', 'list-sessions'], capture_output=True, text=True, timeout=10)\n"
        "    for line in (zp.stdout or '').splitlines():\n"
        "        s = line.strip()\n"
        "        if s:\n"
        "            live[s] = 'EXITED' if 'EXITED' in s else 'RUNNING'\n"
        "except Exception:\n"
        "    pass\n"
        "metas = []\n"
        "for mp in glob.glob(os.path.join(tasks_root, '*', 'meta.json')):\n"
        "    try:\n"
        "        with open(mp, 'r', encoding='utf-8', errors='replace') as f:\n"
        "            m = json.load(f)\n"
        "        m['_mtime'] = os.path.getmtime(mp)\n"
        "        metas.append(m)\n"
        "    except Exception:\n"
        "        pass\n"
        "metas.sort(key=lambda m: (m.get('created_at', ''), m.get('_mtime', 0)), reverse=True)\n"
        "out = []\n"
        "for m in metas[:lim]:\n"
        "    tid = m.get('task_id', '')\n"
        "    sig_path = m.get('signal_file', f'/tmp/colab_{tid}.signal')\n"
        "    sig = ''\n"
        "    if os.path.isfile(sig_path):\n"
        "        with open(sig_path, 'r', encoding='utf-8', errors='replace') as f:\n"
        "            sig = f.read().strip()\n"
        "    sname = m.get('session_name', '')\n"
        "    zstate = 'ABSENT'\n"
        "    for line, st in live.items():\n"
        "        if sname and sname in line:\n"
        "            zstate = st\n"
        "            break\n"
        "    out.append({\n"
        "        'task_id': tid,\n"
        "        'project_name': m.get('project_name', ''),\n"
        "        'session_name': sname,\n"
        "        'sync_mode': m.get('sync_mode', ''),\n"
        "        'model': m.get('model', ''),\n"
        "        'colab_account': m.get('colab_account', ''),\n"
        "        'colab_account_email': m.get('colab_account_email', ''),\n"
        "        'created_at': m.get('created_at', ''),\n"
        "        'signal': sig,\n"
        "        'zellij_state': zstate,\n"
        "        'pve_workdir': m.get('pve_workdir', ''),\n"
        "    })\n"
        "print(json.dumps({'status': 'ok', 'count': len(out), 'tasks': out}, ensure_ascii=False))\n"
    )
    try:
        proc = _run_ssh(f"python3 -c {shlex.quote(remote_script)}", timeout_sec=30)
        if proc.returncode != 0:
            return _json_dumps(
                {
                    "status": "error",
                    "error": f"List query failed (rc={proc.returncode}): {proc.stderr or proc.stdout}",
                }
            )
        return (proc.stdout or "{}").strip()
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        return _json_dumps({"status": "error", "error": f"Failed listing PVE tasks: {exc}"})


@mcp.tool()
def colab_pve_cancel(
    task_id: str,
    stop_colab_session: str = "",
    colab_account: str = "",
) -> str:
    """Cancel a PVE Colab task, reap/kill its Zellij session, and optionally stop a Colab VM.

    When `stop_colab_session` is set, uses explicit `colab_account` if provided, otherwise falls
    back to `colab_account` recorded in the task's `meta.json`, or the default configured account.
    """
    if not (task_id or "").strip():
        return _json_dumps({"status": "error", "error": "`task_id` is required."})

    safe_id = _sanitize_task_id(task_id)
    session_name = ""
    signal_file = f"/tmp/colab_{safe_id}.signal"
    meta_colab_account = ""
    try:
        data = _fetch_pve_task_status_data(safe_id, tail_lines=5)
        if data.get("status") == "ok":
            session_name = data.get("session_name", "")
            meta_obj = data.get("meta", {}) if isinstance(data.get("meta"), dict) else {}
            signal_file = meta_obj.get("signal_file", signal_file)
            meta_colab_account = str(
                meta_obj.get("colab_account", "") or data.get("colab_account", "") or ""
            ).strip()
    except Exception:
        pass

    try:
        sig_cmd = f"printf '%s\\n' 'FAILED: CANCELLED_BY_USER' > {shlex.quote(signal_file)}"
        if session_name:
            reap_cmd = (
                f"{sig_cmd}; "
                f"(antiverse reap {shlex.quote(session_name)} --force "
                f"|| zellij kill-session {shlex.quote(session_name)} || true)"
            )
        else:
            reap_cmd = sig_cmd
        _run_ssh(reap_cmd, timeout_sec=30)
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        return _json_dumps(
            {"status": "error", "task_id": safe_id, "error": f"Cancel failed: {exc}"}
        )

    target_colab_account = (colab_account or "").strip() or meta_colab_account
    stop_result: Optional[str] = None
    if stop_colab_session.strip():
        stop_result = _run_colab_cmd(
            ["stop", "-s", stop_colab_session.strip()],
            colab_account=target_colab_account,
            timeout_sec=60,
        )

    out: dict[str, Any] = {
        "status": "cancelled",
        "task_id": safe_id,
        "session_name": session_name,
        "signal_file": signal_file,
    }
    if target_colab_account:
        out["colab_account"] = target_colab_account
    if stop_result is not None:
        out["colab_stop_result"] = stop_result
    return _json_dumps(out)


def _run_self_test() -> int:
    exec_mode = resolve_exec_mode()
    if exec_mode == "local":
        colab_bin: Optional[str] = resolve_colab_bin()
    else:
        colab_bin = f"remote:{PVE_HOST}"

    cfg_path = get_accounts_config_path()
    cfg_exists = cfg_path.is_file()
    configured_accounts: list[str] = []
    default_account = ""
    accounts_error = ""
    if cfg_exists:
        try:
            cfg = load_accounts_config()
            accounts_map = cfg.get("accounts")
            if isinstance(accounts_map, dict):
                configured_accounts = list(accounts_map.keys())
            default_account = resolve_colab_account("").name
        except ValueError as exc:
            accounts_error = str(exc)
    else:
        default_account = "default"

    tools = asyncio.run(mcp.list_tools())
    tool_names = [t.name for t in tools]
    payload: dict[str, Any] = {
        "status": "ok",
        "exec_mode": exec_mode,
        "pve_host": PVE_HOST,
        "colab_bin": colab_bin,
        "tool_count": len(tool_names),
        "tools": tool_names,
        "accounts_config_path": str(cfg_path),
        "accounts_config_exists": cfg_exists,
        "default_account": default_account,
        "configured_accounts": configured_accounts,
    }
    if accounts_error:
        payload["accounts_error"] = accounts_error
    print(_json_dumps(payload))
    return 0


if __name__ == "__main__":
    if "--self-test" in sys.argv[1:]:
        raise SystemExit(_run_self_test())
    mcp.run()
