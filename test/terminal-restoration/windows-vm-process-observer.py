#!/usr/bin/env python3
"""Observe the exact matrix desktop lifetime; never signal or stop a process."""
import argparse
import base64
import ctypes
from ctypes import wintypes
import json
import ntpath
import os
import pathlib
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument("mode", choices=("capture", "wait"))
parser.add_argument("token", nargs="?")
args = parser.parse_args()
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel.OpenProcess.restype = wintypes.HANDLE
kernel.CloseHandle.argtypes = [wintypes.HANDLE]
kernel.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
kernel.WaitForSingleObject.restype = wintypes.DWORD

def creation(handle):
    times = [wintypes.FILETIME() for _ in range(4)]
    if not kernel.GetProcessTimes(handle, *(ctypes.byref(t) for t in times)):
        raise ctypes.WinError(ctypes.get_last_error())
    return (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime

if args.mode == "capture":
    root = pathlib.Path(os.environ["LOCALAPPDATA"]) / "vscode-terminal-restoration-insiders-test"
    request = json.loads((root / "launch-request.json").read_text(encoding="utf-8"))
    app = ntpath.normcase(ntpath.normpath(request["app"]))
    profile_arg = next(a for a in request["arguments"] if a.startswith("--user-data-dir="))
    profile = profile_arg.split("=", 1)[1].lower().replace("/", "\\")
    name = ntpath.basename(app).replace("'", "''")
    code = f"@(Get-CimInstance Win32_Process -Filter \"Name='{name}'\" | Select-Object ProcessId,ExecutablePath,CommandLine) | ConvertTo-Json -Compress"
    encoded = base64.b64encode(code.encode("utf-16le")).decode()
    output = subprocess.check_output(["powershell.exe", "-NoProfile", "-EncodedCommand", encoded], timeout=20)
    candidates = json.loads(output.decode("utf-8-sig"))
    if isinstance(candidates, dict):
        candidates = [candidates]
    matches = [p for p in candidates or []
               if ntpath.normcase(ntpath.normpath(p.get("ExecutablePath") or "")) == app
               and " --type=" not in (p.get("CommandLine") or "")
               and profile in (p.get("CommandLine") or "").lower().replace("/", "\\")]
    if len(matches) != 1:
        raise SystemExit(f"Expected exactly one scoped matrix desktop, found {len(matches)}")
    pid = matches[0]["ProcessId"]
    handle = kernel.OpenProcess(0x1000 | 0x100000, False, pid)
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        token = {"pid": pid, "created": creation(handle)}
        print(base64.b64encode(json.dumps(token).encode()).decode())
    finally:
        kernel.CloseHandle(handle)
else:
    token = json.loads(base64.b64decode(args.token))
    handle = kernel.OpenProcess(0x1000 | 0x100000, False, token["pid"])
    if not handle:
        if ctypes.get_last_error() != 87:  # ERROR_INVALID_PARAMETER: exited PID
            raise ctypes.WinError(ctypes.get_last_error())
    else:
        try:
            if creation(handle) == token["created"] and kernel.WaitForSingleObject(handle, 60000) != 0:
                raise SystemExit("Original desktop did not complete normal GUI shutdown within 60s")
        finally:
            kernel.CloseHandle(handle)
    print("PASS: original desktop exited normally")
