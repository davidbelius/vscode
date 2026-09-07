#!/usr/bin/env python3
"""Observe GUI readiness with one deadline; never relaunch or restore terminals."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time


OBSERVATION = '''(()=>{
 const host=document.getElementById("status.host");
 const tab=[...document.querySelectorAll(".terminal-tabs-entry,.terminal-tabs .monaco-list-row,.single-terminal-tab")].find(e=>e.offsetParent);
 const rect=tab?.getBoundingClientRect();
 return {generation:performance.timeOrigin,workbench:!!document.querySelector(".monaco-workbench"),
 visibility:document.visibilityState,title:document.title,
 remote:host?.innerText.trim()||"",remoteBusy:!!host?.querySelector(".codicon-loading,.codicon-sync-modifier-spin"),
 panelTab:rect&&rect.width>0&&rect.height>0?[rect.x+rect.width/2,rect.y+rect.height/2]:null,
 dialogs:[...document.querySelectorAll(".monaco-dialog-box")].filter(e=>e.offsetParent).map(e=>e.innerText)};
})()'''


class ReadinessFailure(RuntimeError):
    def __init__(self, state):
        self.state = state
        super().__init__(f"Workbench readiness deadline expired: {state}")


def readiness(state, host, previous_generation, panel_tab=False):
    if not isinstance(state, dict) or not isinstance(state.get("generation"), (int, float)):
        return "observation_unavailable"
    if not state.get("workbench") or state.get("visibility") != "visible":
        return "workbench_loading"
    if previous_generation is not None and state["generation"] == previous_generation:
        return "old_renderer"
    if host:
        remote = state.get("remote", "").strip()
        if "disconnected" in remote.lower():
            return "remote_disconnected"
        if state.get("remoteBusy") or not remote or any(x in remote.lower() for x in ("opening", "reconnecting", "connecting")):
            return "remote_connecting"
        if remote != f"SSH: {host}":
            return "wrong_remote"
    if panel_tab and not state.get("panelTab"):
        return "panel_tab_pending"
    return "ready"


def wait_ready(observe, host, previous_generation, timeout, record, *, clock=time.monotonic, sleep=time.sleep, panel_tab=False):
    started = clock(); deadline = started + timeout
    streak = 0; last_generation = None; status = "observation_unavailable"
    while clock() < deadline:
        try:
            state = observe(min(10, deadline - clock()))
            status = readiness(state, host, previous_generation, panel_tab)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            state = {"error": str(error)}
            status = "observation_unavailable"
        record({"elapsed_seconds": round(clock() - started, 2), "state": status, "observation": state})
        generation = state.get("generation") if isinstance(state, dict) else None
        streak = streak + 1 if status == "ready" and generation == last_generation else int(status == "ready")
        last_generation = generation
        if streak >= 2 and clock() <= deadline:
            return state
        sleep(min(1, max(0, deadline - clock())))
    raise ReadinessFailure(status)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--driver", required=True)
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--host", default="")
    parser.add_argument("--previous-generation", type=float)
    parser.add_argument("--timeout", type=float, default=240)
    parser.add_argument("--panel-tab", action="store_true", help="Wait for a visible panel tab before native mouse input")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    last_print = [None, -30.0]
    def record(value):
        with args.output.open("a") as stream: stream.write(json.dumps(value) + "\n")
        if value["state"] != last_print[0] or value["elapsed_seconds"] - last_print[1] >= 30:
            print(f"[readiness +{value['elapsed_seconds']:.0f}s] {value['state']}", flush=True)
            last_print[:] = [value["state"], value["elapsed_seconds"]]
    def observe(timeout):
        reply = subprocess.run([sys.executable, args.driver, "--passive", "--port", str(args.port), "eval", OBSERVATION],
                               capture_output=True, text=True, timeout=timeout, check=True)
        payload = json.loads(reply.stdout)
        result = payload.get("result", {})
        if "exceptionDetails" in result or "error" in payload:
            raise ValueError(f"DevTools observation failed: {payload}")
        return result.get("result", {}).get("value")
    try:
        selected = wait_ready(observe, args.host, args.previous_generation, args.timeout, record, panel_tab=args.panel_tab)
        if args.panel_tab:
            args.output.with_suffix(".selected.json").write_text(json.dumps(selected["panelTab"]))
    except ReadinessFailure as error:
        # The gate identifies the failed prerequisite, not its root cause.
        # A remote resolver regression and unavailable infrastructure both
        # require logs before classification. Neither proves missing terminals.
        print(str(error), file=sys.stderr)
        for action, suffix in (("text", ".txt"), ("screenshot", ".png")):
            try:
                command = [sys.executable, args.driver, "--passive", "--port", str(args.port), action]
                if action == "screenshot": command.append(str(args.output.with_suffix(suffix)))
                reply = subprocess.run(command, capture_output=True, text=True, timeout=10)
                if action == "text": args.output.with_suffix(suffix).write_text(reply.stdout + reply.stderr)
            except (OSError, subprocess.SubprocessError): pass
        return 2 if error.state == "observation_unavailable" else 1
    return 0


if __name__ == "__main__": sys.exit(main())
