# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""Read-only OS pixels from an already foreground, identity-checked test window."""
import base64
import ctypes
from ctypes import wintypes
import hashlib
import json
from pathlib import Path
import struct
import time
import uuid
import zlib

from windows_matrix_processes import normalized


def decode_scope(value):
    try:
        scope = json.loads(base64.b64decode(value, validate=True))
        if (not isinstance(scope, dict) or type(scope.get('pid')) is not int or scope['pid'] <= 0
                or type(scope.get('created')) is not int or scope['created'] <= 0
                or not all(isinstance(scope.get(key), str) and scope[key] for key in ('app', 'profile'))):
            raise ValueError('Incomplete desktop identity')
        return scope
    except (ValueError, TypeError, KeyError) as error:
        raise ValueError('Invalid captured desktop identity') from error


def encode_png(width, height, bgra):
    if (width <= 0 or height <= 0 or width > 8192 or height > 8192
            or len(bgra) != width * height * 4):
        raise ValueError('Invalid or oversized screen pixel buffer')
    scanlines = bytearray()
    for y in range(height):
        row = bgra[y * width * 4:(y + 1) * width * 4]
        rgb = bytearray(width * 3)
        rgb[0::3], rgb[1::3], rgb[2::3] = row[2::4], row[1::4], row[0::4]
        scanlines.append(0)  # PNG filter: none
        scanlines.extend(rgb)
    def chunk(kind, payload):
        return struct.pack('>I', len(payload)) + kind + payload + struct.pack('>I', zlib.crc32(kind + payload))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(scanlines)) + chunk(b'IEND', b''))


def capture_foreground(scope):
    """Do not focus, restore, resize, redraw, or send input to the window."""
    user = ctypes.WinDLL('user32', use_last_error=True)
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    gdi = ctypes.WinDLL('gdi32', use_last_error=True)
    pointer = ctypes.c_void_p
    def api(library, name, args, result):
        function = getattr(library, name)
        function.argtypes, function.restype = args, result
        return function
    api(kernel, 'OpenProcess', [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD], pointer)
    api(kernel, 'CloseHandle', [pointer], wintypes.BOOL)
    api(kernel, 'GetProcessTimes', [pointer] + [ctypes.POINTER(wintypes.FILETIME)] * 4, wintypes.BOOL)
    api(kernel, 'QueryFullProcessImageNameW', [pointer, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)], wintypes.BOOL)
    api(user, 'SetThreadDpiAwarenessContext', [pointer], pointer)
    api(user, 'GetForegroundWindow', [], pointer)
    api(user, 'GetWindowThreadProcessId', [pointer, ctypes.POINTER(wintypes.DWORD)], wintypes.DWORD)
    api(user, 'GetClientRect', [pointer, ctypes.POINTER(wintypes.RECT)], wintypes.BOOL)
    api(user, 'ClientToScreen', [pointer, ctypes.POINTER(wintypes.POINT)], wintypes.BOOL)
    api(user, 'GetDC', [pointer], pointer)
    api(user, 'ReleaseDC', [pointer, pointer], ctypes.c_int)
    api(gdi, 'CreateCompatibleDC', [pointer], pointer)
    api(gdi, 'CreateCompatibleBitmap', [pointer, ctypes.c_int, ctypes.c_int], pointer)
    api(gdi, 'SelectObject', [pointer, pointer], pointer)
    api(gdi, 'DeleteObject', [pointer], wintypes.BOOL)
    api(gdi, 'DeleteDC', [pointer], wintypes.BOOL)
    api(gdi, 'BitBlt', [pointer, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                      pointer, ctypes.c_int, ctypes.c_int, wintypes.DWORD], wintypes.BOOL)
    api(gdi, 'GetDIBits', [pointer, pointer, wintypes.UINT, wintypes.UINT, pointer, pointer, wintypes.UINT], ctypes.c_int)
    process = kernel.OpenProcess(0x1000, False, scope['pid'])
    if not process:
        raise ctypes.WinError(ctypes.get_last_error())
    old_dpi = screen = memory = bitmap = selected = None
    try:
        times = [wintypes.FILETIME() for _ in range(4)]
        if not kernel.GetProcessTimes(process, *(ctypes.byref(item) for item in times)):
            raise ctypes.WinError(ctypes.get_last_error())
        created = (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime
        path = ctypes.create_unicode_buffer(32768); size = wintypes.DWORD(len(path))
        if not kernel.QueryFullProcessImageNameW(process, 0, path, ctypes.byref(size)):
            raise ctypes.WinError(ctypes.get_last_error())
        if created != scope['created'] or normalized(path.value) != normalized(scope['app']):
            raise RuntimeError('Captured desktop identity changed; refusing screen capture')
        hwnd = user.GetForegroundWindow(); owner = wintypes.DWORD()
        user.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if owner.value != scope['pid']:
            raise RuntimeError('Test desktop is not foreground; refusing to activate or capture another window')
        old_dpi = user.SetThreadDpiAwarenessContext(pointer(-4))  # Physical pixels, this thread only.
        if not old_dpi:
            raise ctypes.WinError(ctypes.get_last_error())
        rect = wintypes.RECT(); origin = wintypes.POINT(0, 0)
        if not user.GetClientRect(hwnd, ctypes.byref(rect)) or not user.ClientToScreen(hwnd, ctypes.byref(origin)):
            raise ctypes.WinError(ctypes.get_last_error())
        width, height = rect.right - rect.left, rect.bottom - rect.top
        if not (0 < width <= 8192 and 0 < height <= 8192):
            raise RuntimeError('Invalid capture dimensions')
        screen = user.GetDC(None)
        memory = gdi.CreateCompatibleDC(screen) if screen else None
        bitmap = gdi.CreateCompatibleBitmap(screen, width, height) if memory else None
        if not bitmap:
            raise ctypes.WinError(ctypes.get_last_error())
        selected = gdi.SelectObject(memory, bitmap)
        if not selected or selected == pointer(-1).value:
            selected = None
            raise ctypes.WinError(ctypes.get_last_error())
        if not gdi.BitBlt(memory, 0, 0, width, height, screen, origin.x, origin.y, 0x00CC0020):
            raise ctypes.WinError(ctypes.get_last_error())
        gdi.SelectObject(memory, selected); selected = None
        info = ctypes.create_string_buffer(struct.pack('<IiiHHIIiiII', 40, width, -height, 1, 32, 0, width * height * 4, 0, 0, 0, 0))
        pixels = ctypes.create_string_buffer(width * height * 4)
        if gdi.GetDIBits(screen, bitmap, 0, height, pixels, info, 0) != height:
            raise ctypes.WinError(ctypes.get_last_error())
        if user.GetForegroundWindow() != hwnd:
            raise RuntimeError('Foreground changed during capture; discard this sample')
        return {'pid': scope['pid'], 'created': created, 'width': width, 'height': height,
                'origin': [origin.x, origin.y], 'method': 'os-screen-bitblt-no-focus',
                'png': encode_png(width, height, pixels.raw)}
    finally:
        if selected: gdi.SelectObject(memory, selected)
        if bitmap: gdi.DeleteObject(bitmap)
        if memory: gdi.DeleteDC(memory)
        if screen: user.ReleaseDC(None, screen)
        if old_dpi: user.SetThreadDpiAwarenessContext(old_dpi)
        kernel.CloseHandle(process)


def capture_request(value, root):
    result = capture_foreground(decode_scope(value))
    png = result.pop('png')
    directory = Path(root) / 'screen-captures'
    directory.mkdir(exist_ok=True)
    path = directory / (uuid.uuid4().hex + '.png')
    with path.open('xb') as stream:
        stream.write(png)
    return {**result, 'path': str(path), 'sha256': hashlib.sha256(png).hexdigest(),
            'time': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
