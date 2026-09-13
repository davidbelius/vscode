#!/usr/bin/env python3
"""Send real keyboard input from the Windows interactive desktop session."""

import argparse
import base64
import ctypes
from ctypes import wintypes
import json
import os
import pathlib
import sys
import time
import uuid
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from windows_matrix_processes import inspect_desktops


ROOT = pathlib.Path(os.environ["LOCALAPPDATA"]) / "vscode-terminal-restoration-insiders-test"
REQUEST = ROOT / "gui-input-request.json"
RESULT = ROOT / "gui-input-result.json"


def write_request(action: str, value: str, title: str) -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    request_id = str(uuid.uuid4())
    REQUEST.write_text(json.dumps({
        "id": request_id,
        "action": action,
        "value": value,
        "title": title,
        "harness_dir": str(pathlib.Path(__file__).resolve().parent),
    }), encoding="utf-8")
    print(request_id)


def visible_windows():
    user32 = ctypes.windll.user32
    windows = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def callback(hwnd, _):
        if user32.IsWindowVisible(hwnd):
            length = user32.GetWindowTextLengthW(hwnd)
            if length:
                buffer = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, buffer, len(buffer))
                windows.append((hwnd, buffer.value))
        return True

    user32.EnumWindows(callback, 0)
    return windows


def focus_window(title: str, process_id=None):
    matches = [(hwnd, text) for hwnd, text in visible_windows()
               if title.lower() in text.lower()]
    if process_id is not None:
        scoped = []
        for hwnd, text in matches:
            owner = wintypes.DWORD()
            ctypes.windll.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
            if owner.value == process_id:
                scoped.append((hwnd, text))
        matches = scoped
    if not matches:
        raise RuntimeError(f"no visible window contains title {title!r}")
    user32 = ctypes.windll.user32
    foreground = user32.GetForegroundWindow()
    hwnd, text = next(((handle, caption) for handle, caption in matches
                       if handle == foreground), matches[0])
    # Keep transient UI such as the Command Palette or a rename input intact.
    # Re-focusing an already active window via an Alt pulse can dismiss it.
    if hwnd == foreground:
        return hwnd, text
    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    # Try the non-disruptive transition first. An Alt pulse is a last resort:
    # issuing one before every separately scheduled key request dismisses
    # transient UI such as the Command Palette.
    if not user32.SetForegroundWindow(hwnd):
        user32.keybd_event(0x12, 0, 0, 0)
        user32.keybd_event(0x12, 0, 2, 0)
        if not user32.SetForegroundWindow(hwnd):
            raise RuntimeError(f"SetForegroundWindow failed for {text!r}")
    time.sleep(0.15)
    return hwnd, text


VK = {
    "ctrl": 0x11,
    "shift": 0x10,
    "alt": 0x12,
    "meta": 0x5B,
    "enter": 0x0D,
    "escape": 0x1B,
    "tab": 0x09,
    "backspace": 0x08,
    "space": 0x20,
    "pageup": 0x21,
    "pagedown": 0x22,
    "end": 0x23,
    "home": 0x24,
    "left": 0x25,
    "up": 0x26,
    "right": 0x27,
    "down": 0x28,
    "insert": 0x2D,
    "delete": 0x2E,
}
VK.update({chr(code).lower(): code for code in range(0x41, 0x5B)})
VK.update({str(digit): 0x30 + digit for digit in range(10)})
VK.update({f"f{number}": 0x6F + number for number in range(1, 25)})
# Dedicated navigation keys use the extended-key flag (not numeric-keypad
# interpretation). https://learn.microsoft.com/windows/win32/api/winuser/ns-winuser-keybdinput
EXTENDED_KEYS = {VK[name] for name in ('pageup', 'pagedown', 'end', 'home',
                                     'left', 'up', 'right', 'down', 'insert', 'delete', 'meta')}


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD),
                ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD),
                ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))]


class INPUT_UNION(ctypes.Union):
    class MOUSEINPUT(ctypes.Structure):
        _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG),
                    ("mouseData", wintypes.DWORD), ("dwFlags", wintypes.DWORD),
                    ("time", wintypes.DWORD),
                    ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))]

    _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("union", INPUT_UNION)]


def send_key(vk=0, scan=0, flags=0):
    event = INPUT(type=1, union=INPUT_UNION(
        ki=KEYBDINPUT(vk, scan, flags, 0, None)))
    if ctypes.windll.user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(event)) != 1:
        raise ctypes.WinError()


def shortcut(value: str):
    keys = []
    for name in value.lower().split("+"):
        if name not in VK:
            raise ValueError(f"unsupported shortcut key {name!r}")
        keys.append(VK[name])
    pressed = []
    try:
        for key in keys:
            flags = 1 if key in EXTENDED_KEYS else 0
            send_key(vk=key, flags=flags)
            pressed.append((key, flags))
    finally:
        for key, flags in reversed(pressed):
            send_key(vk=key, flags=flags | 2)


def type_text(value: str):
    for char in value:
        code = ord(char)
        send_key(scan=code, flags=4)  # KEYEVENTF_UNICODE
        send_key(scan=code, flags=4 | 2)


def send_mouse(x: int, y: int, flags: int):
    width = ctypes.windll.user32.GetSystemMetrics(0) - 1
    height = ctypes.windll.user32.GetSystemMetrics(1) - 1
    event = INPUT(type=0, union=INPUT_UNION(
        mi=INPUT_UNION.MOUSEINPUT(round(x * 65535 / width),
                                  round(y * 65535 / height), 0,
                                  flags | 0x0001 | 0x8000, 0, None)))
    if ctypes.windll.user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(event)) != 1:
        raise ctypes.WinError()


def drag(value: str, hwnd):
    x1, y1, x2, y2 = (int(float(part)) for part in value.split(","))
    origin = wintypes.POINT(0, 0)
    if not ctypes.windll.user32.ClientToScreen(hwnd, ctypes.byref(origin)):
        raise ctypes.WinError()
    x1 += origin.x
    x2 += origin.x
    y1 += origin.y
    y2 += origin.y
    send_mouse(x1, y1, 0x0001)
    send_mouse(x1, y1, 0x0002)
    for step in range(1, 16):
        send_mouse(round(x1 + (x2 - x1) * step / 15),
                   round(y1 + (y2 - y1) * step / 15), 0x0001)
        time.sleep(.03)
    send_mouse(x2, y2, 0x0004)


def click(value: str, hwnd):
    client_x, client_y = (int(float(part)) for part in value.split(","))
    origin = wintypes.POINT(0, 0)
    if not ctypes.windll.user32.ClientToScreen(hwnd, ctypes.byref(origin)):
        raise ctypes.WinError()
    x = client_x + origin.x
    y = client_y + origin.y
    # Foreground ownership does not imply an unobstructed point: an unrelated
    # topmost window can cover our target while VS Code still has keyboard focus.
    # Refuse before sending even a mouse move, not merely after the click.
    hit = ctypes.windll.user32.WindowFromPoint(wintypes.POINT(x, y))
    root = ctypes.windll.user32.GetAncestor(hit, 2) if hit else 0
    if root != hwnd:
        title = ctypes.create_unicode_buffer(512)
        if root:
            ctypes.windll.user32.GetWindowTextW(root, title, len(title))
        raise RuntimeError(f'Mouse target is occluded: expected window {hwnd}, '
                           f'found {root} ({title.value!r}) at {x},{y}; no input sent')
    send_mouse(x, y, 0x0001)
    time.sleep(0.05)
    send_mouse(x, y, 0x0002)
    time.sleep(0.05)
    send_mouse(x, y, 0x0004)
    time.sleep(0.05)
    cursor = wintypes.POINT()
    ctypes.windll.user32.GetCursorPos(ctypes.byref(cursor))
    client = wintypes.RECT()
    window = wintypes.RECT()
    ctypes.windll.user32.GetClientRect(hwnd, ctypes.byref(client))
    ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(window))
    hit_hwnd = ctypes.windll.user32.WindowFromPoint(cursor)
    hit_root = ctypes.windll.user32.GetAncestor(hit_hwnd, 2) if hit_hwnd else 0
    def describe_window(handle):
        title = ctypes.create_unicode_buffer(512)
        cls = ctypes.create_unicode_buffer(256)
        ctypes.windll.user32.GetWindowTextW(handle, title, len(title))
        ctypes.windll.user32.GetClassNameW(handle, cls, len(cls))
        return {"handle": int(handle or 0), "title": title.value, "class": cls.value}
    return {
        "requestedClient": [client_x, client_y],
        "clientOrigin": [origin.x, origin.y],
        "screenTarget": [x, y],
        "cursor": [cursor.x, cursor.y],
        "clientRect": [client.left, client.top, client.right, client.bottom],
        "windowRect": [window.left, window.top, window.right, window.bottom],
        "screenMetrics": [ctypes.windll.user32.GetSystemMetrics(0), ctypes.windll.user32.GetSystemMetrics(1)],
        "dpi": getattr(ctypes.windll.user32, "GetDpiForWindow", lambda _hwnd: 96)(hwnd),
        "targetWindow": describe_window(hwnd),
        "windowAtCursor": describe_window(hit_hwnd),
        "rootAtCursor": describe_window(hit_root),
    }


def hover(value: str, hwnd):
    """Move the real desktop pointer to a client-relative location without clicking."""
    client_x, client_y = (int(float(part)) for part in value.split(","))
    origin = wintypes.POINT(0, 0)
    if not ctypes.windll.user32.ClientToScreen(hwnd, ctypes.byref(origin)):
        raise ctypes.WinError()
    send_mouse(client_x + origin.x, client_y + origin.y, 0)
    # VS Code status hovers use a short display delay. Keep the pointer stable
    # long enough for the native hover widget to appear before the result is
    # returned to the controller.
    time.sleep(0.8)


def replace_input(value: str, hwnd):
    """Click the inspected input and replace its text in one desktop request."""
    payload = json.loads(value)
    x, y, text = payload["x"], payload["y"], payload["text"]
    if not isinstance(x, (int, float)) or not isinstance(y, (int, float)) or not isinstance(text, str):
        raise ValueError("replace_input requires numeric x/y and string text")
    pointer = click(f"{x},{y}", hwnd)
    shortcut("ctrl+a")
    type_text(text)
    return pointer


def crash_desktop(value: str):
    """Force only the captured desktop tree via keyboard input in Windows Run."""
    token = json.loads(base64.b64decode(value))
    pid = token["pid"]
    if type(pid) is not int or pid <= 0:
        raise ValueError("invalid captured desktop PID")
    matches = inspect_desktops(token["app"], token["profile"])
    if len(matches) != 1 or matches[0]["ProcessId"] != pid:
        raise RuntimeError("captured executable/profile no longer identifies exactly one desktop")
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
    kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel.WaitForSingleObject.restype = wintypes.DWORD
    kernel.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    handle = kernel.OpenProcess(0x1000 | 0x100000, False, pid)
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        times = [wintypes.FILETIME() for _ in range(4)]
        if not kernel.GetProcessTimes(handle, *(ctypes.byref(t) for t in times)):
            raise ctypes.WinError(ctypes.get_last_error())
        created = (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime
        if created != token["created"]:
            raise RuntimeError("captured PID was reused; refusing to signal it")
        _, caption = focus_window("", process_id=pid)
        shortcut("meta+r")
        for _ in range(60):
            foreground = ctypes.windll.user32.GetForegroundWindow()
            title = ctypes.create_unicode_buffer(256)
            cls = ctypes.create_unicode_buffer(256)
            ctypes.windll.user32.GetWindowTextW(foreground, title, len(title))
            ctypes.windll.user32.GetClassNameW(foreground, cls, len(cls))
            if cls.value == "#32770" and title.value.casefold() in {"run", "ausführen"}:
                break
            time.sleep(.05)
        else:
            raise RuntimeError("Windows Run dialog did not become foreground")
        shortcut("ctrl+a")
        executable = str(pathlib.Path(os.environ["SystemRoot"]) / "System32" / "taskkill.exe")
        type_text(f'"{executable}" /PID {pid} /T /F')
        shortcut("enter")
        if kernel.WaitForSingleObject(handle, 10000) != 0:
            raise RuntimeError("GUI-issued force-stop did not terminate the captured desktop")
        exit_code = wintypes.DWORD()
        if not kernel.GetExitCodeProcess(handle, ctypes.byref(exit_code)):
            raise ctypes.WinError(ctypes.get_last_error())
        return {"window": caption, "pid": pid, "created": created,
                "exitCode": exit_code.value, "method": "native-run-taskkill"}
    finally:
        kernel.CloseHandle(handle)


def inspect_window(title):
    """Observe one visible window without activation, pointer motion or input."""
    matches = [(hwnd, text) for hwnd, text in visible_windows() if text == title]
    if len(matches) != 1:
        raise RuntimeError(f'Expected one visible window with exact title {title!r}, found {len(matches)}')
    hwnd, caption = matches[0]
    user = ctypes.windll.user32
    owner = wintypes.DWORD()
    user.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
    origin, client, window = wintypes.POINT(), wintypes.RECT(), wintypes.RECT()
    if not (user.ClientToScreen(hwnd, ctypes.byref(origin)) and
            user.GetClientRect(hwnd, ctypes.byref(client)) and
            user.GetWindowRect(hwnd, ctypes.byref(window))):
        raise ctypes.WinError()
    return {'hwnd': hwnd, 'title': caption, 'clientOrigin': [origin.x, origin.y],
            'clientRect': [client.left, client.top, client.right, client.bottom],
            'windowRect': [window.left, window.top, window.right, window.bottom],
            'foreground': user.GetForegroundWindow(), 'pid': owner.value,
            'minimized': bool(user.IsIconic(hwnd)),
            'hung': bool(user.IsHungAppWindow(hwnd))}


def execute_request() -> None:
    request = json.loads(REQUEST.read_text(encoding="utf-8-sig"))
    result = {"id": request["id"], "ok": False}
    try:
        if request['action'] == 'inspect_window':
            result['geometry'] = inspect_window(request['value'])
            result['ok'] = True
            return
        if request["action"] == "capture_os":
            from windows_window_capture import capture_request
            result["capture"] = capture_request(request["value"], ROOT)
            result["ok"] = True
            return
        if request["action"] == "crash":
            result["lifecycle"] = crash_desktop(request["value"])
            result["ok"] = True
            return
        window_title = request.get("title") or "Visual Studio Code"
        hwnd, caption = focus_window(window_title)
        result["window"] = caption
        if request["action"] == "shortcut":
            shortcut(request["value"])
        elif request["action"] == "type":
            type_text(request["value"])
        elif request["action"] == "drag":
            drag(request["value"], hwnd)
        elif request["action"] == "click":
            result["pointer"] = click(request["value"], hwnd)
        elif request["action"] == "hover":
            hover(request["value"], hwnd)
        elif request["action"] == "replace_input":
            result["pointer"] = replace_input(request["value"], hwnd)
        else:
            raise ValueError(f"unsupported action {request['action']!r}")
        time.sleep(0.1)
        result["ok"] = True
    except Exception as error:  # result is consumed by the controlling harness
        result["error"] = repr(error)
    finally:
        RESULT.write_text(json.dumps(result), encoding="utf-8")
        if request["action"] == "crash":
            with (ROOT / "gui-lifecycle-events.jsonl").open("a", encoding="utf-8") as log:
                log.write(json.dumps({"time": time.time(), **result}) + "\n")


def serve_requests(idle_seconds: float = 300) -> None:
    """Process successive requests in one interactive desktop process.

    Starting a Task Scheduler process for every key chord can briefly change
    Windows foreground ownership between the chords that form one user action.
    Keeping this worker alive preserves Command Palette and dialog focus.
    """
    last_id = None
    idle_deadline = time.monotonic() + idle_seconds
    while time.monotonic() < idle_deadline:
        try:
            request = json.loads(REQUEST.read_text(encoding="utf-8-sig"))
            request_id = request.get("id")
            if request.get("harness_dir", str(pathlib.Path(__file__).resolve().parent)) != str(pathlib.Path(__file__).resolve().parent):
                request_id = None
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            request_id = None
        if request_id and request_id != last_id:
            execute_request()
            last_id = request_id
            idle_deadline = time.monotonic() + idle_seconds
        time.sleep(0.02)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", action="store_true")
    parser.add_argument("--request-b64")
    parser.add_argument("--read-result", action="store_true")
    parser.add_argument("action", nargs="?")
    parser.add_argument("value", nargs="?")
    parser.add_argument("title", nargs="?", default="Visual Studio Code")
    args = parser.parse_args()
    if args.read_result:
        # Use the same profile root as the writer. cmd.exe's `type` treats
        # unquoted forward-slash Windows paths as switches, not filenames.
        print(RESULT.read_text(encoding="utf-8-sig"))
    elif args.request_b64:
        try:
            payload = json.loads(base64.b64decode(args.request_b64).decode("utf-8"))
            action = payload["action"]
            value = payload["value"]
            title = payload.get("title") or "Visual Studio Code"
        except (ValueError, KeyError, TypeError) as error:
            parser.error(f"invalid --request-b64 payload: {error}")
        write_request(action, value, title)
    elif args.request:
        if not args.action or args.value is None:
            parser.error("--request requires ACTION VALUE [TITLE]")
        write_request(args.action, args.value, args.title)
    else:
        serve_requests()


if __name__ == "__main__":
    main()
