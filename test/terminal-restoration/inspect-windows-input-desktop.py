#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""Read desktop/foreground ownership from an interactive pythonw task; no input."""
import argparse
import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import time


def observe():
    user = ctypes.WinDLL('user32', use_last_error=True)
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    pointer = ctypes.c_void_p
    def api(library, name, args, result):
        function = getattr(library, name)
        function.argtypes, function.restype = args, result
        return function
    api(kernel, 'GetCurrentThreadId', [], wintypes.DWORD)
    api(user, 'GetThreadDesktop', [wintypes.DWORD], pointer)
    api(user, 'OpenInputDesktop', [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD], pointer)
    api(user, 'CloseDesktop', [pointer], wintypes.BOOL)
    api(user, 'GetUserObjectInformationW', [pointer, ctypes.c_int, pointer, wintypes.DWORD,
                                         ctypes.POINTER(wintypes.DWORD)], wintypes.BOOL)
    api(user, 'GetForegroundWindow', [], pointer)
    api(user, 'GetWindowTextW', [pointer, wintypes.LPWSTR, ctypes.c_int], ctypes.c_int)
    api(user, 'GetClassNameW', [pointer, wintypes.LPWSTR, ctypes.c_int], ctypes.c_int)
    api(user, 'GetWindowThreadProcessId', [pointer, ctypes.POINTER(wintypes.DWORD)], wintypes.DWORD)
    api(user, 'IsWindowVisible', [pointer], wintypes.BOOL)
    def desktop_name(handle):
        name, needed = ctypes.create_unicode_buffer(256), wintypes.DWORD()
        if not handle or not user.GetUserObjectInformationW(handle, 2, name, ctypes.sizeof(name), ctypes.byref(needed)):
            return {'error': ctypes.get_last_error()}
        return {'name': name.value}
    def window(handle):
        title, kind = ctypes.create_unicode_buffer(512), ctypes.create_unicode_buffer(256)
        pid = wintypes.DWORD()
        thread = user.GetWindowThreadProcessId(handle, ctypes.byref(pid))
        user.GetWindowTextW(handle, title, len(title))
        user.GetClassNameW(handle, kind, len(kind))
        return {'hwnd': handle, 'pid': pid.value, 'thread': thread, 'title': title.value, 'class': kind.value}
    result = {'time': time.time(), 'observer_pid': os.getpid(), 'foreground': window(user.GetForegroundWindow()),
              'thread_desktop': desktop_name(user.GetThreadDesktop(kernel.GetCurrentThreadId()))}
    desktop = user.OpenInputDesktop(0, False, 1)  # DESKTOP_READOBJECTS only.
    try:
        result['input_desktop'] = desktop_name(desktop)
    finally:
        if desktop:
            user.CloseDesktop(desktop)
    windows = []
    callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    @callback_type
    def collect(handle, _):
        if user.IsWindowVisible(handle):
            data = window(handle)
            if data['title']:
                windows.append(data)
        return True
    api(user, 'EnumWindows', [callback_type, wintypes.LPARAM], wintypes.BOOL)
    if not user.EnumWindows(collect, 0):
        raise ctypes.WinError(ctypes.get_last_error())
    result['visible_windows'] = windows
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with args.output.open('x', encoding='utf-8') as output:
        json.dump(observe(), output, indent=2)
