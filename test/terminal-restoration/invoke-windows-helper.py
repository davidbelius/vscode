#!/usr/bin/env python3
"""Invoke a checksum-pinned Windows helper using data, not nested shell source."""
import argparse
import json
from pathlib import Path, PureWindowsPath
import re
import sys
import subprocess

from harness_runtime import InfrastructureError, digest, load_config, powershell_arguments, ps_quote


def forward(stream, data):
    if data:
        stream.buffer.write(data)
        stream.buffer.flush()


def powershell(lane, code, timeout=60):
    """Retain original streams, including success diagnostics and partial timeouts."""
    try:
        result = subprocess.run(powershell_arguments(lane, code), timeout=timeout,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except subprocess.TimeoutExpired as error:
        forward(sys.stdout, error.stdout)
        forward(sys.stderr, error.stderr)
        raise InfrastructureError('Observation timed out; remote task state is unknown; no automatic retry') from error
    forward(sys.stdout, result.stdout)
    forward(sys.stderr, result.stderr)
    if result.returncode:
        raise InfrastructureError(f'Windows helper transport exited with code {result.returncode}; no automatic retry')
    return ''


def checked_path(path):
    if (not isinstance(path, str) or not PureWindowsPath(path).is_absolute()
            or not re.match(r'^[A-Za-z]:[/\\]', path)
            or any(char in path for char in '\r\n\0')):
        raise ValueError('Require an absolute Windows file path, without environment expansion')
    return path


def checked_checksum(checksum):
    if not isinstance(checksum, str) or not re.fullmatch(r'[a-f0-9]{64}', checksum):
        raise ValueError('Require the exact helper SHA256')
    return checksum


def literal(value, depth=0):
    if depth > 8:
        raise ValueError('Parameter nesting exceeds the supported depth')
    if isinstance(value, bool):
        return '$true' if value else '$false'
    if isinstance(value, int) and -(2 ** 31) <= value < 2 ** 31:
        return str(value)
    if isinstance(value, str) and not any(char in value for char in '\r\n\0'):
        return ps_quote(value)
    if isinstance(value, dict):
        entries = []
        for name, item in value.items():
            if not isinstance(name, str) or not name or any(char in name for char in '\r\n\0'):
                raise ValueError('Hashtable keys must be nonempty single-line strings')
            entries.append(f'{ps_quote(name)} = {literal(item, depth + 1)}')
        return '@{ ' + '; '.join(entries) + ' }'
    raise ValueError('Parameter values must be strings, booleans, Int32 integers or literal hashtables')


def invocation(request):
    if not isinstance(request, dict) or set(request) != {'script', 'sha256', 'parameters', 'dependencies'}:
        raise ValueError('Require script, sha256, parameters and explicit dependencies only')
    script = checked_path(request['script'])
    if PureWindowsPath(script).suffix.lower() != '.ps1':
        raise ValueError('Require a Windows .ps1 entry point')
    checksum = checked_checksum(request['sha256'])
    if not isinstance(request['dependencies'], list):
        raise ValueError('Dependencies must be an explicit list (empty for standalone helpers)')
    guards = []
    seen = {str(PureWindowsPath(script)).lower()}
    for dependency in request['dependencies']:
        if not isinstance(dependency, dict) or set(dependency) != {'path', 'sha256'}:
            raise ValueError('Each dependency requires path and sha256 only')
        path = checked_path(dependency['path'])
        pin = checked_checksum(dependency['sha256'])
        normalized = str(PureWindowsPath(path)).lower()
        if normalized in seen:
            raise ValueError('Duplicate helper/dependency path')
        seen.add(normalized)
        guards.append(
            f'$dependency = {ps_quote(path)}\n'
            'if (!(Test-Path -LiteralPath $dependency -PathType Leaf)) { throw "Pinned Windows dependency is missing" }\n'
            f'if ((Get-FileHash -LiteralPath $dependency -Algorithm SHA256).Hash.ToLower() -ne {ps_quote(pin)}) '
            '{ throw "Pinned Windows dependency checksum mismatch" }\n'
        )
    parameters = request['parameters']
    if not isinstance(parameters, dict):
        raise ValueError('Parameters must be a JSON object')
    entries = []
    for name, value in parameters.items():
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9]*', name):
            raise ValueError('Require literal PowerShell parameter names')
        entries.append(f'{ps_quote(name)} = {literal(value)}')
    return (
        f'$helper = {ps_quote(script)}\n'
        'if (!(Test-Path -LiteralPath $helper -PathType Leaf)) { throw "Pinned Windows helper is missing" }\n'
        f'if ((Get-FileHash -LiteralPath $helper -Algorithm SHA256).Hash.ToLower() -ne {ps_quote(checksum)}) '
        '{ throw "Pinned Windows helper checksum mismatch" }\n'
        + ''.join(guards) +
        '$parameters = @{ ' + '; '.join(entries) + ' }\n'
        '& $helper @parameters\n'
        'if (!$?) { throw "Pinned Windows helper failed" }\n'
    )


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('request', type=Path)
    parser.add_argument('--request-sha256', required=True)
    parser.add_argument('--timeout', type=int, default=60)
    args = parser.parse_args(arguments)
    try:
        if not args.request.is_absolute() or not args.request.is_file() or args.request.is_symlink():
            raise ValueError('Require a physical absolute request path; do not use $HOME or shell source')
        if not re.fullmatch(r'[a-f0-9]{64}', args.request_sha256) or digest(args.request) != args.request_sha256:
            raise ValueError('Request checksum mismatch')
        if not 1 <= args.timeout <= 300:
            raise ValueError('Timeout must be between 1 and 300 seconds')
        request = json.loads(args.request.read_text(encoding='utf-8'))
        code = invocation(request)
        config = load_config(args.manifest)
        lane = config['lanes'].get('windows-remote')
        if lane is None:
            raise ValueError('Manifest has no Windows lane')
        print(powershell(lane, code, timeout=args.timeout), end='')
        return 0
    except (InfrastructureError, ValueError, OSError) as error:
        print(f'Windows helper dispatch failed: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
