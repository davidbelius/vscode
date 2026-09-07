#!/usr/bin/env python3
"""Read a run status and verify its recorded controller against live /proc."""
import argparse
import json
from pathlib import Path
from harness_runtime import process_identity, read_json
from harness_lifecycle import stop_controller


def inspect(root):
    result = read_json(Path(root) / "status.json")
    expected = result.get("controller_start_ticks")
    result["controller_alive"] = bool(expected and process_identity(result["controller_pid"]) == expected)
    child = result.get("child_start_ticks")
    result["child_alive"] = bool(child and process_identity(result["child_pid"]) == child)
    if result["status"] == "running" and not result["controller_alive"]:
        result["observed_status"] = "stopped_without_final_result"
    else:
        result["observed_status"] = result["status"]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_root", type=Path)
    parser.add_argument("--stop", action="store_true", help="Request scoped cleanup from this exact live controller")
    args = parser.parse_args()
    if args.stop:
        stop_controller(args.run_root)
    print(json.dumps(inspect(args.run_root), indent=2))
