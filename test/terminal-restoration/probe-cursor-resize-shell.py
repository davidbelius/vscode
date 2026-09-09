#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
"""Diagnosis only: replay observed terminal sizes against an isolated Bash PTY.

No VS Code, tmux, user shell startup files or existing process is modified.
This supplemental boundary probe does not replace the native GUI regression.
JSON escapes all control bytes and records only the controlled prompt output.
"""
import argparse
import errno
import fcntl
import json
import os
from pathlib import Path
import pty
import select
import signal
import struct
import termios
import time


PROMPT = '[vscode-patch-agent@archsurface workspace]$ '


def read_for(fd, seconds):
    end, data = time.monotonic() + seconds, bytearray()
    while time.monotonic() < end:
        if select.select([fd], [], [], max(0, end - time.monotonic()))[0]:
            try:
                chunk = os.read(fd, 65536)
            except OSError as error:
                if error.errno == errno.EIO:
                    break
                raise
            if not chunk:
                break
            data.extend(chunk)
    return bytes(data)


def resize(fd, cols):
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack('HHHH', 14, cols, 0, 0))


def probe(name, initial, widths, delay, markers, args):
    pid, fd = pty.fork()
    if pid == 0:
        base_prompt = r'[\u@\h \W]\$ ' if args.expanded else PROMPT
        prompt = ('\\[\x1b]633;A\x07\\]' + base_prompt + '\\[\x1b]633;B\x07\\]') if markers else base_prompt
        shell_args = ['bash', '--noprofile', '--norc', '-i']
        if args.shell_integration:
            shell_args = ['bash', '--noprofile', '--init-file', str(args.shell_integration), '-i']
        if args.cwd:
            os.chdir(args.cwd)
        environment = {
            'PATH': '/usr/bin:/bin', 'TERM': 'xterm-256color',
            'TERM_PROGRAM': 'vscode',
            'LANG': args.locale, 'LC_ALL': args.locale,
            'PS1': prompt, 'PS2': '> ', 'HISTFILE': '/dev/null',
        }
        if args.readline_dir:
            environment['LD_LIBRARY_PATH'] = str(args.readline_dir)
        os.execve('/bin/bash', shell_args, environment)
    try:
        resize(fd, initial)
        startup = read_for(fd, .15)
        if PROMPT.encode() not in startup:
            raise RuntimeError('Controlled Bash prompt did not become ready')
        loaded_readline = sorted({line.split()[-1] for line in Path(f'/proc/{pid}/maps').read_text().splitlines()
                                  if '/libreadline.so.' in line})
        for width in widths:
            resize(fd, width)
            if delay:
                time.sleep(delay)
        output = read_for(fd, .15)
        return {'case': name, 'initial_cols': initial, 'resize_cols': widths,
                'delay_seconds': delay, 'osc633_markers': markers,
                'expanded_prompt': args.expanded,
                'locale': args.locale,
                'loaded_readline': loaded_readline,
                'shell_integration': str(args.shell_integration) if args.shell_integration else None,
                'prompt_length': len(PROMPT), 'output': output.decode('utf-8', 'replace'),
                'backspaces': output.count(b'\x08'), 'gui_acceptance': False}
    finally:
        # This probe owns exactly this child. Closing its controlling PTY also
        # sends SIGHUP; no user shells or shared tmux server are involved.
        os.close(fd)
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        os.waitpid(pid, 0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--expanded', action='store_true')
    parser.add_argument('--cwd', type=Path)
    parser.add_argument('--shell-integration', type=Path)
    parser.add_argument('--locale', default='C')
    parser.add_argument('--readline-dir', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    # Exclusive creation preserves every attempted control; no overwritten result.
    with args.output.open('x') as record:
        for markers in ((False,) if args.shell_integration else (False, True)):
            for delay in (0, .0001, .001, .05):
                for name, initial, widths in (
                    ('remote-observed', 91, [85, 43, 75]),
                    ('local-observed', 95, [89, 45, 79]),
                    ('remote-no-transient-wrap', 91, [85, 75]),
                ):
                    result = json.dumps(probe(name, initial, widths, delay, markers, args))
                    record.write(result + '\n')
                    record.flush()
                    print(result, flush=True)
