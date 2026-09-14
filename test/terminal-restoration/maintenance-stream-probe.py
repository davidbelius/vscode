#!/usr/bin/env python3
"""Read-only transport fixture: exact byte streams and current host identity."""
import json
import os
import socket
import sys

sys.stdout.buffer.write(b'probe-stdout\r\n\xff\n')
sys.stdout.buffer.flush()
sys.stderr.buffer.write(b'probe-stderr\r\n\xfe\n')
sys.stderr.buffer.flush()
print(json.dumps({'hostname': socket.gethostname(), 'uid': os.getuid()}), flush=True)
