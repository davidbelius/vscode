#!/usr/bin/env python3
"""Container-side, pinned SSH invocation with durable original stream capture.

An invocation result is not a test verdict or proof that a detached job ended.
Timeouts leave remote task state unknown; this program never retries a command.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shlex
import subprocess
import sys


def now():
    return datetime.now(timezone.utc).isoformat()


def pinned_json(path, checksum):
    path = Path(path)
    if not path.is_absolute() or path.is_symlink() or not path.is_file():
        raise ValueError('Require an absolute physical configuration/request file')
    if not re.fullmatch('[a-f0-9]{64}', checksum):
        raise ValueError('Require a full SHA256')
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != checksum:
        raise ValueError('Configuration/request checksum mismatch')
    return json.loads(raw)


def absolute(value):
    if (not isinstance(value, str) or not PurePosixPath(value).is_absolute()
            or '..' in PurePosixPath(value).parts or any(c in value for c in '\0\r\n')):
        raise ValueError('Require an explicit absolute POSIX path')
    return value


def checksum(value):
    if not isinstance(value, str) or not re.fullmatch('[a-f0-9]{64}', value):
        raise ValueError('Require a full helper SHA256')
    return value


def validate(config, request):
    keys = {'host', 'key', 'known_hosts', 'expected_hostname', 'expected_user',
            'verifier', 'verifier_sha256'}
    if set(config) != keys or not re.fullmatch(r'[\w.-]+@[\w.-]+', config['host']):
        raise ValueError('Invalid explicit SSH configuration')
    for field in ('expected_hostname', 'expected_user'):
        if not isinstance(config[field], str) or not re.fullmatch(r'[\w.-]+', config[field]):
            raise ValueError('Invalid remote identity')
    for field in ('key', 'known_hosts'):
        if not Path(absolute(config[field])).is_file():
            raise ValueError('Missing SSH prerequisite')
    absolute(config['verifier'])
    checksum(config['verifier_sha256'])
    if set(request) != {'script', 'sha256', 'interpreter', 'dependencies', 'arguments', 'timeout_seconds'}:
        raise ValueError('Invalid helper request fields')
    absolute(request['script'])
    absolute(request['interpreter'])
    checksum(request['sha256'])
    if (not isinstance(request['arguments'], list) or any(not isinstance(a, str)
            or '\0' in a for a in request['arguments'])):
        raise ValueError('Arguments must be an explicit string argv list')
    if (type(request['timeout_seconds']) is not int
            or not 1 <= request['timeout_seconds'] <= 300):
        raise ValueError('Invocation timeout must be 1–300 seconds')
    if not isinstance(request['dependencies'], list):
        raise ValueError('Dependencies must be explicit')
    for dependency in request['dependencies']:
        if set(dependency) != {'path', 'sha256'}:
            raise ValueError('Invalid dependency')
        absolute(dependency['path'])
        checksum(dependency['sha256'])


def ssh(config):
    return ['ssh', '-i', config['key'], '-o', 'UserKnownHostsFile=' + config['known_hosts'],
            '-o', 'IdentitiesOnly=yes', '-o', 'BatchMode=yes', '-o', 'StrictHostKeyChecking=yes',
            '-o', 'ConnectTimeout=10', config['host']]


def invoke(config, request, evidence, run=subprocess.run):
    validate(config, request)
    evidence = Path(evidence)
    if not evidence.is_absolute() or evidence.exists() or evidence.is_symlink():
        raise ValueError('Require a fresh absolute evidence directory')
    evidence.mkdir(parents=True)

    def record(name, argv, timeout):
        began = now()
        try:
            result = run(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
            out, err, code, status = result.stdout, result.stderr, result.returncode, 'completed'
        except subprocess.TimeoutExpired as error:
            out, err, code, status = error.stdout or b'', error.stderr or b'', None, 'observation_timeout'
        except OSError as error:
            out, err, code, status = b'', str(error).encode(), None, 'observer_error'
        (evidence / (name + '.stdout')).write_bytes(out)
        (evidence / (name + '.stderr')).write_bytes(err)
        report = {'started': began, 'ended': now(), 'status': status, 'exit_code': code,
                  'remote_task_state': 'unknown', 'automatic_retry': False}
        (evidence / (name + '.json')).write_text(json.dumps(report, indent=2) + '\n')
        return report, out

    # Constant bootstrap source; no worker-generated shell/Python code.
    probe = ('import json,os,pwd,socket; print(json.dumps({'
             '"hostname":socket.gethostname(),"user":pwd.getpwuid(os.getuid()).pw_name}))')
    identity, raw = record('identity', [*ssh(config), shlex.join(['/usr/bin/python3', '-c', probe])], 20)
    if identity['exit_code'] != 0:
        raise ValueError('Remote identity observation failed; no helper invoked')
    actual = json.loads(raw)
    if actual != {'hostname': config['expected_hostname'], 'user': config['expected_user']}:
        raise ValueError('Remote identity mismatch; no helper invoked')
    # Authenticate the existing verifier before it authenticates the requested
    # helper/dependencies. SSH always routes the command; no local fallback.
    bootstrap = ('import hashlib,pathlib,runpy,sys\np=pathlib.Path(sys.argv[1])\n'
                 'expected=sys.argv[2]\n'
                 'if not p.is_file() or p.is_symlink(): raise ValueError("Missing physical verifier")\n'
                 'if hashlib.sha256(p.read_bytes()).hexdigest()!=expected: raise ValueError("Verifier checksum mismatch")\n'
                 'sys.argv=[str(p)]+sys.argv[3:]\nrunpy.run_path(str(p),run_name="__main__")')
    argv = ['/usr/bin/python3', '-c', bootstrap, config['verifier'], config['verifier_sha256'],
            '--script', request['script'], '--sha256', request['sha256'],
            '--interpreter', request['interpreter']]
    for dependency in request['dependencies']:
        argv.extend(['--dependency', dependency['sha256'], dependency['path']])
    argv.extend(['--', *request['arguments']])
    report, _ = record('invocation', [*ssh(config), shlex.join(argv)], request['timeout_seconds'])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('config', 'config-sha256', 'request', 'request-sha256', 'evidence-dir'):
        parser.add_argument('--' + name, required=True)
    args = parser.parse_args()
    try:
        config = pinned_json(args.config, args.config_sha256)
        request = pinned_json(args.request, args.request_sha256)
        result = invoke(config, request, args.evidence_dir)
        print(json.dumps(result))
        return result['exit_code'] if result['exit_code'] is not None else 124
    except (ValueError, OSError, TypeError) as error:
        print(str(error), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
