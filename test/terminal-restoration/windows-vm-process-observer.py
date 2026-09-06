#!/usr/bin/env python3
"""Observe the exact matrix desktop lifetime; never signal or stop a process."""
import argparse
import base64
import ctypes
from ctypes import wintypes
import json
import os
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from windows_matrix_processes import inspect_desktops, profile_from_args

parser = argparse.ArgumentParser()
parser.add_argument("mode", choices=("capture", "wait"))
parser.add_argument("token", nargs="?")
parser.add_argument("--allow-missing", action="store_true")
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
    request_path = root / "launch-request.json"
    if not request_path.exists() and args.allow_missing:
        print("none")
        raise SystemExit(0)
    request = json.loads(request_path.read_text(encoding="utf-8"))
    app = request["app"]
    profile = profile_from_args(request["arguments"])
    if not profile:
        raise SystemExit("Matrix launch request has no isolated profile")
    matches = inspect_desktops(app, profile)
    if not matches and args.allow_missing:
        print("none")
        raise SystemExit(0)
    if len(matches) != 1:
        raise SystemExit(f"Expected exactly one scoped matrix desktop, found {len(matches)}")
    pid = matches[0]["ProcessId"]
    handle = kernel.OpenProcess(0x1000 | 0x100000, False, pid)
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        token = {"pid": pid, "created": creation(handle), "app": app, "profile": profile}
        print(base64.b64encode(json.dumps(token).encode()).decode())
    finally:
        kernel.CloseHandle(handle)
else:
    if args.token == "none":
        print("PASS: no scoped desktop was running")
        raise SystemExit(0)
    token = json.loads(base64.b64decode(args.token))
    handle = kernel.OpenProcess(0x1000 | 0x100000, False, token["pid"])
    if not handle:
        if ctypes.get_last_error() != 87:  # ERROR_INVALID_PARAMETER: exited PID
            raise ctypes.WinError(ctypes.get_last_error())
    else:
        try:
            if creation(handle) == token["created"] and kernel.WaitForSingleObject(handle, 60000) != 0:
                raise SystemExit("Original desktop did not exit within 60s")
        finally:
            kernel.CloseHandle(handle)
    print("PASS: original desktop exited")
