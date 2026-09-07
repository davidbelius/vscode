#!/usr/bin/env python3
"""Launch the dedicated Windows VM client through its interactive desktop task."""

import argparse
import json
import os
import pathlib
import subprocess
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from windows_matrix_processes import inspect_desktops, profile_from_args


parser = argparse.ArgumentParser()
parser.add_argument("--debug-port", type=int, required=True)
parser.add_argument("--remote-folder", required=True)
parser.add_argument("--native-profile", action="store_true")
parser.add_argument("--disable-terminal-sessions", action="store_true")
parser.add_argument("--direct-launch", action="store_true")
parser.add_argument("--prepare-only", action="store_true")
parser.add_argument("--app")
parser.add_argument("--launch-task", default="VSCodeInsidersMatrixV3")
args = parser.parse_args()

root = pathlib.Path(os.environ["LOCALAPPDATA"]) / "vscode-terminal-restoration-insiders-test"
app_root = root / "VSCode-win32-x64"
app = pathlib.Path(args.app) if args.app else next((candidate for candidate in (
    app_root / "Code - OSS.exe",
    app_root / "Code - Insiders.exe",
    app_root / "Code.exe",
) if candidate.exists()), app_root / "Code - OSS.exe")
user_data = root / "profile" / "user-data"
extensions = root / "profile" / "extensions"
settings_path = user_data / "User" / "settings.json"

# Starting another generation must not silently terminate any other VS Code
# installation or SSH process. The controller must finish its scoped stop.
scopes = {(str(app), str(user_data))}
previous_request = root / "launch-request.json"
if previous_request.exists():
    previous = json.loads(previous_request.read_text(encoding="utf-8"))
    previous_profile = profile_from_args(previous["arguments"])
    if previous_profile:
        scopes.add((previous["app"], previous_profile))
for scoped_app, scoped_profile in scopes:
    if inspect_desktops(scoped_app, scoped_profile):
        raise SystemExit("Scoped test desktop still running; complete its stop before launching")

settings = json.loads(settings_path.read_text(encoding="utf-8-sig"))
staged_settings = pathlib.Path(__file__).with_name("matrix-test-settings.json")
if staged_settings.exists():
    # Preserve VM-specific Remote SSH configuration while applying the exact
    # settings declared by the current GUI regression case.
    settings.update(json.loads(staged_settings.read_text(encoding="utf-8-sig")))
    staged_settings.unlink()
settings["window.restoreWindows"] = "none"
if args.native_profile:
    profile_name = "Matrix native tmux"
    settings["terminal.integrated.profiles.linux"] = {
        profile_name: {
            "path": "/usr/bin/tmux",
            "args": ["new-session", "-A", "-s", f"native-handoff-{args.debug_port}"],
        }
    }
    settings["terminal.integrated.defaultProfile.linux"] = profile_name
settings_path.write_text(json.dumps(settings, indent=2), encoding="utf-8")

arguments = [
    "--log=trace",
    f"--user-data-dir={user_data}",
    f"--extensions-dir={extensions}",
    f"--remote-debugging-port={args.debug_port}",
    "--disable-gpu",
    "--disable-updates",
    "--enable-proposed-api",
    "ms-vscode-remote.remote-ssh",
    "--enable-proposed-api",
    "ms-vscode.remote-explorer",
    "--remote",
    "ssh-remote+archsurface-test",
    args.remote_folder,
]
if args.native_profile or args.disable_terminal_sessions:
    arguments.extend([
        "--disable-extension", "codex-local.terminal-sessions-native-first",
        "--disable-extension", "visul.terminal-sessions",
    ])

request = root / "launch-request.json"
request.write_text(
    json.dumps({"app": str(app), "arguments": [str(value) for value in arguments]}, indent=2),
    encoding="utf-8",
)
if args.prepare_only:
    pass
elif args.direct_launch:
    runner = pathlib.Path(__file__).with_name("run-windows-vm-code.py")
    subprocess.run([sys.executable, str(runner)], check=True, timeout=15)
else:
    subprocess.run(
        ["schtasks.exe", "/Run", "/TN", args.launch_task],
        check=True,
        timeout=15,
    )
