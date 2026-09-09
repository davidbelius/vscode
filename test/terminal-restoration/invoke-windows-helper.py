#!/usr/bin/env python3
"""Invoke a checksum-pinned Windows helper using data, not nested shell source."""
import argparse
import json
from pathlib import Path, PureWindowsPath
import re
import sys

from harness_runtime import InfrastructureError, digest, load_config, powershell, ps_quote


def invocation(request):
    if not isinstance(request, dict) or set(request) != {'script', 'sha256', 'parameters'}:
        raise ValueError('Require script, sha256 and parameters only')
    script = request['script']
    if (not isinstance(script, str) or not PureWindowsPath(script).is_absolute()
            or not re.match(r'^[A-Za-z]:[/\\]', script)
            or PureWindowsPath(script).suffix.lower() != '.ps1'
            or any(char in script for char in '\r\n\0')):
        raise ValueError('Require an absolute Windows .ps1 path, without environment expansion')
    checksum = request['sha256']
    if not isinstance(checksum, str) or not re.fullmatch(r'[a-f0-9]{64}', checksum):
        raise ValueError('Require the exact helper SHA256')
    parameters = request['parameters']
    if not isinstance(parameters, dict):
        raise ValueError('Parameters must be a JSON object')
    entries = []
    for name, value in parameters.items():
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9]*', name):
            raise ValueError('Require literal PowerShell parameter names')
        if isinstance(value, bool):
            literal = '$true' if value else '$false'
        elif isinstance(value, int) and -(2 ** 31) <= value < 2 ** 31:
            literal = str(value)
        elif isinstance(value, str) and not any(char in value for char in '\r\n\0'):
            literal = ps_quote(value)
        else:
            raise ValueError('Parameter values must be single-line strings, booleans or Int32 integers')
        entries.append(f'{ps_quote(name)} = {literal}')
    return (
        f'$helper = {ps_quote(script)}\n'
        'if (!(Test-Path -LiteralPath $helper -PathType Leaf)) { throw "Pinned Windows helper is missing" }\n'
        f'if ((Get-FileHash -LiteralPath $helper -Algorithm SHA256).Hash.ToLower() -ne {ps_quote(checksum)}) '
        '{ throw "Pinned Windows helper checksum mismatch" }\n'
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
