#!/usr/bin/env python3
"""Send real X11 keyboard input to a VS Code window on the test display."""

import argparse
import json
import sys
import time
from Xlib import X, XK, Xatom, display, protocol
from Xlib.ext import xtest


def descendants(window):
    yield window
    for child in window.query_tree().children:
        yield from descendants(child)


def window_name(window):
    try:
        return window.get_wm_name() or ""
    except Exception:
        return ""


parser = argparse.ArgumentParser()
parser.add_argument("--title", default="Code - OSS")
parser.add_argument("--pid", type=int)
parser.add_argument("--require-match", action="store_true")
parser.add_argument("action", choices=("shortcut", "type", "click", "drag"))
parser.add_argument("value")
args = parser.parse_args()

d = display.Display()
pid_atom = d.intern_atom("_NET_WM_PID")
def window_pid(window):
    try:
        prop = window.get_full_property(pid_atom, Xatom.CARDINAL)
        return int(prop.value[0]) if prop and prop.value else None
    except Exception:
        return None

matches = [w for w in descendants(d.screen().root)
           if w.get_attributes().map_state == X.IsViewable and
           ((args.pid is not None and window_pid(w) == args.pid) or
            (args.pid is None and args.title in window_name(w)))]
if matches:
    window = max(matches, key=lambda w: w.get_geometry().width * w.get_geometry().height)
elif args.pid is not None:
    raise SystemExit(f"no viewable X11 window for pid {args.pid}")
elif args.require_match:
    raise SystemExit(f"no viewable X11 window containing title {args.title!r}")
else:
    active = d.screen().root.get_full_property(d.intern_atom("_NET_ACTIVE_WINDOW"), Xatom.WINDOW)
    if not active or not active.value:
        raise SystemExit(f"no viewable X11 window containing title {args.title!r}")
    window = d.create_resource_object("window", int(active.value[0]))
# Ask the window manager to activate the client. Calling set_input_focus on an
# Electron top-level directly is rejected by Openbox with BadMatch and leaves
# XTEST events going to whichever window happened to be active.
def trace_pointer_stage(stage):
    if args.action != 'click':
        return
    active = d.screen().root.get_full_property(d.intern_atom('_NET_ACTIVE_WINDOW'), Xatom.WINDOW)
    windows = []
    for candidate in descendants(d.screen().root):
        try:
            if candidate.get_attributes().map_state == X.IsViewable and window_name(candidate):
                geometry = candidate.get_geometry()
                windows.append({'id': candidate.id, 'title': window_name(candidate),
                                'width': geometry.width, 'height': geometry.height})
        except Exception:
            continue
    print(json.dumps({'x11PointerStage': stage, 'selected': window.id,
                      'active': int(active.value[0]) if active and active.value else None,
                      'requested': args.value, 'windows': windows}), file=sys.stderr)

trace_pointer_stage('before-activation')
active = d.screen().root.get_full_property(d.intern_atom('_NET_ACTIVE_WINDOW'), Xatom.WINDOW)
if not active or not active.value or int(active.value[0]) != window.id:
    # Preserve transient menus when their owning window is already active.
    d.screen().root.send_event(
        protocol.event.ClientMessage(
            window=window,
            client_type=d.intern_atom('_NET_ACTIVE_WINDOW'),
            data=(32, [1, X.CurrentTime, 0, 0, 0]),
        ),
        event_mask=X.SubstructureRedirectMask | X.SubstructureNotifyMask,
    )
d.sync()
time.sleep(.1)
trace_pointer_stage('after-activation')


def keycode(name):
    sym = XK.string_to_keysym(name)
    if not sym:
        raise SystemExit(f"unknown keysym {name!r}")
    return d.keysym_to_keycode(sym)


def press(name):
    xtest.fake_input(d, X.KeyPress, keycode(name))


def release(name):
    xtest.fake_input(d, X.KeyRelease, keycode(name))


if args.action == "drag":
    x1, y1, x2, y2 = (int(float(part)) for part in args.value.split(","))
    window.warp_pointer(x1, y1)
    d.sync()
    xtest.fake_input(d, X.ButtonPress, 1)
    d.sync()
    # Electron's native drag-and-drop recognizer needs a held press plus a
    # threshold-crossing pointer path; a rapid synthetic teleport is treated
    # as a click on some X11 runs.
    time.sleep(.15)
    for step in range(1, 41):
        x = round(x1 + (x2 - x1) * step / 40)
        y = round(y1 + (y2 - y1) * step / 40)
        window.warp_pointer(x, y)
        d.sync()
        time.sleep(.025)
    time.sleep(.25)
    xtest.fake_input(d, X.ButtonRelease, 1)
elif args.action == "click":
    # CDP reports CSS geometry as floating-point values even when X11's
    # effective scale factor is one.  Accept that shared locator format at the
    # OS-input boundary, just as the drag path above already does.
    x, y = (round(float(part)) for part in args.value.split(","))
    window.warp_pointer(x, y)
    d.sync()
    xtest.fake_input(d, X.ButtonPress, 1)
    xtest.fake_input(d, X.ButtonRelease, 1)
elif args.action == "shortcut":
    aliases = {"ctrl": "Control_L", "shift": "Shift_L", "alt": "Alt_L", "meta": "Super_L",
               "enter": "Return", "escape": "Escape", "tab": "Tab", "backspace": "BackSpace",
               "space": "space", "pageup": "Prior", "pagedown": "Next", "end": "End",
               "home": "Home", "left": "Left", "up": "Up", "right": "Right", "down": "Down",
               "insert": "Insert", "delete": "Delete", "f1": "F1"}
    aliases.update({f"f{i}": f"F{i}" for i in range(1, 25)})
    keys = [aliases.get(part.lower(), part) for part in args.value.split("+")]
    for key in keys:
        press(key)
    for key in reversed(keys):
        release(key)
else:
    shifted = set('ABCDEFGHIJKLMNOPQRSTUVWXYZ~!@#$%^&*()_+{}|:"<>?')
    aliases = {
        " ": "space",
        "\n": "Return",
        "!": "exclam",
        '"': "quotedbl",
        "#": "numbersign",
        "$": "dollar",
        "%": "percent",
        "&": "ampersand",
        "'": "apostrophe",
        "(": "parenleft",
        ")": "parenright",
        "*": "asterisk",
        "+": "plus",
        ",": "comma",
        "-": "minus",
        ".": "period",
        "/": "slash",
        ":": "colon",
        ";": "semicolon",
        "<": "less",
        "=": "equal",
        ">": "greater",
        "?": "question",
        "@": "at",
        "[": "bracketleft",
        "\\": "backslash",
        "]": "bracketright",
        "^": "asciicircum",
        "_": "underscore",
        "`": "grave",
        "{": "braceleft",
        "|": "bar",
        "}": "braceright",
        "~": "asciitilde",
    }
    for char in args.value:
        name = aliases.get(char, char.lower() if char.isalpha() else char)
        if char in shifted:
            press("Shift_L")
        press(name)
        release(name)
        if char in shifted:
            release("Shift_L")
        time.sleep(.005)
d.sync()
