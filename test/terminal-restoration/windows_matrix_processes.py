"""Process selection for the isolated Windows GUI test instance."""
import ntpath
import base64
import json
import subprocess


def normalized(path):
    return ntpath.normcase(ntpath.normpath(path))


def profile_from_args(arguments):
    for index, arg in enumerate(arguments):
        if arg.startswith("--user-data-dir="):
            return arg.split("=", 1)[1]
        if arg == "--user-data-dir" and index + 1 < len(arguments):
            return arguments[index + 1]
    return None


def select_desktops(processes, app, profile):
    matches = []
    for process in processes:
        path = process.get("ExecutablePath")
        arguments = process.get("Arguments") or []
        actual_profile = profile_from_args(arguments)
        if (path and normalized(path) == normalized(app)
                and actual_profile and normalized(actual_profile) == normalized(profile)
                and not any(arg.startswith("--type=") or arg == "--type" for arg in arguments)):
            matches.append(process)
    return matches


def windows_arguments(command_line):
    import ctypes
    from ctypes import wintypes
    shell = ctypes.WinDLL("shell32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    shell.CommandLineToArgvW.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(ctypes.c_int)]
    shell.CommandLineToArgvW.restype = ctypes.POINTER(wintypes.LPWSTR)
    kernel.LocalFree.argtypes = [wintypes.HLOCAL]
    kernel.LocalFree.restype = wintypes.HLOCAL
    count = ctypes.c_int()
    argv = shell.CommandLineToArgvW(command_line, ctypes.byref(count))
    if not argv:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        return [argv[index] for index in range(count.value)]
    finally:
        kernel.LocalFree(ctypes.cast(argv, wintypes.HLOCAL))


def inspect_desktops(app, profile):
    name = ntpath.basename(app).replace("'", "''")
    code = ("$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; "
            f"@(Get-CimInstance Win32_Process -Filter \"Name='{name}'\" | "
            "Select-Object ProcessId,ExecutablePath,CommandLine) | ConvertTo-Json -Compress")
    encoded = base64.b64encode(code.encode("utf-16le")).decode()
    output = subprocess.check_output(["powershell.exe", "-NoProfile", "-EncodedCommand", encoded], timeout=20)
    processes = json.loads(output.decode("utf-8-sig").strip() or "[]") or []
    if isinstance(processes, dict):
        processes = [processes]
    for process in processes:
        process["Arguments"] = windows_arguments(process["CommandLine"]) if process.get("CommandLine") else []
    return select_desktops(processes, app, profile)
