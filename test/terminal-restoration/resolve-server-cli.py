#!/usr/bin/env python3
"""Validate a packaged server's declared CLI before changing its extensions."""
import argparse
from pathlib import Path
import sys

from harness_runtime import InfrastructureError, server_cli

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('server_root', type=Path)
    args = parser.parse_args()
    try:
        print(server_cli(args.server_root.expanduser().resolve()))
    except (InfrastructureError, OSError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)
