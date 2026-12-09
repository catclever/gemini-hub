from __future__ import annotations

import base64
import importlib.util
import inspect
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

_PLUGIN_DIR = Path(__file__).resolve().parent.parent
_SCRIPTS_DIR = _PLUGIN_DIR / "scripts"
_DEFAULT_TARGET = _SCRIPTS_DIR / "colab_cli_mcp.py"
_MODULE_PATH = Path(os.environ.get("COLAB_MCP_MODULE_PATH") or _DEFAULT_TARGET)
_COLAB_AS_PATH = Path(
    os.environ.get("COLAB_AS_SCRIPT_PATH") or (_SCRIPTS_DIR / "colab-as")
)
_ACCOUNTS_DRAFT_PATH = Path(
    os.environ.get("COLAB_ACCOUNTS_DRAFT_PATH") or (_PLUGIN_DIR / "accounts.json")
)
_COLAB_GDRIVE_AUTH_PATH = Path(
    os.environ.get("COLAB_GDRIVE_AUTH_PATH") or (_SCRIPTS_DIR / "colab-gdrive-auth")
)


def _load_module():
    spec = importlib.util.spec_from_file_location("colab_cli_mcp_under_test", _MODULE_PATH)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["colab_cli_mcp_under_test"] = mod
    spec.loader.exec_module(mod)
    return mod


colab_mcp = _load_module()


def _cp(
    returncode: int = 0, stdout: str = "", stderr: str = ""
) -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(
        args=["ssh"], returncode=returncode, stdout=stdout, stderr=stderr
    )


def _sample_accounts_dict(
    default_account: str = "kaelina",
    kaelina_local_home: str = "~/.colab_profiles/kaelina",
    catclever_local_home: str = "~",
    include_rclone_remote: bool = True,
) -> dict:
    kaelina_entry = {
        "email": "kaelina1029@gmail.com",
        "tier": "pro+",
        "pve_home": "/root/.colab_profiles/kaelina",
        "local_home": kaelina_local_home,
        "notes": "Default Google Colab Pro+ profile",
    }
    catclever_entry = {
        "email": "saint.archangel.satan@gmail.com",
        "tier": "pro+",
        "pve_home": "/root",
        "local_home": catclever_local_home,
        "notes": "Legacy /root and ~ Google Colab Pro+ profile",
    }
    if include_rclone_remote:
        kaelina_entry["rclone_remote"] = "gdrive_kaelina"
        catclever_entry["rclone_remote"] = "gdrive_catclever"
    return {
        "default_account": default_account,
        "accounts": {
            "kaelina": kaelina_entry,
            "catclever": catclever_entry,
        },
    }


def _write_accounts_json(path: Path, data: dict) -> Path:
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return path


class TestExecModeAndTransport(unittest.TestCase):
    def test_resolve_exec_mode_env_and_platform(self) -> None:
        with mock.patch.dict(os.environ, {"COLAB_EXEC_MODE": "LOCAL"}, clear=False):
            self.assertEqual(colab_mcp.resolve_exec_mode(), "local")
        with mock.patch.dict(os.environ, {"COLAB_EXEC_MODE": "PVE_BRIDGE"}, clear=False):
            self.assertEqual(colab_mcp.resolve_exec_mode(), "pve_bridge")
        with mock.patch.dict(os.environ, {"COLAB_EXEC_MODE": ""}, clear=False):
            with mock.patch.object(colab_mcp.sys, "platform", "darwin"):
                self.assertEqual(colab_mcp.resolve_exec_mode(), "pve_bridge")
            with mock.patch.object(colab_mcp.sys, "platform", "linux"):
                self.assertEqual(colab_mcp.resolve_exec_mode(), "local")

    def test_build_ssh_base_cmd(self) -> None:
        cm = colab_mcp._build_ssh_base_cmd(True)
        self.assertEqual(cm[0], "ssh")
        self.assertIn("BatchMode=yes", cm)
        self.assertIn("ControlMaster=auto", cm)
        self.assertIn("ControlPersist=60", cm)
        self.assertIn("ControlPath=/tmp/colab_pve_ssh_%r@%h:%p", cm)

        no_cm = colab_mcp._build_ssh_base_cmd(False)
        self.assertIn("ControlMaster=no", no_cm)
        self.assertNotIn("ControlMaster=auto", no_cm)

    def test_run_ssh_stale_controlmaster_retry_on_255(self) -> None:
        calls: list[tuple[list[str], dict]] = []

        def fake_run(cmd, **kwargs):
            calls.append((cmd, kwargs))
            if len(calls) == 1:
                return _cp(255, "", "Control socket connect failed")
            return _cp(0, "ok\n", "")

        with mock.patch.object(colab_mcp.subprocess, "run", side_effect=fake_run), mock.patch.object(
            colab_mcp, "_cleanup_ssh_control_sockets"
        ) as cleanup_mock:
            res = colab_mcp._run_ssh("echo hi")

        self.assertEqual(res.returncode, 0)
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0][1].get("stdin"), subprocess.DEVNULL)
        self.assertIn("ControlMaster=auto", calls[0][0])
        self.assertIn("ControlMaster=no", calls[1][0])
        cleanup_mock.assert_called_once()

    def test_run_ssh_retry_on_timeout(self) -> None:
        calls = 0

        def fake_run(cmd, **kwargs):
            nonlocal calls
            calls += 1
            if calls == 1:
                raise subprocess.TimeoutExpired(cmd=cmd, timeout=10)
            return _cp(0, "recovered\n", "")

        with mock.patch.object(colab_mcp.subprocess, "run", side_effect=fake_run), mock.patch.object(
            colab_mcp, "_cleanup_ssh_control_sockets"
        ) as cleanup_mock:
            res = colab_mcp._run_ssh("echo hi")

        self.assertEqual(res.returncode, 0)
        self.assertEqual(calls, 2)
        cleanup_mock.assert_called_once()


class TestTrack1Tools(unittest.TestCase):
    def test_pve_passthrough_and_drivemount(self) -> None:
        ssh_calls: list[tuple[str, object, int]] = []

        def fake_ssh(remote_cmd: str, *, stdin_text=None, timeout_sec: int = 120, retries: int = 1):
            ssh_calls.append((remote_cmd, stdin_text, timeout_sec))
            return _cp(0, "sessions-ok\n", "")

        with tempfile.TemporaryDirectory() as tmpdir:
            missing_cfg = str(Path(tmpdir) / "no_accounts.json")
            env_patch = {
                "COLAB_EXEC_MODE": "pve_bridge",
                "COLAB_ACCOUNTS_CONFIG": missing_cfg,
                "COLAB_ACCOUNT": "",
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "_run_ssh", side_effect=fake_ssh
            ):
                out1 = colab_mcp.colab_sessions()
                out2 = colab_mcp.colab_usage()
                out3 = colab_mcp.colab_status(session="gpu1")
                out4 = colab_mcp.colab_new(session="gpu1", gpu="A100", high_mem=True)
                out5 = colab_mcp.colab_ls(path="/content", session="gpu1")
                out6 = colab_mcp.colab_rm(path="/content/a.txt", session="gpu1")
                out7 = colab_mcp.colab_url(session="gpu1")
                out8 = colab_mcp.colab_restart_kernel(session="gpu1")
                out9 = colab_mcp.colab_stop(session="gpu1")
                out10 = colab_mcp.colab_drivemount(session="gpu1")

        for out in (out1, out2, out3, out4, out5, out6, out7, out8, out9, out10):
            self.assertIn("exit_code: 0", out)

        self.assertIn("NO_COLOR=1", ssh_calls[0][0])
        self.assertIn("colab sessions < /dev/null", ssh_calls[0][0])
        self.assertNotIn("HOME=", ssh_calls[0][0])
        self.assertIsNone(ssh_calls[0][1])
        self.assertIn("colab new -s gpu1 --gpu A100 --high-mem < /dev/null", ssh_calls[3][0])
        # colab_drivemount must pass stdin_text="" and timeout_sec=45
        self.assertEqual(ssh_calls[-1][1], "")
        self.assertEqual(ssh_calls[-1][2], 45)

    def test_upload_run_install_stage_mac_paths(self) -> None:
        staged_calls: list[tuple[str, str, bool]] = []
        ssh_cmds: list[str] = []

        def fake_rsync_to(
            local_path: str,
            remote_dest: str,
            *,
            excludes=None,
            is_dir: bool = False,
            timeout_sec: int = 300,
        ):
            staged_calls.append((local_path, remote_dest, is_dir))
            return _cp(0)

        def fake_ssh(remote_cmd: str, *, stdin_text=None, timeout_sec: int = 120, retries: int = 1):
            ssh_cmds.append(remote_cmd)
            return _cp(0, "ok", "")

        with tempfile.TemporaryDirectory() as tmpdir:
            missing_cfg = str(Path(tmpdir) / "no_accounts.json")
            env_patch = {
                "COLAB_EXEC_MODE": "pve_bridge",
                "COLAB_ACCOUNTS_CONFIG": missing_cfg,
                "COLAB_ACCOUNT": "",
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "_rsync_to_pve", side_effect=fake_rsync_to
            ), mock.patch.object(colab_mcp, "_run_ssh", side_effect=fake_ssh):
                colab_mcp.colab_upload("/Users/kael/data/train.py", "/content/train.py", session="s1")
                colab_mcp.colab_upload("/root/already_on_pve/a.py", "/content/a.py", session="s1")
                colab_mcp.colab_run(
                    "/Users/kael/scripts/job.py", script_args=["--epochs", "2"], gpu="T4"
                )
                colab_mcp.colab_install(
                    requirement_file="/Users/kael/reqs/requirements.txt", session="s1"
                )

        self.assertEqual(len(staged_calls), 3)
        self.assertIn("/_direct/", staged_calls[0][1])
        self.assertTrue(staged_calls[0][1].endswith("/train.py"))
        colab_cmds = [c for c in ssh_cmds if not c.startswith("rm -rf ")]
        cleanup_cmds = [c for c in ssh_cmds if c.startswith("rm -rf ") and "/_direct/" in c]
        self.assertEqual(len(colab_cmds), 4)
        self.assertEqual(len(cleanup_cmds), 3)
        self.assertIn(staged_calls[0][1], colab_cmds[0])
        # /root/... path should NOT trigger staging
        self.assertIn("/root/already_on_pve/a.py", colab_cmds[1])
        self.assertIn(staged_calls[1][1], colab_cmds[2])
        self.assertIn(staged_calls[2][1], colab_cmds[3])

    def test_exec_download_log_pullback_and_cleanup(self) -> None:
        pulled: list[tuple[str, str]] = []
        ssh_cmds: list[str] = []

        def fake_ssh(remote_cmd: str, *, stdin_text=None, timeout_sec: int = 120, retries: int = 1):
            ssh_cmds.append(remote_cmd)
            return _cp(0, "done", "")

        def fake_rsync_to(local_path: str, remote_dest: str, **kwargs):
            return _cp(0)

        def fake_rsync_from(remote_src: str, local_dest: str, **kwargs):
            pulled.append((remote_src, local_dest))
            return _cp(0)

        with tempfile.TemporaryDirectory() as tmpdir:
            missing_cfg = str(Path(tmpdir) / "no_accounts.json")
            env_patch = {
                "COLAB_EXEC_MODE": "pve_bridge",
                "COLAB_ACCOUNTS_CONFIG": missing_cfg,
                "COLAB_ACCOUNT": "",
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "_run_ssh", side_effect=fake_ssh
            ), mock.patch.object(
                colab_mcp, "_rsync_to_pve", side_effect=fake_rsync_to
            ), mock.patch.object(colab_mcp, "_rsync_from_pve", side_effect=fake_rsync_from):
                res_exec = colab_mcp.colab_exec(
                    session="s1",
                    file_path="/Users/kael/nb.py",
                    output_image="/Users/kael/out/plot.png",
                )
                res_dl = colab_mcp.colab_download(
                    "/content/ckpt.pt", "/Users/kael/out/ckpt.pt", session="s1"
                )
                res_log = colab_mcp.colab_log(
                    session="s1", output_path="/Users/kael/out/history.md"
                )

        self.assertIn("exit_code: 0", res_exec)
        self.assertIn("exit_code: 0", res_dl)
        self.assertIn("exit_code: 0", res_log)
        self.assertEqual(len(pulled), 3)
        self.assertEqual(pulled[0][1], "/Users/kael/out/plot.png")
        self.assertEqual(pulled[1][1], "/Users/kael/out/ckpt.pt")
        self.assertEqual(pulled[2][1], "/Users/kael/out/history.md")
        self.assertTrue(any("rm -rf " in c and "/_downloads/" in c for c in ssh_cmds))

    def test_local_mode_runs_local_binary(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            missing_cfg = str(Path(tmpdir) / "no_accounts.json")
            env_patch = {
                "COLAB_EXEC_MODE": "local",
                "COLAB_ACCOUNTS_CONFIG": missing_cfg,
                "COLAB_ACCOUNT": "",
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "resolve_colab_bin", return_value="/usr/local/bin/colab"
            ), mock.patch.object(
                colab_mcp.subprocess, "run", return_value=_cp(0, "local-sessions", "")
            ) as run_mock:
                out = colab_mcp.colab_sessions()

        self.assertIn("exit_code: 0", out)
        self.assertIn("local-sessions", out)
        self.assertEqual(run_mock.call_args[0][0], ["/usr/local/bin/colab", "sessions"])
        self.assertEqual(run_mock.call_args[1].get("stdin"), subprocess.DEVNULL)


class TestMultiAccountConfigAndResolution(unittest.TestCase):
    def test_draft_accounts_json_schema(self) -> None:
        self.assertTrue(
            _ACCOUNTS_DRAFT_PATH.is_file(),
            f"Accounts config missing at {_ACCOUNTS_DRAFT_PATH}",
        )
        data = json.loads(_ACCOUNTS_DRAFT_PATH.read_text(encoding="utf-8"))
        self.assertEqual(data["default_account"], "kaelina")
        self.assertIn("kaelina", data["accounts"])
        self.assertIn("catclever", data["accounts"])
        self.assertEqual(data["accounts"]["kaelina"]["email"], "kaelina1029@gmail.com")
        self.assertEqual(data["accounts"]["kaelina"]["pve_home"], "/root/.colab_profiles/kaelina")
        self.assertEqual(data["accounts"]["kaelina"]["local_home"], "~/.colab_profiles/kaelina")
        self.assertEqual(data["accounts"]["kaelina"]["rclone_remote"], "gdrive_kaelina")
        self.assertEqual(
            data["accounts"]["catclever"]["email"], "saint.archangel.satan@gmail.com"
        )
        self.assertEqual(data["accounts"]["catclever"]["pve_home"], "/root")
        self.assertEqual(data["accounts"]["catclever"]["local_home"], "~")
        self.assertEqual(data["accounts"]["catclever"]["rclone_remote"], "gdrive_catclever")

    def test_rclone_remote_fallback_and_config_path_resolution(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg_path = _write_accounts_json(
                Path(tmpdir) / "accounts.json",
                _sample_accounts_dict(include_rclone_remote=False),
            )
            with mock.patch.dict(
                os.environ,
                {
                    "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                    "COLAB_ACCOUNT": "",
                    "COLAB_EXEC_MODE": "pve_bridge",
                    "COLAB_RCLONE_CONFIG": "",
                },
            ):
                p_k = colab_mcp.resolve_colab_account("kaelina")
                p_c = colab_mcp.resolve_colab_account("catclever")
                self.assertEqual(p_k.rclone_remote, "gdrive_kaelina")
                self.assertEqual(p_c.rclone_remote, "gdrive_catclever")
                self.assertEqual(
                    colab_mcp.get_rclone_config_path("pve_bridge"),
                    "/root/.config/rclone/rclone.conf",
                )
                self.assertEqual(
                    colab_mcp.get_rclone_config_path("local"),
                    os.path.expanduser("~/.config/rclone/rclone.conf"),
                )

            with mock.patch.dict(
                os.environ,
                {"COLAB_RCLONE_CONFIG": "~/custom_rclone/rclone.conf"},
            ):
                self.assertEqual(
                    colab_mcp.get_rclone_config_path("pve_bridge"),
                    "~/custom_rclone/rclone.conf",
                )
                self.assertEqual(
                    colab_mcp.get_rclone_config_path("local"),
                    os.path.expanduser("~/custom_rclone/rclone.conf"),
                )

            missing_cfg = str(Path(tmpdir) / "absent.json")
            with mock.patch.dict(
                os.environ,
                {"COLAB_ACCOUNTS_CONFIG": missing_cfg, "COLAB_ACCOUNT": ""},
            ):
                fb = colab_mcp.resolve_colab_account()
                self.assertEqual(fb.rclone_remote, "gdrive_default")

    def test_dynamic_fresh_reload_without_module_restart(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg_path = _write_accounts_json(
                Path(tmpdir) / "accounts.json", _sample_accounts_dict(default_account="kaelina")
            )
            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "pve_bridge",
            }
            with mock.patch.dict(os.environ, env_patch):
                p1 = colab_mcp.resolve_colab_account()
                self.assertEqual(p1.name, "kaelina")
                self.assertFalse(p1.is_legacy_home)
                self.assertTrue(p1.is_default)

                # Mutate accounts.json on disk; next call MUST immediately see catclever.
                _write_accounts_json(cfg_path, _sample_accounts_dict(default_account="catclever"))
                p2 = colab_mcp.resolve_colab_account()
                self.assertEqual(p2.name, "catclever")
                self.assertTrue(p2.is_legacy_home)
                self.assertTrue(p2.is_default)

    def test_resolution_priority_and_case_insensitive_lookup(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg_path = _write_accounts_json(
                Path(tmpdir) / "accounts.json", _sample_accounts_dict(default_account="kaelina")
            )
            base_env = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_EXEC_MODE": "pve_bridge",
            }

            # 1. Config default when env & explicit empty
            with mock.patch.dict(os.environ, {**base_env, "COLAB_ACCOUNT": ""}):
                self.assertEqual(colab_mcp.resolve_colab_account().name, "kaelina")
                self.assertEqual(colab_mcp.resolve_colab_account("default").name, "kaelina")

            # 2. Env overrides config default; explicit overrides env
            with mock.patch.dict(os.environ, {**base_env, "COLAB_ACCOUNT": "catclever"}):
                self.assertEqual(colab_mcp.resolve_colab_account().name, "catclever")
                self.assertEqual(colab_mcp.resolve_colab_account("default").name, "catclever")
                self.assertEqual(colab_mcp.resolve_colab_account("KAELINA").name, "kaelina")
                self.assertEqual(
                    colab_mcp.resolve_colab_account("KAELINA1029@GMAIL.COM").name, "kaelina"
                )
                self.assertEqual(
                    colab_mcp.resolve_colab_account("saint.archangel.satan@gmail.com").name,
                    "catclever",
                )

            # 3. Missing config fallback when no explicit/env account
            missing_cfg = str(Path(tmpdir) / "absent.json")
            with mock.patch.dict(
                os.environ,
                {
                    "COLAB_ACCOUNTS_CONFIG": missing_cfg,
                    "COLAB_ACCOUNT": "",
                    "COLAB_EXEC_MODE": "pve_bridge",
                },
            ):
                fb = colab_mcp.resolve_colab_account()
                self.assertEqual(fb.name, "default")
                self.assertEqual(fb.pve_home, "/root")
                self.assertEqual(fb.local_home, "~")
                self.assertTrue(fb.is_legacy_home)

                with self.assertRaises(ValueError):
                    colab_mcp.resolve_colab_account("kaelina")

    def test_unknown_explicit_account_fails_fast_without_execution(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg_path = _write_accounts_json(
                Path(tmpdir) / "accounts.json", _sample_accounts_dict(default_account="kaelina")
            )
            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "pve_bridge",
            }
            with mock.patch.dict(os.environ, env_patch):
                with self.assertRaises(ValueError) as ctx:
                    colab_mcp.resolve_colab_account("nonexistent_acct")
                err_msg = str(ctx.exception)
                self.assertIn("kaelina", err_msg)
                self.assertIn("kaelina1029@gmail.com", err_msg)
                self.assertIn("catclever", err_msg)
                self.assertIn("saint.archangel.satan@gmail.com", err_msg)

                # Tool call must return clear error and NEVER call SSH or rsync
                with mock.patch.object(colab_mcp, "_run_ssh") as ssh_mock, mock.patch.object(
                    colab_mcp, "_rsync_to_pve"
                ) as rsync_mock:
                    out1 = colab_mcp.colab_sessions(colab_account="nonexistent_acct")
                    out2 = colab_mcp.colab_upload(
                        "/tmp/a.py", "/content/a.py", colab_account="nonexistent_acct"
                    )
                self.assertIn("exit_code: 2", out1)
                self.assertIn("[ERROR]", out1)
                self.assertIn("kaelina", out1)
                self.assertIn("exit_code: 2", out2)
                self.assertIn("[ERROR]", out2)
                ssh_mock.assert_not_called()
                rsync_mock.assert_not_called()


class TestMultiAccountExecutionIsolation(unittest.TestCase):
    def test_all_16_track1_tools_accept_colab_account(self) -> None:
        track1_tools = [
            colab_mcp.colab_sessions,
            colab_mcp.colab_usage,
            colab_mcp.colab_status,
            colab_mcp.colab_new,
            colab_mcp.colab_stop,
            colab_mcp.colab_restart_kernel,
            colab_mcp.colab_exec,
            colab_mcp.colab_run,
            colab_mcp.colab_install,
            colab_mcp.colab_upload,
            colab_mcp.colab_download,
            colab_mcp.colab_ls,
            colab_mcp.colab_rm,
            colab_mcp.colab_url,
            colab_mcp.colab_log,
            colab_mcp.colab_drivemount,
        ]
        for fn in track1_tools:
            sig = inspect.signature(fn)
            self.assertIn(
                "colab_account",
                sig.parameters,
                f"{fn.__name__} missing colab_account parameter",
            )
            self.assertEqual(sig.parameters["colab_account"].default, "")

    def test_pve_bridge_isolated_vs_legacy_profile(self) -> None:
        ssh_calls: list[tuple[str, object]] = []

        def fake_ssh(remote_cmd: str, *, stdin_text=None, timeout_sec: int = 120, retries: int = 1):
            ssh_calls.append((remote_cmd, stdin_text))
            return _cp(0, "ok\n", "")

        with tempfile.TemporaryDirectory() as tmpdir:
            cfg_path = _write_accounts_json(
                Path(tmpdir) / "accounts.json", _sample_accounts_dict(default_account="kaelina")
            )
            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "pve_bridge",
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "_run_ssh", side_effect=fake_ssh
            ):
                colab_mcp.colab_sessions()  # default -> kaelina (isolated)
                colab_mcp.colab_sessions(colab_account="catclever")  # legacy /root
                colab_mcp.colab_exec(session="s1", code="print(42)", colab_account="kaelina")

        kaelina_cmd, kaelina_stdin = ssh_calls[0]
        self.assertIsNone(kaelina_stdin)
        self.assertIn("HOME=/root/.colab_profiles/kaelina", kaelina_cmd)
        self.assertIn("XDG_CONFIG_HOME=/root/.colab_profiles/kaelina/.config", kaelina_cmd)
        self.assertIn("XDG_DATA_HOME=/root/.colab_profiles/kaelina/.local/share", kaelina_cmd)
        self.assertIn("keyringrc.cfg", kaelina_cmd)
        self.assertIn("PlaintextKeyring", kaelina_cmd)
        self.assertIn("chmod 600", kaelina_cmd)
        self.assertTrue(kaelina_cmd.endswith("colab sessions < /dev/null"))

        catclever_cmd, catclever_stdin = ssh_calls[1]
        self.assertIsNone(catclever_stdin)
        self.assertNotIn("HOME=", catclever_cmd)
        self.assertNotIn("XDG_CONFIG_HOME=", catclever_cmd)
        self.assertNotIn("XDG_DATA_HOME=", catclever_cmd)
        self.assertTrue(catclever_cmd.endswith("colab sessions < /dev/null"))

        # Inline code exec MUST pass stdin_text and NOT append < /dev/null
        exec_cmd, exec_stdin = ssh_calls[2]
        self.assertEqual(exec_stdin, "print(42)")
        self.assertIn("HOME=/root/.colab_profiles/kaelina", exec_cmd)
        self.assertNotIn("< /dev/null", exec_cmd)

    def test_local_mode_isolated_vs_legacy_profile(self) -> None:
        captured: list[tuple[list[str], dict]] = []

        def fake_run(cmd, **kwargs):
            captured.append((cmd, kwargs))
            return _cp(0, "ok\n", "")

        with tempfile.TemporaryDirectory() as tmpdir:
            iso_home = Path(tmpdir) / "kaelina_profile"
            cfg_path = _write_accounts_json(
                Path(tmpdir) / "accounts.json",
                _sample_accounts_dict(
                    default_account="kaelina",
                    kaelina_local_home=str(iso_home),
                    catclever_local_home="~",
                ),
            )
            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "local",
            }
            orig_home = os.environ.get("HOME", "")
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "resolve_colab_bin", return_value="/usr/local/bin/colab"
            ), mock.patch.object(colab_mcp.sys, "platform", "linux"), mock.patch.object(
                colab_mcp.subprocess, "run", side_effect=fake_run
            ):
                colab_mcp.colab_usage(colab_account="kaelina")
                colab_mcp.colab_usage(colab_account="catclever")

            self.assertTrue((iso_home / ".config" / "colab-cli").is_dir())
            kr_rc = iso_home / ".config" / "python_keyring" / "keyringrc.cfg"
            self.assertTrue(kr_rc.is_file())
            self.assertIn("PlaintextKeyring", kr_rc.read_text(encoding="utf-8"))
            self.assertEqual(stat.S_IMODE(kr_rc.stat().st_mode), 0o600)

        iso_kwargs = captured[0][1]
        self.assertEqual(iso_kwargs["stdin"], subprocess.DEVNULL)
        self.assertEqual(iso_kwargs["env"]["HOME"], str(iso_home))
        self.assertEqual(iso_kwargs["env"]["XDG_CONFIG_HOME"], str(iso_home / ".config"))
        self.assertEqual(
            iso_kwargs["env"]["XDG_DATA_HOME"], str(iso_home / ".local" / "share")
        )
        self.assertEqual(iso_kwargs["env"]["OAUTHLIB_RELAX_TOKEN_SCOPE"], "1")

        legacy_kwargs = captured[1][1]
        self.assertEqual(legacy_kwargs["stdin"], subprocess.DEVNULL)
        self.assertEqual(legacy_kwargs["env"].get("HOME", ""), orig_home)

    def test_unauthenticated_oauth_prompt_appends_auth_required_hint(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg_path = _write_accounts_json(
                Path(tmpdir) / "accounts.json", _sample_accounts_dict(default_account="kaelina")
            )
            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "pve_bridge",
            }
            oauth_prompt_cp = _cp(
                1,
                "Please visit https://accounts.google.com/o/oauth2/auth\nEnter the authorization code: ",
                "EOFError: EOF when reading a line",
            )
            oauth_eof_cp = _cp(
                1,
                "Open https://accounts.google.com/o/oauth2/v2/auth?client_id=123",
                "EOFError: EOF",
            )
            with mock.patch.dict(os.environ, env_patch):
                with mock.patch.object(colab_mcp, "_run_ssh", return_value=oauth_prompt_cp):
                    out1 = colab_mcp.colab_usage(colab_account="kaelina")
                with mock.patch.object(colab_mcp, "_run_ssh", return_value=oauth_eof_cp):
                    out2 = colab_mcp.colab_usage(colab_account="kaelina")

        for out in (out1, out2):
            self.assertIn("[AUTH_REQUIRED]", out)
            self.assertIn("kaelina", out)
            self.assertIn("kaelina1029@gmail.com", out)
            self.assertIn("ssh Antigravity -t 'colab-as kaelina usage'", out)


class TestColabAccountsTool(unittest.TestCase):
    def test_colab_accounts_metadata_and_malformed_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg_path = _write_accounts_json(
                Path(tmpdir) / "accounts.json", _sample_accounts_dict(default_account="kaelina")
            )
            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "pve_bridge",
            }
            with mock.patch.dict(os.environ, env_patch):
                data = json.loads(colab_mcp.colab_accounts(probe_live=False))

            self.assertEqual(data["status"], "ok")
            self.assertTrue(data["config_exists"])
            self.assertEqual(data["default_account"], "kaelina")
            self.assertEqual(data["config_default_account"], "kaelina")
            self.assertEqual(data["env_override"], "")
            self.assertEqual(data["exec_mode"], "pve_bridge")
            self.assertEqual(data["rclone_config_path"], "/root/.config/rclone/rclone.conf")
            by_name = {a["name"]: a for a in data["accounts"]}
            self.assertTrue(by_name["kaelina"]["is_default"])
            self.assertFalse(by_name["kaelina"]["is_legacy_home"])
            self.assertEqual(by_name["kaelina"]["rclone_remote"], "gdrive_kaelina")
            self.assertEqual(by_name["kaelina"]["rclone_login_cmd"], "colab-gdrive-auth kaelina")
            self.assertEqual(
                by_name["kaelina"]["login_cmd"],
                "ssh Antigravity -t 'colab-as kaelina usage'",
            )
            self.assertFalse(by_name["catclever"]["is_default"])
            self.assertTrue(by_name["catclever"]["is_legacy_home"])
            self.assertEqual(by_name["catclever"]["rclone_remote"], "gdrive_catclever")
            self.assertEqual(
                by_name["catclever"]["rclone_login_cmd"], "colab-gdrive-auth catclever"
            )

            # Malformed JSON returns structured error without crashing
            cfg_path.write_text("{bad json", encoding="utf-8")
            with mock.patch.dict(os.environ, env_patch):
                err = json.loads(colab_mcp.colab_accounts(probe_live=False))
            self.assertEqual(err["status"], "error")
            self.assertIn("Malformed JSON", err["error"])

    def test_colab_accounts_probe_live_pve_bridge_batched_ssh(self) -> None:
        ssh_cmds: list[str] = []
        mocked_probe = {
            "kaelina": {
                "authenticated": False,
                "needs_login": True,
                "live_email": "",
                "usage_summary": "",
                "sessions_summary": "",
                "probe_error": "",
            },
            "catclever": {
                "authenticated": True,
                "needs_login": False,
                "live_email": "saint.archangel.satan@gmail.com",
                "usage_summary": "Balance: 412.5 compute units",
                "sessions_summary": "a100-train (A100, RUNNING)",
                "probe_error": "",
            },
        }

        def fake_ssh(remote_cmd: str, *, stdin_text=None, timeout_sec: int = 120, retries: int = 1):
            ssh_cmds.append(remote_cmd)
            return _cp(0, json.dumps(mocked_probe), "")

        with tempfile.TemporaryDirectory() as tmpdir:
            cfg_path = _write_accounts_json(
                Path(tmpdir) / "accounts.json", _sample_accounts_dict(default_account="kaelina")
            )
            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "pve_bridge",
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "_run_ssh", side_effect=fake_ssh
            ):
                res = json.loads(colab_mcp.colab_accounts(probe_live=True))

        # Must execute ONE batched SSH python3 -c call
        self.assertEqual(len(ssh_cmds), 1)
        self.assertTrue(ssh_cmds[0].startswith("python3 -c "))
        self.assertIn("keyring_pass.cfg", ssh_cmds[0])
        self.assertIn("stdin=subprocess.DEVNULL", ssh_cmds[0])

        by_name = {a["name"]: a for a in res["accounts"]}
        self.assertFalse(by_name["kaelina"]["authenticated"])
        self.assertTrue(by_name["kaelina"]["needs_login"])
        self.assertTrue(by_name["catclever"]["authenticated"])
        self.assertFalse(by_name["catclever"]["needs_login"])
        self.assertEqual(
            by_name["catclever"]["live_email"], "saint.archangel.satan@gmail.com"
        )
        self.assertIn("412.5", by_name["catclever"]["usage_summary"])

    def test_colab_accounts_probe_live_local_skips_unauthenticated_without_running_colab(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            kaelina_home = Path(tmpdir) / "kaelina"
            catclever_home = Path(tmpdir) / "catclever"
            # Only catclever has a keyring_pass.cfg token (real PlaintextKeyring escaped format);
            # kaelina is unauthenticated.
            kr_file = catclever_home / ".local" / "share" / "python_keyring" / "keyring_pass.cfg"
            kr_file.parent.mkdir(parents=True)
            kr_file.write_text("[google_2Dcolab_2Dcli]\noauth_5ftoken = abc123\n", encoding="utf-8")

            cfg_path = _write_accounts_json(
                Path(tmpdir) / "accounts.json",
                _sample_accounts_dict(
                    default_account="kaelina",
                    kaelina_local_home=str(kaelina_home),
                    catclever_local_home=str(catclever_home),
                ),
            )
            called_cmds: list[tuple[list[str], str]] = []

            def fake_run(cmd, **kwargs):
                called_cmds.append((cmd, kwargs["env"]["HOME"]))
                self.assertEqual(kwargs["stdin"], subprocess.DEVNULL)
                sub = cmd[1]
                if sub == "whoami":
                    return _cp(0, "Email: saint.archangel.satan@gmail.com\nTier: Pro+\n", "")
                if sub == "sessions":
                    return _cp(0, "sess-a100  A100  IDLE\n", "")
                if sub == "usage":
                    return _cp(0, "Compute units: 390.0\n", "")
                return _cp(0, "", "")

            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "local",
                "COLAB_RCLONE_CONFIG": str(Path(tmpdir) / "no_rclone.conf"),
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp.sys, "platform", "linux"
            ), mock.patch.object(
                colab_mcp, "resolve_colab_bin", return_value="/usr/local/bin/colab"
            ), mock.patch.object(colab_mcp.subprocess, "run", side_effect=fake_run):
                res = json.loads(colab_mcp.colab_accounts(probe_live=True))

        by_name = {a["name"]: a for a in res["accounts"]}
        self.assertFalse(by_name["kaelina"]["authenticated"])
        self.assertTrue(by_name["kaelina"]["needs_login"])
        # kaelina MUST NOT have triggered any colab subprocess call
        self.assertTrue(all(h != str(kaelina_home) for _, h in called_cmds))
        self.assertEqual(len(called_cmds), 3)
        self.assertTrue(by_name["catclever"]["authenticated"])
        self.assertFalse(by_name["catclever"]["needs_login"])
        self.assertEqual(
            by_name["catclever"]["live_email"], "saint.archangel.satan@gmail.com"
        )
        self.assertIn("390.0", by_name["catclever"]["usage_summary"])

    def test_colab_accounts_probe_live_local_macos_auth_prompt_no_hang(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            kaelina_home = Path(tmpdir) / "kaelina"
            cfg_path = _write_accounts_json(
                Path(tmpdir) / "accounts.json",
                _sample_accounts_dict(
                    default_account="kaelina",
                    kaelina_local_home=str(kaelina_home),
                    catclever_local_home="~",
                ),
            )
            seen_subs: list[str] = []

            def fake_run(cmd, **kwargs):
                seen_subs.append(cmd[1])
                self.assertEqual(kwargs["stdin"], subprocess.DEVNULL)
                return _cp(
                    1,
                    "Visit https://accounts.google.com/o/oauth2/auth\nEnter the authorization code: ",
                    "EOFError",
                )

            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "local",
                "COLAB_RCLONE_CONFIG": str(Path(tmpdir) / "no_rclone.conf"),
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp.sys, "platform", "darwin"
            ), mock.patch.object(
                colab_mcp, "resolve_colab_bin", return_value="/usr/local/bin/colab"
            ), mock.patch.object(colab_mcp.subprocess, "run", side_effect=fake_run):
                res = json.loads(colab_mcp.colab_accounts(probe_live=True))

        # Only whoami should have been attempted (short-circuits on auth prompt)
        self.assertEqual(seen_subs, ["whoami", "whoami"])
        for entry in res["accounts"]:
            self.assertFalse(entry["authenticated"])
            self.assertTrue(entry["needs_login"])

    def test_colab_accounts_probe_live_pve_rclone_without_token_leak(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            rc_conf = tmp / "rclone.conf"
            rc_conf.write_text(
                "[gdrive_kaelina]\n"
                "type = drive\n"
                "scope = drive\n"
                "client_secret = TOP_SECRET_CLIENT_SECRET_ABC\n"
                'token = {"access_token":"TOP_SECRET_OAUTH_TOKEN_XYZ","refresh_token":"REF_123"}\n\n'
                "[gdrive_catclever]\n"
                "type = drive\n"
                'token = {"access_token":"TOP_SECRET_CAT_TOKEN","refresh_token":"REF_CAT"}\n',
                encoding="utf-8",
            )
            fake_bin_dir = tmp / "bin"
            fake_bin_dir.mkdir()
            fake_rclone = fake_bin_dir / "rclone"
            fake_rclone.write_text(
                "#!/usr/bin/env python3\n"
                "import json, sys\n"
                "args = sys.argv[1:]\n"
                "if 'about' in args:\n"
                "    idx = args.index('about') + 1\n"
                "    rem = args[idx]\n"
                "    if rem == 'gdrive_kaelina:':\n"
                "        print(json.dumps({'total': 30 * (1024**4), 'used': int(544.3 * 1024)}))\n"
                "        sys.exit(0)\n"
                "    print('about unsupported', file=sys.stderr)\n"
                "    sys.exit(1)\n"
                "if 'lsd' in args:\n"
                "    print('          -1 2026-12-01 00:00:00        -1 Datasets')\n"
                "    sys.exit(0)\n"
                "sys.exit(1)\n",
                encoding="utf-8",
            )
            os.chmod(fake_rclone, 0o755)

            cfg_path = _write_accounts_json(
                tmp / "accounts.json",
                _sample_accounts_dict(
                    default_account="kaelina",
                    kaelina_local_home=str(tmp / "kaelina_home"),
                    catclever_local_home=str(tmp / "catclever_home"),
                ),
            )
            captured_cmds: list[str] = []

            def exec_batched_ssh(
                remote_cmd: str, *, stdin_text=None, timeout_sec: int = 120, retries: int = 1
            ):
                captured_cmds.append(remote_cmd)
                sub_env = os.environ.copy()
                sub_env["PATH"] = f"{fake_bin_dir}:{sub_env.get('PATH', '')}"
                return subprocess.run(
                    ["bash", "-c", remote_cmd],
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    text=True,
                    env=sub_env,
                    timeout=30,
                )

            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "pve_bridge",
                "COLAB_RCLONE_CONFIG": str(rc_conf),
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "_run_ssh", side_effect=exec_batched_ssh
            ):
                raw_out = colab_mcp.colab_accounts(probe_live=True)

        self.assertEqual(len(captured_cmds), 1)
        self.assertNotIn("TOP_SECRET_OAUTH_TOKEN_XYZ", raw_out)
        self.assertNotIn("TOP_SECRET_CLIENT_SECRET_ABC", raw_out)
        self.assertNotIn("TOP_SECRET_CAT_TOKEN", raw_out)
        res = json.loads(raw_out)
        self.assertEqual(res["rclone_config_path"], str(rc_conf))
        by_name = {a["name"]: a for a in res["accounts"]}
        self.assertTrue(by_name["kaelina"]["rclone_installed"])
        self.assertTrue(by_name["kaelina"]["rclone_configured"])
        self.assertTrue(by_name["kaelina"]["rclone_authenticated"])
        self.assertEqual(
            by_name["kaelina"]["rclone_quota_summary"], "30.00 TB total, 544.3 KB used"
        )
        self.assertEqual(by_name["kaelina"]["rclone_error"], "")
        self.assertTrue(by_name["catclever"]["rclone_authenticated"])
        self.assertEqual(by_name["catclever"]["rclone_quota_summary"], "verified via lsd")

    def test_colab_accounts_probe_live_local_rclone_status(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            rc_conf = tmp / "rclone.conf"
            rc_conf.write_text(
                "[gdrive_kaelina]\n"
                "type = drive\n"
                'token = {"access_token":"LOCAL_SECRET_TOK"}\n',
                encoding="utf-8",
            )
            cfg_path = _write_accounts_json(
                tmp / "accounts.json",
                _sample_accounts_dict(
                    default_account="kaelina",
                    kaelina_local_home=str(tmp / "kaelina_home"),
                    catclever_local_home=str(tmp / "catclever_home"),
                ),
            )

            def fake_run(cmd, **kwargs):
                self.assertEqual(kwargs.get("stdin"), subprocess.DEVNULL)
                if os.path.basename(cmd[0]) == "rclone":
                    if "about" in cmd:
                        return _cp(
                            0,
                            json.dumps(
                                {"total": 2 * (1024**4), "used": 100 * (1024**2)}
                            ),
                            "",
                        )
                    return _cp(1, "", "lsd fail")
                return _cp(1, "Enter the authorization code: ", "EOF")

            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "local",
                "COLAB_RCLONE_CONFIG": str(rc_conf),
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp.sys, "platform", "darwin"
            ), mock.patch.object(
                colab_mcp, "resolve_colab_bin", return_value="/usr/local/bin/colab"
            ), mock.patch.object(
                colab_mcp, "_resolve_local_rclone_bin", return_value="/opt/homebrew/bin/rclone"
            ), mock.patch.object(colab_mcp.subprocess, "run", side_effect=fake_run):
                raw_out = colab_mcp.colab_accounts(probe_live=True)

        self.assertNotIn("LOCAL_SECRET_TOK", raw_out)
        res = json.loads(raw_out)
        by_name = {a["name"]: a for a in res["accounts"]}
        self.assertTrue(by_name["kaelina"]["rclone_installed"])
        self.assertTrue(by_name["kaelina"]["rclone_configured"])
        self.assertTrue(by_name["kaelina"]["rclone_authenticated"])
        self.assertEqual(
            by_name["kaelina"]["rclone_quota_summary"], "2.00 TB total, 100.0 MB used"
        )
        self.assertFalse(by_name["catclever"]["rclone_configured"])
        self.assertFalse(by_name["catclever"]["rclone_authenticated"])


class TestTrack2DispatchAndLifecycle(unittest.TestCase):
    def _extract_bundle_from_ssh_calls(self, ssh_cmds: list[str]) -> dict:
        for cmd in ssh_cmds:
            m = re.search(r"base64\.b64decode\((?:'\"'\"'|')([A-Za-z0-9+/=]+)", cmd)
            if m:
                return json.loads(base64.b64decode(m.group(1)).decode("utf-8"))
        raise AssertionError("No bundle write SSH command captured")

    def test_dispatch_rsync_fallback_and_run_sh_invariants(self) -> None:
        ssh_cmds: list[str] = []
        rsync_calls: list[dict] = []

        with tempfile.TemporaryDirectory() as tmpdir:
            cfg_path = _write_accounts_json(
                Path(tmpdir) / "accounts.json", _sample_accounts_dict(default_account="kaelina")
            )
            proj = Path(tmpdir) / "my_ml_proj"
            proj.mkdir()
            (proj / "train.py").write_text("print('train')\n", encoding="utf-8")
            ckpt = proj / "weights" / "model.safetensors"
            ckpt.parent.mkdir()
            ckpt.write_text("dummy", encoding="utf-8")

            def fake_ssh(remote_cmd: str, *, stdin_text=None, timeout_sec: int = 120, retries: int = 1):
                ssh_cmds.append(remote_cmd)
                if remote_cmd.startswith("test -d "):
                    return _cp(1)  # /root/Projects/my_ml_proj does not exist
                if "agy " in remote_cmd and " models" in remote_cmd:
                    return _cp(0, "gemini-4-hydrogen-high\ngemini-3.8-flash-high\n", "")
                return _cp(0, "ok", "")

            def fake_rsync_to(
                local_path: str,
                remote_dest: str,
                *,
                excludes=None,
                is_dir: bool = False,
                timeout_sec: int = 300,
            ):
                rsync_calls.append(
                    {
                        "local_path": local_path,
                        "remote_dest": remote_dest,
                        "excludes": excludes,
                        "is_dir": is_dir,
                    }
                )
                return _cp(0)

            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "_detect_mutagen_beta_path", return_value=""
            ), mock.patch.object(colab_mcp, "_run_ssh", side_effect=fake_ssh), mock.patch.object(
                colab_mcp, "_rsync_to_pve", side_effect=fake_rsync_to
            ):
                resp = json.loads(
                    colab_mcp.colab_pve_dispatch(
                        prompt="Run training on A100",
                        task_id="exp_01",
                        local_project_dir=str(proj),
                        local_resources=["train.py", "weights/model.safetensors"],
                        sync_mode="auto",
                        tier="dev",
                        account="acct_b",
                        colab_account="kaelina",
                        artifact_pull_dir=str(proj / "pulled"),
                    )
                )

        self.assertEqual(resp["status"], "dispatched")
        self.assertEqual(resp["sync_mode"], "rsync")
        self.assertEqual(resp["model"], "gemini-4-hydrogen-high")
        self.assertEqual(resp["account"], "acct_b")
        self.assertEqual(resp["colab_account"], "kaelina")
        self.assertEqual(resp["colab_account_email"], "kaelina1029@gmail.com")
        self.assertEqual(len(rsync_calls), 2)
        # Explicit single-file weight MUST bypass weight excludes (excludes=None)
        self.assertIsNone(rsync_calls[1]["excludes"])
        self.assertTrue(rsync_calls[1]["remote_dest"].endswith("/weights/model.safetensors"))

        bundle = self._extract_bundle_from_ssh_calls(ssh_cmds)
        meta = json.loads(bundle["meta_json"])
        self.assertEqual(meta["account"], "acct_b")
        self.assertEqual(meta["colab_account"], "kaelina")
        self.assertEqual(meta["colab_account_email"], "kaelina1029@gmail.com")

        prompt_text = bundle["prompt_text"]
        self.assertIn("/usr/local/bin/colab-as kaelina", prompt_text)
        self.assertIn("kaelina1029@gmail.com", prompt_text)
        self.assertIn("gdrive_kaelina", prompt_text)
        self.assertIn("/root/.config/rclone/rclone.conf", prompt_text)
        self.assertIn("rclone copy", prompt_text)
        self.assertIn("rclone size", prompt_text)
        self.assertIn("NEVER use `google.colab.drive.mount` or `colab drivemount`", prompt_text)
        self.assertIn("NEVER embed `rclone.conf` secrets/tokens inside `colab exec`", prompt_text)

        run_sh = bundle["run_sh_text"]
        self.assertNotIn("--remote-control", run_sh)
        self.assertNotIn("--effort", run_sh)
        self.assertIn("[ -f /etc/profile ] && source /etc/profile", run_sh)
        self.assertIn("[ -f /root/.bashrc ] && source /root/.bashrc", run_sh)
        self.assertIn("[ -f /etc/environment ] && export", run_sh)
        self.assertLess(run_sh.index("/etc/environment"), run_sh.index("unset GEMINI_API_KEY"))
        self.assertIn("unset GEMINI_API_KEY", run_sh)
        self.assertIn("env -u GEMINI_API_KEY agy --dangerously-skip-permissions", run_sh)
        self.assertIn("export COLAB_EXEC_MODE=local", run_sh)
        self.assertIn("export COLAB_ACCOUNT=kaelina", run_sh)
        # CRITICAL Track 2 invariant: NEVER override HOME or XDG_* in run.sh
        self.assertNotIn("export HOME=", run_sh)
        self.assertNotIn("XDG_CONFIG_HOME=", run_sh)
        self.assertNotIn("XDG_DATA_HOME=", run_sh)
        self.assertIn("flock -w 120 /tmp/agy_account_switch.lock", run_sh)
        self.assertIn("/usr/local/bin/agy-account switch acct_b", run_sh)
        expected_settings = (
            '\'{"modelProvider":"","trustedWorkspaces":["'
            + resp["pve_workdir"]
            + '"]}\''
        )
        self.assertIn(f"--settings {expected_settings}", run_sh)

        launch_cmds = [c for c in ssh_cmds if c.startswith("antiverse-run ")]
        self.assertEqual(len(launch_cmds), 1)
        self.assertIn("--signal-file /tmp/colab_exp_01.signal", launch_cmds[0])
        self.assertNotIn("--remote-control", launch_cmds[0])

    def test_dispatch_invalid_colab_account_fails_fast(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg_path = _write_accounts_json(
                Path(tmpdir) / "accounts.json", _sample_accounts_dict(default_account="kaelina")
            )
            with mock.patch.dict(
                os.environ, {"COLAB_ACCOUNTS_CONFIG": str(cfg_path), "COLAB_ACCOUNT": ""}
            ), mock.patch.object(colab_mcp, "_run_ssh") as ssh_mock, mock.patch.object(
                colab_mcp, "_rsync_to_pve"
            ) as rsync_mock:
                err = json.loads(
                    colab_mcp.colab_pve_dispatch(
                        prompt="Run training",
                        task_id="bad_acct",
                        colab_account="typo_account",
                    )
                )
        self.assertEqual(err["status"], "error")
        self.assertIn("typo_account", err["error"])
        self.assertIn("kaelina", err["error"])
        ssh_mock.assert_not_called()
        rsync_mock.assert_not_called()

    def test_dispatch_mutagen_mode_and_error_when_missing(self) -> None:
        ssh_cmds: list[str] = []
        rsync_calls: list[dict] = []

        with tempfile.TemporaryDirectory() as tmpdir:
            missing_cfg = str(Path(tmpdir) / "no_accounts.json")
            proj = Path(tmpdir) / "projA"
            proj.mkdir()
            ext_file = Path(tmpdir) / "secret.pt"
            ext_file.write_text("pt", encoding="utf-8")

            mutagen_out = (
                "--------------------------------------------------------------------------------\n"
                "Name: projA\n"
                "Alpha:\n"
                f"    URL: {proj}\n"
                "Beta:\n"
                "    URL: Antigravity:/root/Projects/projA\n"
                "Status: Watching for changes\n"
            )

            env_patch = {"COLAB_ACCOUNTS_CONFIG": missing_cfg, "COLAB_ACCOUNT": ""}
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp.shutil, "which", return_value="/usr/local/bin/mutagen"
            ), mock.patch.object(
                colab_mcp.subprocess, "run", return_value=_cp(0, mutagen_out, "")
            ), mock.patch.object(
                colab_mcp,
                "_run_ssh",
                side_effect=lambda cmd, **kw: (
                    ssh_cmds.append(cmd) or _cp(0, "gemini-3.8-flash-medium\n", "")
                ),
            ), mock.patch.object(
                colab_mcp,
                "_rsync_to_pve",
                side_effect=lambda lp, rd, **kw: (
                    rsync_calls.append({"lp": lp, "rd": rd, "excludes": kw.get("excludes")})
                    or _cp(0)
                ),
            ):
                res = json.loads(
                    colab_mcp.colab_pve_dispatch(
                        prompt="Check status",
                        task_id="mut_01",
                        local_project_dir=str(proj),
                        local_resources=[str(ext_file)],
                        sync_mode="mutagen",
                        tier="ops",
                    )
                )

            self.assertEqual(res["status"], "dispatched")
            self.assertEqual(res["sync_mode"], "mutagen")
            self.assertEqual(res["pve_workdir"], "/root/Projects/projA")
            self.assertEqual(len(rsync_calls), 1)
            self.assertEqual(
                rsync_calls[0]["rd"], "/root/Projects/projA/_colab_resources/secret.pt"
            )
            self.assertIsNone(rsync_calls[0]["excludes"])

            # Mutagen required but unavailable -> structured error
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "_detect_mutagen_beta_path", return_value=""
            ), mock.patch.object(colab_mcp, "_run_ssh", return_value=_cp(1)):
                err = json.loads(
                    colab_mcp.colab_pve_dispatch(
                        prompt="Do work",
                        project_name="missing_proj",
                        sync_mode="mutagen",
                    )
                )
        self.assertEqual(err["status"], "error")
        self.assertIn("sync_mode='mutagen'", err["error"])

    def test_model_resolution_never_passes_effort_for_suffixed_or_flash(self) -> None:
        self.assertTrue(colab_mcp._should_omit_effort("gemini-4-hydrogen-high"))
        self.assertTrue(colab_mcp._should_omit_effort("gemini-4-carbon-high"))
        self.assertTrue(colab_mcp._should_omit_effort("gemini-3.8-flash-medium"))
        self.assertTrue(colab_mcp._should_omit_effort("gemini-3.8-flash"))

        with mock.patch.object(
            colab_mcp,
            "_run_ssh",
            return_value=_cp(0, "gemini-4-argon-high\ngemini-3.8-flash-high\n", ""),
        ):
            chosen = colab_mcp._resolve_pve_model("pro")
        self.assertEqual(chosen, "gemini-4-argon-high")

    def test_status_strips_ansi_and_surfaces_colab_account(self) -> None:
        payload = {
            "status": "ok",
            "task_id": "t1",
            "signal": "DONE: trained ok",
            "session_name": "[p] colab-t1",
            "zellij_state": "EXITED",
            "pve_workdir": "/root/Projects/p",
            "artifact_dir": "/root/colab_staging/_tasks/t1/artifacts",
            "artifact_pull_dir": "",
            "artifacts": [{"path": "metrics.json", "size": 42, "mtime": 100}],
            "report": "# Summary\nAll good.",
            "log_tail": "\x1b[32mEpoch 1/1\x1b[0m\r\nDone\n",
            "meta": {"task_id": "t1", "colab_account": "kaelina"},
        }
        with mock.patch.object(
            colab_mcp, "_run_ssh", return_value=_cp(0, json.dumps(payload), "")
        ):
            res = json.loads(colab_mcp.colab_pve_status("t1"))

        self.assertEqual(res["state"], "DONE")
        self.assertEqual(res["log_tail"], "Epoch 1/1\nDone\n")
        self.assertEqual(res["colab_account"], "kaelina")

    def test_wait_sleep_resilience_reaper_autopull_and_colab_account(self) -> None:
        status_calls = 0
        ssh_cmds: list[str] = []

        def fake_status(task_id: str, tail_lines: int = 40):
            nonlocal status_calls
            status_calls += 1
            if status_calls == 1:
                raise subprocess.TimeoutExpired(cmd="ssh", timeout=10)
            if status_calls == 2:
                return {
                    "status": "ok",
                    "task_id": task_id,
                    "state": "IN_PROGRESS",
                    "session_name": "[p] colab-t2",
                    "artifact_pull_dir": "/tmp/local_pull",
                    "meta": {"colab_account": "kaelina"},
                }
            return {
                "status": "ok",
                "task_id": task_id,
                "state": "DONE",
                "session_name": "[p] colab-t2",
                "artifact_pull_dir": "/tmp/local_pull",
                "meta": {
                    "artifact_dir": "/root/colab_staging/_tasks/t2/artifacts",
                    "colab_account": "kaelina",
                },
            }

        with mock.patch.object(
            colab_mcp, "_fetch_pve_task_status_data", side_effect=fake_status
        ), mock.patch.object(colab_mcp.time, "sleep", return_value=None), mock.patch.object(
            colab_mcp, "_run_ssh", side_effect=lambda cmd, **kw: (ssh_cmds.append(cmd) or _cp(0))
        ), mock.patch.object(
            colab_mcp,
            "_pull_pve_artifacts",
            return_value={"status": "pulled", "file_count": 1, "files": []},
        ) as pull_mock:
            res = json.loads(colab_mcp.colab_pve_wait("t2", max_wait_sec=60, poll_interval_sec=1))

        self.assertEqual(res["status"], "completed")
        self.assertEqual(res["state"], "DONE")
        self.assertEqual(res["colab_account"], "kaelina")
        self.assertEqual(status_calls, 3)
        self.assertTrue(any("nohup bash -c" in c and "antiverse reap" in c for c in ssh_cmds))
        pull_mock.assert_called_once_with("t2", local_dest_dir="/tmp/local_pull")

    def test_send_checks_running_and_writes(self) -> None:
        ssh_cmds: list[str] = []
        with mock.patch.object(
            colab_mcp,
            "_fetch_pve_task_status_data",
            return_value={
                "status": "ok",
                "task_id": "t3",
                "zellij_state": "RUNNING",
                "session_name": "[p] colab-t3",
            },
        ), mock.patch.object(
            colab_mcp, "_run_ssh", side_effect=lambda cmd, **kw: (ssh_cmds.append(cmd) or _cp(0))
        ):
            res = json.loads(colab_mcp.colab_pve_send("t3", "continue"))

        self.assertEqual(res["status"], "sent")
        self.assertIn("action write-chars continue", ssh_cmds[0])
        self.assertIn("action write 13", ssh_cmds[0])

        with mock.patch.object(
            colab_mcp,
            "_fetch_pve_task_status_data",
            return_value={
                "status": "ok",
                "task_id": "t3",
                "zellij_state": "EXITED",
                "session_name": "[p] colab-t3",
            },
        ):
            err = json.loads(colab_mcp.colab_pve_send("t3", "continue"))
        self.assertEqual(err["status"], "error")

    def test_pull_traversal_guard_and_valid_pull(self) -> None:
        meta_status = {
            "status": "ok",
            "task_id": "t4",
            "meta": {
                "pve_workdir": "/root/Projects/p",
                "artifact_dir": "/root/colab_staging/_tasks/t4/artifacts",
                "artifact_pull_dir": "/tmp/dest_t4",
            },
        }
        with mock.patch.object(colab_mcp, "_fetch_pve_task_status_data", return_value=meta_status):
            bad1 = json.loads(
                colab_mcp.colab_pve_pull("t4", local_dest_dir="/tmp/d", remote_subpath="../etc/passwd")
            )
            bad2 = json.loads(
                colab_mcp.colab_pve_pull("t4", local_dest_dir="/tmp/d", remote_subpath="/etc/passwd")
            )
            bad3 = json.loads(
                colab_mcp.colab_pve_pull("t4", local_dest_dir="/tmp/d", remote_subpath="a/../../etc")
            )

        for b in (bad1, bad2, bad3):
            self.assertEqual(b["status"], "error")

        with tempfile.TemporaryDirectory() as tmpdir:

            def fake_rsync_from(
                remote_src: str, local_dest: str, *, is_dir: bool = False, timeout_sec: int = 300
            ):
                os.makedirs(local_dest, exist_ok=True)
                Path(local_dest, "out.csv").write_text("a,b\n1,2\n", encoding="utf-8")
                return _cp(0)

            with mock.patch.object(
                colab_mcp, "_fetch_pve_task_status_data", return_value=meta_status
            ), mock.patch.object(colab_mcp, "_rsync_from_pve", side_effect=fake_rsync_from):
                ok = json.loads(colab_mcp.colab_pve_pull("t4", local_dest_dir=tmpdir))

            self.assertEqual(ok["status"], "pulled")
            self.assertEqual(ok["file_count"], 1)
            self.assertTrue(ok["files"][0]["path"].endswith("out.csv"))

    def test_list_and_cancel_with_colab_account_propagation(self) -> None:
        list_ssh_cmds: list[str] = []
        list_json = json.dumps(
            {
                "status": "ok",
                "count": 1,
                "tasks": [{"task_id": "t5", "colab_account": "kaelina"}],
            }
        )
        with mock.patch.object(
            colab_mcp,
            "_run_ssh",
            side_effect=lambda cmd, **kw: (list_ssh_cmds.append(cmd) or _cp(0, list_json, "")),
        ):
            res_list = json.loads(colab_mcp.colab_pve_list(limit=10))
        self.assertEqual(res_list["count"], 1)
        self.assertEqual(res_list["tasks"][0]["colab_account"], "kaelina")
        self.assertIn("'colab_account'", list_ssh_cmds[0])

        with tempfile.TemporaryDirectory() as tmpdir:
            cfg_path = _write_accounts_json(
                Path(tmpdir) / "accounts.json", _sample_accounts_dict(default_account="kaelina")
            )
            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "pve_bridge",
            }

            # Case 1: cancel falls back to meta["colab_account"] ("kaelina" -> isolated env)
            ssh_cmds_1: list[str] = []
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp,
                "_fetch_pve_task_status_data",
                return_value={
                    "status": "ok",
                    "task_id": "t5",
                    "session_name": "[p] colab-t5",
                    "meta": {
                        "signal_file": "/tmp/colab_t5.signal",
                        "colab_account": "kaelina",
                    },
                },
            ), mock.patch.object(
                colab_mcp,
                "_run_ssh",
                side_effect=lambda cmd, **kw: (ssh_cmds_1.append(cmd) or _cp(0, "stopped", "")),
            ):
                res_cancel_1 = json.loads(
                    colab_mcp.colab_pve_cancel("t5", stop_colab_session="gpu_t5")
                )

            self.assertEqual(res_cancel_1["status"], "cancelled")
            self.assertEqual(res_cancel_1["colab_account"], "kaelina")
            self.assertTrue(
                any("FAILED: CANCELLED_BY_USER" in c and "antiverse reap" in c for c in ssh_cmds_1)
            )
            stop_cmds_1 = [c for c in ssh_cmds_1 if "colab stop -s gpu_t5" in c]
            self.assertEqual(len(stop_cmds_1), 1)
            self.assertIn("HOME=/root/.colab_profiles/kaelina", stop_cmds_1[0])
            self.assertIn("exit_code: 0", res_cancel_1["colab_stop_result"])

            # Case 2: explicit colab_account="catclever" overrides meta (legacy bare colab stop)
            ssh_cmds_2: list[str] = []
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp,
                "_fetch_pve_task_status_data",
                return_value={
                    "status": "ok",
                    "task_id": "t5",
                    "session_name": "[p] colab-t5",
                    "meta": {
                        "signal_file": "/tmp/colab_t5.signal",
                        "colab_account": "kaelina",
                    },
                },
            ), mock.patch.object(
                colab_mcp,
                "_run_ssh",
                side_effect=lambda cmd, **kw: (ssh_cmds_2.append(cmd) or _cp(0, "stopped", "")),
            ):
                res_cancel_2 = json.loads(
                    colab_mcp.colab_pve_cancel(
                        "t5", stop_colab_session="gpu_legacy", colab_account="catclever"
                    )
                )

            self.assertEqual(res_cancel_2["colab_account"], "catclever")
            stop_cmds_2 = [c for c in ssh_cmds_2 if "colab stop -s gpu_legacy" in c]
            self.assertEqual(len(stop_cmds_2), 1)
            self.assertNotIn("HOME=", stop_cmds_2[0])

    def test_self_test_27_tools(self) -> None:
        env = os.environ.copy()
        env["COLAB_EXEC_MODE"] = "pve_bridge"
        env["COLAB_ACCOUNTS_CONFIG"] = str(_ACCOUNTS_DRAFT_PATH)
        env["COLAB_RCLONE_CONFIG"] = "/root/.config/rclone/rclone.conf"
        env.pop("COLAB_ACCOUNT", None)
        proc = subprocess.run(
            [sys.executable, str(_MODULE_PATH), "--self-test"],
            capture_output=True,
            text=True,
            env=env,
            timeout=30,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["exec_mode"], "pve_bridge")
        self.assertEqual(data["tool_count"], 27)
        self.assertEqual(data["accounts_config_path"], str(_ACCOUNTS_DRAFT_PATH))
        self.assertTrue(data["accounts_config_exists"])
        self.assertEqual(data["default_account"], "kaelina")
        self.assertEqual(data["configured_accounts"], ["kaelina", "catclever"])
        self.assertEqual(data["rclone_config_path"], "/root/.config/rclone/rclone.conf")
        expected_tools = {
            "colab_accounts",
            "colab_sessions",
            "colab_usage",
            "colab_status",
            "colab_new",
            "colab_exec",
            "colab_run",
            "colab_install",
            "colab_drivemount",
            "colab_drive_setup",
            "colab_drive_sync",
            "colab_upload",
            "colab_download",
            "colab_ls",
            "colab_rm",
            "colab_url",
            "colab_log",
            "colab_restart_kernel",
            "colab_stop",
            "colab_pve_dispatch",
            "colab_pve_status",
            "colab_pve_wait",
            "colab_pve_send",
            "colab_pve_pull",
            "colab_pve_list",
            "colab_pve_cancel",
            "colab_pve_clean",
        }
        self.assertEqual(set(data["tools"]), expected_tools)

    def test_pve_clean_script_and_hygiene_rules(self) -> None:
        for pat in ("wandb", ".wandb", ".uv_cache", ".uv_python", ".mypy_cache", ".ruff_cache"):
            self.assertIn(pat, colab_mcp.DEFAULT_SYNC_EXCLUDES)

        prompt_txt = colab_mcp._build_worker_prompt(
            user_prompt="Run job",
            task_id="hyg_1",
            workdir="/root/colab_staging/proj/hyg_1/workspace",
            artifact_dir="/root/colab_staging/_tasks/hyg_1/artifacts",
            report_file="/root/colab_staging/_tasks/hyg_1/report.md",
            signal_file="/tmp/colab_hyg_1.signal",
            staged_manifest=[],
        )
        self.assertIn("PVE Directory Hygiene & Cleanup Rules", prompt_txt)

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            staging = tmp / "colab_staging"
            tasks = staging / "_tasks"
            direct = staging / "_direct"
            downloads = staging / "_downloads"
            mutagen_proj = tmp / "Projects" / "keep_me"
            mutagen_proj.mkdir(parents=True)
            (mutagen_proj / "main.py").write_text("print(1)", encoding="utf-8")

            # 1) Completed rsync task (old)
            t_done_ws = staging / "proj_a" / "done_1" / "workspace"
            t_done_ws.mkdir(parents=True)
            (t_done_ws / "train.py").write_bytes(b"x" * 100)
            t_done_dir = tasks / "done_1"
            t_done_dir.mkdir(parents=True)
            sig_done = tmp / "done_1.signal"
            sig_done.write_text("DONE: ok\n", encoding="utf-8")
            (t_done_dir / "meta.json").write_text(
                json.dumps(
                    {
                        "task_id": "done_1",
                        "sync_mode": "rsync",
                        "pve_workdir": str(t_done_ws),
                        "session_name": "[proj_a] colab-done_1",
                        "signal_file": str(sig_done),
                        "log_file": str(tmp / "done_1.log"),
                    }
                ),
                encoding="utf-8",
            )

            # 2) Completed mutagen task -> must NEVER delete mutagen_proj
            t_mut_dir = tasks / "mut_1"
            t_mut_dir.mkdir(parents=True)
            sig_mut = tmp / "mut_1.signal"
            sig_mut.write_text("DONE: ok\n", encoding="utf-8")
            (t_mut_dir / "meta.json").write_text(
                json.dumps(
                    {
                        "task_id": "mut_1",
                        "sync_mode": "mutagen",
                        "pve_workdir": str(mutagen_proj),
                        "session_name": "[keep_me] colab-mut_1",
                        "signal_file": str(sig_mut),
                    }
                ),
                encoding="utf-8",
            )

            # 3) Active IN_PROGRESS task -> must be skipped
            t_act_ws = staging / "proj_b" / "act_1" / "workspace"
            t_act_ws.mkdir(parents=True)
            (t_act_ws / "keep.py").write_text("ok", encoding="utf-8")
            t_act_dir = tasks / "act_1"
            t_act_dir.mkdir(parents=True)
            sig_act = tmp / "act_1.signal"
            sig_act.write_text("IN_PROGRESS: running\n", encoding="utf-8")
            (t_act_dir / "meta.json").write_text(
                json.dumps(
                    {
                        "task_id": "act_1",
                        "sync_mode": "rsync",
                        "pve_workdir": str(t_act_ws),
                        "session_name": "[proj_b] colab-act_1",
                        "signal_file": str(sig_act),
                    }
                ),
                encoding="utf-8",
            )

            # 4) Stale _direct and _downloads caches
            d1 = direct / "abc_123"
            d1.mkdir(parents=True)
            (d1 / "blob.bin").write_bytes(b"y" * 50)
            dl1 = downloads / "dl_1"
            dl1.mkdir(parents=True)
            (dl1 / "out.txt").write_bytes(b"z" * 20)

            old_ts = 1000000.0
            for p in (t_done_dir, t_done_dir / "meta.json", sig_done, t_mut_dir, t_mut_dir / "meta.json", sig_mut, d1, dl1):
                os.utime(p, (old_ts, old_ts))

            with mock.patch.object(colab_mcp, "PVE_STAGING_ROOT", str(staging)):
                dry_script = colab_mcp._build_pve_clean_script(older_than_hours=1, include_direct=True, dry_run=True)
                dry_proc = subprocess.run([sys.executable, "-c", dry_script], capture_output=True, text=True, timeout=15)
                self.assertEqual(dry_proc.returncode, 0, msg=dry_proc.stderr)
                dry_res = json.loads(dry_proc.stdout)
                self.assertEqual(dry_res["status"], "dry_run")
                self.assertGreaterEqual(dry_res["freed_bytes"], 170)
                self.assertTrue(t_done_ws.exists())

                # Sweep clean
                clean_script = colab_mcp._build_pve_clean_script(older_than_hours=1, include_direct=True, dry_run=False)
                clean_proc = subprocess.run([sys.executable, "-c", clean_script], capture_output=True, text=True, timeout=15)
                self.assertEqual(clean_proc.returncode, 0, msg=clean_proc.stderr)
                clean_res = json.loads(clean_proc.stdout)
                self.assertEqual(clean_res["status"], "ok")
                self.assertFalse(t_done_dir.exists())
                self.assertFalse((staging / "proj_a" / "done_1").exists())
                self.assertFalse(t_mut_dir.exists())
                self.assertTrue((mutagen_proj / "main.py").is_file())
                self.assertTrue(t_act_dir.exists())
                self.assertTrue((t_act_ws / "keep.py").is_file())
                self.assertFalse(d1.exists())
                self.assertFalse(dl1.exists())

                # Explicit clean of active task must refuse
                act_script = colab_mcp._build_pve_clean_script(task_id="act_1", dry_run=False)
                act_proc = subprocess.run([sys.executable, "-c", act_script], capture_output=True, text=True, timeout=15)
                self.assertEqual(act_proc.returncode, 0, msg=act_proc.stderr)
                act_res = json.loads(act_proc.stdout)
                self.assertEqual(act_res["status"], "error")
                self.assertIn("active/IN_PROGRESS", act_res["error"])

    def test_pull_and_cancel_with_cleanup_staging(self) -> None:
        meta_status = {
            "status": "ok",
            "task_id": "t9",
            "meta": {
                "pve_workdir": "/root/colab_staging/p/t9/workspace",
                "artifact_dir": "/root/colab_staging/_tasks/t9/artifacts",
                "artifact_pull_dir": "/tmp/dest_t9",
            },
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            with mock.patch.object(
                colab_mcp, "_fetch_pve_task_status_data", return_value=meta_status
            ), mock.patch.object(
                colab_mcp,
                "_rsync_from_pve",
                side_effect=lambda rs, ld, **kw: (os.makedirs(ld, exist_ok=True) or _cp(0)),
            ), mock.patch.object(
                colab_mcp,
                "_run_pve_clean",
                return_value={"status": "ok", "task_id": "t9", "removed_count": 2, "freed_bytes": 128},
            ) as clean_mock:
                res = json.loads(
                    colab_mcp.colab_pve_pull("t9", local_dest_dir=tmpdir, cleanup_staging=True)
                )
        self.assertEqual(res["status"], "pulled")
        self.assertEqual(res["staging_cleanup"]["status"], "ok")
        clean_mock.assert_called_once_with(
            task_id="t9", older_than_hours=0, include_direct=False, dry_run=False
        )

        with mock.patch.object(
            colab_mcp, "_fetch_pve_task_status_data", return_value={"status": "ok", "session_name": "[p] colab-t9", "meta": {"signal_file": "/tmp/colab_t9.signal"}}
        ), mock.patch.object(
            colab_mcp, "_run_ssh", return_value=_cp(0, "", "")
        ), mock.patch.object(
            colab_mcp, "_run_pve_clean", return_value={"status": "ok", "task_id": "t9", "removed_count": 2, "freed_bytes": 64}
        ) as clean_cancel_mock:
            cres = json.loads(colab_mcp.colab_pve_cancel("t9", cleanup_staging=True))
        self.assertEqual(cres["status"], "cancelled")
        self.assertEqual(cres["staging_cleanup"]["status"], "ok")
        clean_cancel_mock.assert_called_once()


class TestColabDriveSetupAndSync(unittest.TestCase):
    def test_drive_setup_validation_fails_fast(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg_path = _write_accounts_json(
                Path(tmpdir) / "accounts.json", _sample_accounts_dict(default_account="kaelina")
            )
            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "pve_bridge",
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "_run_ssh"
            ) as ssh_mock, mock.patch.object(
                colab_mcp, "_run_colab_cmd"
            ) as colab_mock:
                bad_acct = json.loads(
                    colab_mcp.colab_drive_setup(colab_account="nonexistent")
                )
                bad_inc = json.loads(
                    colab_mcp.colab_drive_setup(
                        colab_account="kaelina", include_accounts=["ghost"]
                    )
                )
                bad_mounts = [
                    json.loads(
                        colab_mcp.colab_drive_setup(
                            colab_account="kaelina", mount_path=mp
                        )
                    )
                    for mp in (
                        "content/drive",
                        "/content/bad space",
                        "/content/bad\nline",
                        "   ",
                        "/",
                        "/content/../etc",
                    )
                ]
            for res in [bad_acct, bad_inc, *bad_mounts]:
                self.assertEqual(res["status"], "error")
                self.assertEqual(res["exit_code"], 2)
            ssh_mock.assert_not_called()
            colab_mock.assert_not_called()

    def test_drive_setup_missing_config_or_remote_returns_setup_required(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            cfg_path = _write_accounts_json(
                tmp / "accounts.json",
                _sample_accounts_dict(
                    default_account="kaelina",
                    kaelina_local_home=str(tmp / "kaelina_home"),
                    catclever_local_home=str(tmp / "catclever_home"),
                ),
            )
            rc_conf = tmp / "rclone.conf"
            staging_root = tmp / "staging"

            def exec_ssh_locally(
                remote_cmd: str, *, stdin_text=None, timeout_sec: int = 120, retries: int = 1
            ):
                return subprocess.run(
                    ["bash", "-c", remote_cmd],
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    text=True,
                    timeout=30,
                )

            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "pve_bridge",
                "COLAB_RCLONE_CONFIG": str(rc_conf),
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "PVE_STAGING_ROOT", str(staging_root)
            ), mock.patch.object(colab_mcp, "_run_ssh", side_effect=exec_ssh_locally):
                res_missing_file = json.loads(
                    colab_mcp.colab_drive_setup(colab_account="kaelina")
                )
                self.assertEqual(res_missing_file["status"], "setup_required")
                self.assertEqual(res_missing_file["exit_code"], 2)
                self.assertIn("[RCLONE_AUTH_REQUIRED]", res_missing_file["error"])
                self.assertEqual(
                    res_missing_file["missing_remotes"], ["gdrive_kaelina"]
                )
                self.assertEqual(
                    res_missing_file["login_cmd"], "colab-gdrive-auth kaelina"
                )

                rc_conf.write_text(
                    "[gdrive_catclever]\ntype = drive\ntoken = {\"access_token\":\"cat\"}\n",
                    encoding="utf-8",
                )
                res_missing_sec = json.loads(
                    colab_mcp.colab_drive_setup(colab_account="kaelina")
                )
                self.assertEqual(res_missing_sec["status"], "setup_required")
                self.assertEqual(
                    res_missing_sec["missing_remotes"], ["gdrive_kaelina"]
                )
                self.assertIn("colab-gdrive-auth kaelina", res_missing_sec["login_cmd"])

    def test_drive_setup_pve_bridge_slices_only_selected_no_secrets_in_exec_and_cleans_up(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            cfg_path = _write_accounts_json(
                tmp / "accounts.json",
                _sample_accounts_dict(
                    default_account="kaelina",
                    kaelina_local_home=str(tmp / "kaelina_home"),
                    catclever_local_home=str(tmp / "catclever_home"),
                ),
            )
            rc_conf = tmp / "rclone.conf"
            rc_conf.write_text(
                "[gdrive_kaelina]\n"
                "type = drive\n"
                "scope = drive\n"
                "client_secret = SUPER_SECRET_CLIENT_K\n"
                'token = {"access_token":"SUPER_SECRET_TOKEN_K","refresh_token":"REF_K"}\n\n'
                "[gdrive_catclever]\n"
                "type = drive\n"
                'token = {"access_token":"SUPER_SECRET_TOKEN_C","refresh_token":"REF_C"}\n',
                encoding="utf-8",
            )
            staging_root = tmp / "pve_staging"
            ssh_cmds: list[str] = []
            colab_calls: list[dict] = []
            observed_staged_content = ""
            observed_staged_mode = 0
            observed_direct_dir_mode = 0

            def fake_ssh(
                remote_cmd: str, *, stdin_text=None, timeout_sec: int = 120, retries: int = 1
            ):
                ssh_cmds.append(remote_cmd)
                return subprocess.run(
                    ["bash", "-c", remote_cmd],
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    text=True,
                    timeout=30,
                )

            def fake_colab_cmd(
                subcommand_args: list[str],
                *,
                auth="default",
                config_path="",
                stdin_text=None,
                timeout_sec=120,
                colab_account="",
            ):
                nonlocal observed_staged_content, observed_staged_mode, observed_direct_dir_mode
                colab_calls.append(
                    {
                        "args": subcommand_args,
                        "stdin_text": stdin_text,
                        "colab_account": colab_account,
                    }
                )
                if subcommand_args[0] == "upload":
                    staged_file = Path(subcommand_args[-2])
                    self.assertTrue(staged_file.is_file())
                    observed_staged_content = staged_file.read_text(encoding="utf-8")
                    observed_staged_mode = stat.S_IMODE(staged_file.stat().st_mode)
                    observed_direct_dir_mode = stat.S_IMODE(
                        staged_file.parent.stat().st_mode
                    )
                    return "exit_code: 0\nstdout:\nUploaded\n\nstderr:\n(empty)"
                return (
                    "exit_code: 0\n"
                    "stdout:\nRCLONE_VERSION=rclone v1.76.0\n"
                    "RCLONE_REMOTES=gdrive_kaelina:\nVERIFY_LSD_COUNT=1\n\n"
                    "stderr:\n(empty)"
                )

            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "pve_bridge",
                "COLAB_RCLONE_CONFIG": str(rc_conf),
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "PVE_STAGING_ROOT", str(staging_root)
            ), mock.patch.object(colab_mcp, "_run_ssh", side_effect=fake_ssh), mock.patch.object(
                colab_mcp, "_run_colab_cmd", side_effect=fake_colab_cmd
            ):
                res_raw = colab_mcp.colab_drive_setup(
                    session="gpu-a100", colab_account="kaelina"
                )

            res = json.loads(res_raw)
            self.assertEqual(res["status"], "ok")
            self.assertEqual(res["exit_code"], 0)
            self.assertEqual(res["mode"], "sync")
            self.assertEqual(res["colab_account"], "kaelina")
            self.assertEqual(res["rclone_remote"], "gdrive_kaelina")
            self.assertEqual(res["included_remotes"], ["gdrive_kaelina"])

            self.assertIn("[gdrive_kaelina]", observed_staged_content)
            self.assertNotIn("[gdrive_catclever]", observed_staged_content)
            self.assertNotIn("SUPER_SECRET_TOKEN_C", observed_staged_content)
            self.assertEqual(observed_staged_mode, 0o600)
            self.assertEqual(observed_direct_dir_mode, 0o700)

            self.assertNotIn("SUPER_SECRET_TOKEN_K", res_raw)
            self.assertNotIn("SUPER_SECRET_CLIENT_K", res_raw)
            self.assertEqual(len(colab_calls), 2)
            self.assertEqual(colab_calls[0]["args"][0], "upload")
            self.assertIn("tmp/.rclone_stage_", colab_calls[0]["args"][-1])
            exec_stdin = colab_calls[1]["stdin_text"]
            self.assertIsNotNone(exec_stdin)
            self.assertNotIn("SUPER_SECRET_TOKEN_K", exec_stdin)
            self.assertNotIn("SUPER_SECRET_CLIENT_K", exec_stdin)
            self.assertIn("/root/.config/rclone/rclone.conf", exec_stdin)
            self.assertIn("0o600", exec_stdin)
            self.assertIn("lsd", exec_stdin)

            # Verify bootstrap_py executes cleanly in an isolated tmpdir with fake rclone
            vm_root = tmp / "vm_sim"
            vm_root.mkdir()
            stage_rel_dir = vm_root / "tmp"
            stage_rel_dir.mkdir()
            vm_dst_conf = vm_root / "root_cfg" / "rclone" / "rclone.conf"
            run_id_m = re.search(r'"run_id":\s*"([^"]+)"', exec_stdin)
            self.assertIsNotNone(run_id_m)
            (stage_rel_dir / f".rclone_stage_{run_id_m.group(1)}.conf").write_text(
                observed_staged_content, encoding="utf-8"
            )
            fake_vm_bin = vm_root / "bin"
            fake_vm_bin.mkdir()
            fake_vm_rclone = fake_vm_bin / "rclone"
            fake_vm_rclone.write_text(
                "#!/usr/bin/env python3\n"
                "import sys\n"
                "a = sys.argv[1:]\n"
                "if '--version' in a:\n"
                "    print('rclone v1.76.0')\n"
                "    sys.exit(0)\n"
                "if 'listremotes' in a:\n"
                "    print('gdrive_kaelina:')\n"
                "    sys.exit(0)\n"
                "if 'lsd' in a:\n"
                "    print('          -1 2026-12-01 00:00:00        -1 Datasets')\n"
                "    sys.exit(0)\n"
                "sys.exit(1)\n",
                encoding="utf-8",
            )
            os.chmod(fake_vm_rclone, 0o755)
            sim_code = exec_stdin.replace(
                "/root/.config/rclone/rclone.conf", str(vm_dst_conf)
            )
            sim_env = os.environ.copy()
            sim_env["PATH"] = f"{fake_vm_bin}:{sim_env.get('PATH', '')}"
            sim_proc = subprocess.run(
                [sys.executable, "-c", sim_code],
                cwd=str(vm_root),
                capture_output=True,
                text=True,
                env=sim_env,
                timeout=30,
            )
            self.assertEqual(sim_proc.returncode, 0, msg=sim_proc.stderr)
            self.assertIn("RCLONE_VERSION=rclone v1.76.0", sim_proc.stdout)
            self.assertIn("RCLONE_REMOTES=gdrive_kaelina:", sim_proc.stdout)
            self.assertIn("VERIFY_LSD_COUNT=1", sim_proc.stdout)
            self.assertTrue(vm_dst_conf.is_file())
            self.assertEqual(stat.S_IMODE(vm_dst_conf.stat().st_mode), 0o600)
            self.assertEqual(stat.S_IMODE(vm_dst_conf.parent.stat().st_mode), 0o700)

            leftover = list((staging_root / "_direct").glob("_rclone_*.conf"))
            self.assertEqual(leftover, [])
            self.assertTrue(any(c.startswith("rm -f ") for c in ssh_cmds))

            # Verify cleanup ALSO occurs when colab exec fails
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "PVE_STAGING_ROOT", str(staging_root)
            ), mock.patch.object(colab_mcp, "_run_ssh", side_effect=fake_ssh), mock.patch.object(
                colab_mcp,
                "_run_colab_cmd",
                side_effect=[
                    "exit_code: 0\nstdout:\nUploaded\n\nstderr:\n(empty)",
                    "exit_code: 1\nstdout:\n\n\nstderr:\ninstall failed",
                ],
            ):
                err_res = json.loads(
                    colab_mcp.colab_drive_setup(session="gpu-a100", colab_account="kaelina")
                )
            self.assertEqual(err_res["status"], "error")
            self.assertEqual(
                list((staging_root / "_direct").glob("_rclone_*.conf")), []
            )

    def test_drive_setup_include_accounts_and_mount_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            cfg_path = _write_accounts_json(
                tmp / "accounts.json",
                _sample_accounts_dict(
                    default_account="kaelina",
                    kaelina_local_home=str(tmp / "kaelina_home"),
                    catclever_local_home=str(tmp / "catclever_home"),
                ),
            )
            rc_conf = tmp / "rclone.conf"
            rc_conf.write_text(
                "[gdrive_kaelina]\ntype = drive\ntoken = {\"access_token\":\"TOK_K\"}\n\n"
                "[gdrive_catclever]\ntype = drive\ntoken = {\"access_token\":\"TOK_C\"}\n",
                encoding="utf-8",
            )
            captured_exec_stdin = ""
            uploaded_content = ""

            def fake_colab_cmd(subcommand_args, **kwargs):
                nonlocal captured_exec_stdin, uploaded_content
                if subcommand_args[0] == "upload":
                    uploaded_content = Path(subcommand_args[-2]).read_text(
                        encoding="utf-8"
                    )
                    return "exit_code: 0\nstdout:\nok\n\nstderr:\n(empty)"
                captured_exec_stdin = kwargs.get("stdin_text") or ""
                return "exit_code: 0\nstdout:\nMOUNT_READY=/content/drive/MyDrive\n\nstderr:\n(empty)"

            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "local",
                "COLAB_RCLONE_CONFIG": str(rc_conf),
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "_run_colab_cmd", side_effect=fake_colab_cmd
            ):
                res = json.loads(
                    colab_mcp.colab_drive_setup(
                        session="s-mount",
                        colab_account="kaelina",
                        include_accounts=["kaelina", "catclever"],
                        mount_path="/content/drive/MyDrive",
                    )
                )

            self.assertEqual(res["status"], "ok")
            self.assertEqual(res["mode"], "mount")
            self.assertEqual(res["mount_path"], "/content/drive/MyDrive")
            self.assertEqual(
                res["included_remotes"], ["gdrive_kaelina", "gdrive_catclever"]
            )
            self.assertIn("[gdrive_kaelina]", uploaded_content)
            self.assertIn("[gdrive_catclever]", uploaded_content)
            self.assertIn("user_allow_other", captured_exec_stdin)
            self.assertIn("--vfs-cache-mode", captured_exec_stdin)
            self.assertIn("--daemon", captured_exec_stdin)
            self.assertIn("/tmp/rclone_mount.log", captured_exec_stdin)
            self.assertIn("os.path.ismount", captured_exec_stdin)
            self.assertNotIn("TOK_K", captured_exec_stdin)
            self.assertNotIn("TOK_C", captured_exec_stdin)

    def test_drive_sync_validation_fails_fast(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg_path = _write_accounts_json(
                Path(tmpdir) / "accounts.json", _sample_accounts_dict(default_account="kaelina")
            )
            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "pve_bridge",
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "_run_colab_cmd"
            ) as colab_mock:
                bad_calls = [
                    colab_mcp.colab_drive_sync("sync", "data/a", "/content/a"),  # type: ignore[arg-type]
                    colab_mcp.colab_drive_sync("pull", "", "/content/a"),
                    colab_mcp.colab_drive_sync("pull", "/", "/content/a"),
                    colab_mcp.colab_drive_sync("pull", ".", "/content/a"),
                    colab_mcp.colab_drive_sync("pull", "..", "/content/a"),
                    colab_mcp.colab_drive_sync("pull", "a/../b", "/content/a"),
                    colab_mcp.colab_drive_sync("pull", "gdrive_kaelina:a", "/content/a"),
                    colab_mcp.colab_drive_sync("pull", "a/b", "relative/dir"),
                    colab_mcp.colab_drive_sync("pull", "a/b", "/"),
                    colab_mcp.colab_drive_sync("pull", "a/b", "/content/../etc"),
                    colab_mcp.colab_drive_sync(
                        "pull", "a/b", "/content/a", colab_account="unknown"
                    ),
                    colab_mcp.colab_drive_sync(
                        "pull", "a/b", "/content/a", extra_flags=["positional"]
                    ),
                    colab_mcp.colab_drive_sync(
                        "pull", "a/b", "/content/a", extra_flags=["--config"]
                    ),
                    colab_mcp.colab_drive_sync(
                        "pull", "a/b", "/content/a", extra_flags=["--config=/tmp/c"]
                    ),
                    colab_mcp.colab_drive_sync(
                        "pull", "a/b", "/content/a", extra_flags=["--delete"]
                    ),
                    colab_mcp.colab_drive_sync(
                        "pull", "a/b", "/content/a", extra_flags=["--delete-during"]
                    ),
                    colab_mcp.colab_drive_sync(
                        "pull", "a/b", "/content/a", extra_flags=["--delete-after"]
                    ),
                    colab_mcp.colab_drive_sync(
                        "pull", "a/b", "/content/a", extra_flags=["--delete-before"]
                    ),
                    colab_mcp.colab_drive_sync(
                        "pull", "a/b", "/content/a", extra_flags=["--delete-excluded"]
                    ),
                    colab_mcp.colab_drive_sync(
                        "pull", "a/b", "/content/a", extra_flags=["--purge"]
                    ),
                    colab_mcp.colab_drive_sync(
                        "pull", "a/b", "/content/a", extra_flags=["--delete-custom"]
                    ),
                ]
            for raw in bad_calls:
                parsed = json.loads(raw)
                self.assertEqual(parsed["status"], "error", msg=raw)
                self.assertEqual(parsed["exit_code"], 2, msg=raw)
            colab_mock.assert_not_called()

    def test_drive_sync_pull_push_and_setup_required(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            cfg_path = _write_accounts_json(
                tmp / "accounts.json",
                _sample_accounts_dict(
                    default_account="kaelina",
                    kaelina_local_home=str(tmp / "kaelina_home"),
                    catclever_local_home=str(tmp / "catclever_home"),
                ),
            )
            rc_conf = tmp / "vm_rclone.conf"
            rc_conf.write_text(
                "[gdrive_kaelina]\ntype = drive\ntoken = {\"access_token\":\"vm_tok\"}\n",
                encoding="utf-8",
            )
            vm_pull_dir = tmp / "vm_pull"
            vm_push_dir = tmp / "vm_push"
            vm_push_dir.mkdir()
            (vm_push_dir / "ckpt.pt").write_bytes(b"12345678")
            fake_bin = tmp / "bin"
            fake_bin.mkdir()
            fake_rclone = fake_bin / "rclone"
            rclone_invocations = tmp / "rclone_calls.jsonl"
            fake_rclone.write_text(
                "#!/usr/bin/env python3\n"
                "import json, os, sys\n"
                "args = sys.argv[1:]\n"
                f"with open({str(rclone_invocations)!r}, 'a', encoding='utf-8') as f:\n"
                "    f.write(json.dumps(args) + '\\n')\n"
                "if 'copy' in args:\n"
                "    dst = args[args.index('copy') + 2]\n"
                "    if dst.startswith('/'):\n"
                "        os.makedirs(dst, exist_ok=True)\n"
                "        with open(os.path.join(dst, 'sample.txt'), 'w') as out:\n"
                "            out.write('hello')\n"
                "    sys.exit(0)\n"
                "if 'size' in args:\n"
                "    print(json.dumps({'count': 1, 'bytes': 8}))\n"
                "    sys.exit(0)\n"
                "sys.exit(1)\n",
                encoding="utf-8",
            )
            os.chmod(fake_rclone, 0o755)

            captured_calls: list[dict] = []

            def exec_sync_py_locally(subcommand_args, **kwargs):
                captured_calls.append(
                    {
                        "args": subcommand_args,
                        "stdin_text": kwargs.get("stdin_text") or "",
                        "timeout_sec": kwargs.get("timeout_sec"),
                        "colab_account": kwargs.get("colab_account"),
                    }
                )
                code = kwargs.get("stdin_text") or ""
                if len(captured_calls) == 3:
                    # Simulate missing rclone.conf on VM
                    code = code.replace(
                        str(rc_conf), str(tmp / "missing_vm_rclone.conf")
                    )
                sub_env = os.environ.copy()
                sub_env["PATH"] = f"{fake_bin}:{sub_env.get('PATH', '')}"
                proc = subprocess.run(
                    [sys.executable, "-c", code],
                    capture_output=True,
                    text=True,
                    env=sub_env,
                    timeout=30,
                )
                return (
                    f"exit_code: {proc.returncode}\n"
                    f"stdout:\n{proc.stdout.strip() or '(empty)'}\n\n"
                    f"stderr:\n{proc.stderr.strip() or '(empty)'}"
                )

            env_patch = {
                "COLAB_ACCOUNTS_CONFIG": str(cfg_path),
                "COLAB_ACCOUNT": "",
                "COLAB_EXEC_MODE": "pve_bridge",
            }
            with mock.patch.dict(os.environ, env_patch), mock.patch.object(
                colab_mcp, "DEFAULT_COLAB_RCLONE_CONF", str(rc_conf)
            ), mock.patch.object(
                colab_mcp, "_run_colab_cmd", side_effect=exec_sync_py_locally
            ):
                pull_res = json.loads(
                    colab_mcp.colab_drive_sync(
                        direction="pull",
                        drive_path="/hollyshit/data/",
                        vm_path=str(vm_pull_dir),
                        session="s1",
                        colab_account="kaelina",
                        transfers=32,
                        extra_flags=["--exclude=*.tmp"],
                    )
                )
                push_res = json.loads(
                    colab_mcp.colab_drive_sync(
                        direction="push",
                        drive_path="hollyshit/outputs",
                        vm_path=str(vm_push_dir),
                        session="s1",
                        colab_account="kaelina",
                        dry_run=False,
                    )
                )
                setup_req_res = json.loads(
                    colab_mcp.colab_drive_sync(
                        direction="pull",
                        drive_path="hollyshit/data",
                        vm_path=str(vm_pull_dir),
                        session="s1",
                        colab_account="kaelina",
                    )
                )

            self.assertEqual(pull_res["status"], "ok")
            self.assertEqual(pull_res["direction"], "pull")
            self.assertEqual(pull_res["drive_path"], "gdrive_kaelina:hollyshit/data")
            self.assertIn("PULL_SUMMARY files=1 bytes=5", pull_res["stdout"])
            self.assertIn('"transfers": 16', captured_calls[0]["stdin_text"])
            self.assertIn("--exclude=*.tmp", captured_calls[0]["stdin_text"])
            self.assertIn("--timeout", captured_calls[0]["args"])
            self.assertIn("0", captured_calls[0]["args"])

            self.assertEqual(push_res["status"], "ok")
            self.assertEqual(push_res["direction"], "push")
            self.assertIn('DRIVE_VERIFY={"count": 1, "bytes": 8}', push_res["stdout"])

            self.assertEqual(setup_req_res["status"], "setup_required")
            self.assertEqual(setup_req_res["exit_code"], 2)
            self.assertIn("[RCLONE_SETUP_REQUIRED]", setup_req_res["stdout"])


class TestColabGdriveAuthScript(unittest.TestCase):
    def test_bash_syntax_valid(self) -> None:
        self.assertTrue(
            _COLAB_GDRIVE_AUTH_PATH.is_file(),
            f"Missing colab-gdrive-auth script at {_COLAB_GDRIVE_AUTH_PATH}",
        )
        proc = subprocess.run(
            ["bash", "-n", str(_COLAB_GDRIVE_AUTH_PATH)],
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)

    def test_help_list_status_and_authorize_pve_and_local(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            cfg_path = _write_accounts_json(
                tmp / "accounts.json",
                _sample_accounts_dict(
                    default_account="kaelina",
                    kaelina_local_home=str(tmp / "kaelina_home"),
                    catclever_local_home=str(tmp / "catclever_home"),
                ),
            )
            pve_rclone_conf = tmp / "pve_cfg" / "rclone.conf"
            local_rclone_conf = tmp / "local_cfg" / "rclone.conf"
            bin_dir = tmp / "bin"
            bin_dir.mkdir()
            log_file = tmp / "auth_calls.jsonl"

            fake_rclone = bin_dir / "rclone"
            fake_rclone.write_text(
                "#!/usr/bin/env python3\n"
                "import json, os, sys\n"
                "args = sys.argv[1:]\n"
                f"log_path = {str(log_file)!r}\n"
                "with open(log_path, 'a', encoding='utf-8') as lf:\n"
                "    lf.write(json.dumps({'argv': args}) + '\\n')\n"
                "if len(args) >= 2 and args[0] == 'authorize' and args[1] == 'drive':\n"
                "    print('2026/12/04 NOTICE: Please go to the following link: http://127.0.0.1:53682/auth', file=sys.stderr)\n"
                "    tok = {'access_token': 'MOCK_OAUTH_ACCESS_SECRET', 'token_type': 'Bearer', 'refresh_token': 'MOCK_OAUTH_REFRESH_SECRET', 'expiry': '2026-12-04T12:00:00Z'}\n"
                "    print('Paste the following into your remote machine --->')\n"
                "    print(json.dumps(tok, separators=(',', ':')))\n"
                "    print('<---End paste')\n"
                "    sys.exit(0)\n"
                "if '--config' in args and 'about' in args:\n"
                "    print(json.dumps({'total': 30 * (1024**4), 'used': int(544.3 * 1024)}))\n"
                "    sys.exit(0)\n"
                "if '--config' in args and 'lsd' in args:\n"
                "    print('          -1 2026-12-01 00:00:00        -1 Datasets')\n"
                "    sys.exit(0)\n"
                "sys.exit(1)\n",
                encoding="utf-8",
            )
            os.chmod(fake_rclone, 0o755)

            fake_ssh = bin_dir / "ssh"
            fake_ssh.write_text(
                "#!/usr/bin/env python3\n"
                "import os, subprocess, sys\n"
                "args = sys.argv[1:]\n"
                "i = 0\n"
                "while i < len(args):\n"
                "    if args[i] == '-o':\n"
                "        i += 2\n"
                "    else:\n"
                "        break\n"
                "host = args[i]\n"
                "cmd = ' '.join(args[i + 1:])\n"
                "stdin_data = sys.stdin.read()\n"
                "env = os.environ.copy()\n"
                f"env['PATH'] = {str(bin_dir)!r} + ':' + env.get('PATH', '')\n"
                "proc = subprocess.run(['bash', '-c', cmd], input=stdin_data, text=True, env=env)\n"
                "sys.exit(proc.returncode)\n",
                encoding="utf-8",
            )
            os.chmod(fake_ssh, 0o755)

            base_env = os.environ.copy()
            base_env["COLAB_ACCOUNTS_CONFIG"] = str(cfg_path)
            base_env["COLAB_RCLONE_BIN"] = str(fake_rclone)
            base_env["COLAB_SSH_BIN"] = str(fake_ssh)
            base_env["COLAB_PVE_HOST"] = "Antigravity"
            base_env["COLAB_RCLONE_CONFIG"] = str(pve_rclone_conf)
            base_env.pop("COLAB_RCLONE_CLIENT_ID", None)
            base_env.pop("COLAB_RCLONE_CLIENT_SECRET", None)

            p0 = subprocess.run(
                ["bash", str(_COLAB_GDRIVE_AUTH_PATH)],
                capture_output=True,
                text=True,
                env=base_env,
                timeout=15,
            )
            self.assertEqual(p0.returncode, 2)

            ph = subprocess.run(
                ["bash", str(_COLAB_GDRIVE_AUTH_PATH), "--help"],
                capture_output=True,
                text=True,
                env=base_env,
                timeout=15,
            )
            self.assertEqual(ph.returncode, 0)
            self.assertIn("colab-gdrive-auth --list", ph.stdout)

            pl1 = subprocess.run(
                ["bash", str(_COLAB_GDRIVE_AUTH_PATH), "--list"],
                capture_output=True,
                text=True,
                env=base_env,
                timeout=20,
            )
            self.assertEqual(pl1.returncode, 0, msg=pl1.stderr)
            self.assertIn("gdrive_kaelina", pl1.stdout)
            self.assertIn("gdrive_catclever", pl1.stdout)
            self.assertIn("no", pl1.stdout)

            pve_rclone_conf.parent.mkdir(parents=True, exist_ok=True)
            pve_rclone_conf.write_text(
                "[other_remote]\ntype = s3\n", encoding="utf-8"
            )

            pa_k = subprocess.run(
                [
                    "bash",
                    str(_COLAB_GDRIVE_AUTH_PATH),
                    "kaelina",
                    "--client-id",
                    "CUSTOM_CID_123",
                    "--client-secret",
                    "CUSTOM_CSEC_456",
                    "--no-open-browser",
                ],
                capture_output=True,
                text=True,
                env=base_env,
                timeout=20,
            )
            self.assertEqual(pa_k.returncode, 0, msg=pa_k.stderr)
            self.assertIn("kaelina1029@gmail.com", pa_k.stdout)
            self.assertIn("[OK] Saved [gdrive_kaelina] for 'kaelina'", pa_k.stdout)
            self.assertIn("30.00 TB total, 544.3 KB used", pa_k.stdout)
            self.assertNotIn("MOCK_OAUTH_ACCESS_SECRET", pa_k.stdout + pa_k.stderr)
            self.assertNotIn("MOCK_OAUTH_REFRESH_SECRET", pa_k.stdout + pa_k.stderr)

            self.assertTrue(pve_rclone_conf.is_file())
            self.assertEqual(stat.S_IMODE(pve_rclone_conf.stat().st_mode), 0o600)
            self.assertEqual(
                stat.S_IMODE(pve_rclone_conf.parent.stat().st_mode), 0o700
            )
            conf_txt = pve_rclone_conf.read_text(encoding="utf-8")
            self.assertIn("[other_remote]", conf_txt)
            self.assertIn("[gdrive_kaelina]", conf_txt)
            self.assertIn("MOCK_OAUTH_REFRESH_SECRET", conf_txt)

            pa_c = subprocess.run(
                ["bash", str(_COLAB_GDRIVE_AUTH_PATH), "saint.archangel.satan@gmail.com"],
                capture_output=True,
                text=True,
                env=base_env,
                timeout=20,
            )
            self.assertEqual(pa_c.returncode, 0, msg=pa_c.stderr)
            self.assertIn("[OK] Saved [gdrive_catclever] for 'catclever'", pa_c.stdout)

            calls = [json.loads(ln)["argv"] for ln in log_file.read_text().splitlines()]
            auth_calls = [c for c in calls if c[:2] == ["authorize", "drive"]]
            self.assertEqual(
                auth_calls[0],
                [
                    "authorize",
                    "drive",
                    "CUSTOM_CID_123",
                    "CUSTOM_CSEC_456",
                    "--auth-no-open-browser",
                ],
            )
            self.assertEqual(
                auth_calls[1],
                ["authorize", "drive", "CUSTOM_CID_123", "CUSTOM_CSEC_456"],
            )

            ps = subprocess.run(
                ["bash", str(_COLAB_GDRIVE_AUTH_PATH), "--status"],
                capture_output=True,
                text=True,
                env=base_env,
                timeout=20,
            )
            self.assertEqual(ps.returncode, 0, msg=ps.stderr)
            self.assertIn("30.00 TB total, 544.3 KB used", ps.stdout)

            local_env = dict(base_env)
            local_env["COLAB_RCLONE_CONFIG"] = str(local_rclone_conf)
            local_env["COLAB_SSH_BIN"] = "/nonexistent/ssh"
            ploc = subprocess.run(
                ["bash", str(_COLAB_GDRIVE_AUTH_PATH), "kaelina", "--local-only"],
                capture_output=True,
                text=True,
                env=local_env,
                timeout=20,
            )
            self.assertEqual(ploc.returncode, 0, msg=ploc.stderr)
            self.assertTrue(local_rclone_conf.is_file())
            self.assertEqual(stat.S_IMODE(local_rclone_conf.stat().st_mode), 0o600)


class TestColabAsWrapperScript(unittest.TestCase):
    def test_bash_syntax_valid(self) -> None:
        self.assertTrue(_COLAB_AS_PATH.is_file(), f"Missing colab-as script at {_COLAB_AS_PATH}")
        proc = subprocess.run(
            ["bash", "-n", str(_COLAB_AS_PATH)],
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)

    def test_colab_as_list_default_isolated_legacy_and_unknown(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            caller_home = tmp / "caller_home"
            caller_home.mkdir()
            kaelina_home = tmp / "iso_kaelina"
            cfg_path = _write_accounts_json(
                tmp / "accounts.json",
                _sample_accounts_dict(
                    default_account="kaelina",
                    kaelina_local_home=str(kaelina_home),
                    catclever_local_home="~",
                ),
            )
            fake_colab = tmp / "fake_colab"
            fake_colab.write_text(
                "#!/usr/bin/env python3\n"
                "import json, os, sys\n"
                "print(json.dumps({\n"
                "  'argv': sys.argv[1:],\n"
                "  'HOME': os.environ.get('HOME', ''),\n"
                "  'XDG_CONFIG_HOME': os.environ.get('XDG_CONFIG_HOME', ''),\n"
                "  'XDG_DATA_HOME': os.environ.get('XDG_DATA_HOME', ''),\n"
                "  'OAUTHLIB_RELAX_TOKEN_SCOPE': os.environ.get('OAUTHLIB_RELAX_TOKEN_SCOPE', ''),\n"
                "}))\n",
                encoding="utf-8",
            )
            os.chmod(fake_colab, 0o755)

            base_env = os.environ.copy()
            base_env["HOME"] = str(caller_home)
            base_env["XDG_CONFIG_HOME"] = str(caller_home / "orig_cfg")
            base_env["XDG_DATA_HOME"] = str(caller_home / "orig_data")
            base_env["COLAB_ACCOUNTS_CONFIG"] = str(cfg_path)
            base_env["COLAB_CLI_BIN"] = str(fake_colab)
            base_env.pop("COLAB_ACCOUNT", None)

            # 0 args -> exit 2
            p0 = subprocess.run(
                ["bash", str(_COLAB_AS_PATH)],
                capture_output=True,
                text=True,
                env=base_env,
                timeout=15,
            )
            self.assertEqual(p0.returncode, 2)

            # --help -> exit 0
            ph = subprocess.run(
                ["bash", str(_COLAB_AS_PATH), "--help"],
                capture_output=True,
                text=True,
                env=base_env,
                timeout=15,
            )
            self.assertEqual(ph.returncode, 0)
            self.assertIn("colab-as --list", ph.stdout)

            # --list
            pl = subprocess.run(
                ["bash", str(_COLAB_AS_PATH), "--list"],
                capture_output=True,
                text=True,
                env=base_env,
                timeout=15,
            )
            self.assertEqual(pl.returncode, 0, msg=pl.stderr)
            self.assertIn("default_account: kaelina", pl.stdout)
            self.assertIn("kaelina1029@gmail.com", pl.stdout)
            self.assertIn("saint.archangel.satan@gmail.com", pl.stdout)

            # default -> resolves kaelina (isolated)
            pd = subprocess.run(
                ["bash", str(_COLAB_AS_PATH), "default", "sessions", "--verbose"],
                capture_output=True,
                text=True,
                env=base_env,
                timeout=15,
            )
            self.assertEqual(pd.returncode, 0, msg=pd.stderr)
            out_d = json.loads(pd.stdout)
            self.assertEqual(out_d["argv"], ["sessions", "--verbose"])
            self.assertEqual(Path(out_d["HOME"]).resolve(), kaelina_home.resolve())
            self.assertEqual(
                Path(out_d["XDG_CONFIG_HOME"]).resolve(), (kaelina_home / ".config").resolve()
            )
            self.assertEqual(
                Path(out_d["XDG_DATA_HOME"]).resolve(),
                (kaelina_home / ".local" / "share").resolve(),
            )
            self.assertEqual(out_d["OAUTHLIB_RELAX_TOKEN_SCOPE"], "1")
            self.assertTrue((kaelina_home / ".config" / "colab-cli").is_dir())

            # case-insensitive email lookup -> isolated kaelina
            pe = subprocess.run(
                ["bash", str(_COLAB_AS_PATH), "KAELINA1029@GMAIL.COM", "usage"],
                capture_output=True,
                text=True,
                env=base_env,
                timeout=15,
            )
            self.assertEqual(pe.returncode, 0, msg=pe.stderr)
            out_e = json.loads(pe.stdout)
            self.assertEqual(out_e["argv"], ["usage"])
            self.assertEqual(Path(out_e["HOME"]).resolve(), kaelina_home.resolve())

            # legacy profile catclever -> preserves caller HOME and XDG_*
            pc = subprocess.run(
                ["bash", str(_COLAB_AS_PATH), "catclever", "sessions"],
                capture_output=True,
                text=True,
                env=base_env,
                timeout=15,
            )
            self.assertEqual(pc.returncode, 0, msg=pc.stderr)
            out_c = json.loads(pc.stdout)
            self.assertEqual(out_c["argv"], ["sessions"])
            self.assertEqual(Path(out_c["HOME"]).resolve(), caller_home.resolve())
            self.assertEqual(
                Path(out_c["XDG_CONFIG_HOME"]).resolve(), (caller_home / "orig_cfg").resolve()
            )
            self.assertEqual(
                Path(out_c["XDG_DATA_HOME"]).resolve(), (caller_home / "orig_data").resolve()
            )

            # COLAB_ACCOUNT=catclever overrides default -> legacy HOME preserved
            env_override = dict(base_env)
            env_override["COLAB_ACCOUNT"] = "catclever"
            po = subprocess.run(
                ["bash", str(_COLAB_AS_PATH), "default", "status"],
                capture_output=True,
                text=True,
                env=env_override,
                timeout=15,
            )
            self.assertEqual(po.returncode, 0, msg=po.stderr)
            out_o = json.loads(po.stdout)
            self.assertEqual(out_o["argv"], ["status"])
            self.assertEqual(Path(out_o["HOME"]).resolve(), caller_home.resolve())

            # unknown profile -> exit 2 and valid profiles on stderr
            pu = subprocess.run(
                ["bash", str(_COLAB_AS_PATH), "bogus_user", "usage"],
                capture_output=True,
                text=True,
                env=base_env,
                timeout=15,
            )
            self.assertEqual(pu.returncode, 2)
            self.assertIn("kaelina", pu.stderr)
            self.assertIn("catclever", pu.stderr)


if __name__ == "__main__":
    unittest.main()
