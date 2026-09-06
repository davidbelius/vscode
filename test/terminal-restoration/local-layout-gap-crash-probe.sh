#!/usr/bin/env bash
# Diagnostic-only script sourced via VSCODE_RAPID_CLOSE_SCRIPT in the native
# GUI harness. Use a fresh isolated local profile. This is not release acceptance.
[[ -z $external_launch && -z $remote_authority ]] || {
  echo 'HARNESS FAIL: layout-gap diagnostic is local-only'
  exit 2
}
create_terminal
rename_active_terminal layout-gap-marker
wait_for 'panel=[0-9]* editor=none'
assert_exact_native_clients 1
"$driver" --port "$port" screenshot "$artifacts/layout-gap-before.png"
probe_dir=$(dirname -- "${BASH_SOURCE[0]}")
db=$(workspace_db)
token=$(python3 "$probe_dir/desktop-process-observer.py" capture --executable "$binary" --profile "$profile")
ready_file="$artifacts/layout-gap-probe-ready"
python3 "$probe_dir/local-layout-gap-crash.py" --executable "$binary" --profile "$profile" \
  --database "$db" --ready-file "$ready_file" >"$artifacts/layout-gap-journal.jsonl" 2>"$artifacts/layout-gap-probe-error.txt" &
probe_pid=$!
for _ in $(seq 1 100); do
  [[ -f $ready_file ]] && break
  kill -0 "$probe_pid" 2>/dev/null || break
  sleep .05
done
[[ -f $ready_file ]] || { wait "$probe_pid" || true; echo 'HARNESS FAIL: probe did not arm'; exit 2; }
command 'Developer: Reload Window' || true
if ! wait "$probe_pid"; then
  echo 'INCONCLUSIVE: no verified crash at a storage gap; inspect probe error'
  exit 2
fi
python3 "$probe_dir/desktop-process-observer.py" wait "$token"
kill_build
phase=layout-gap-after-reopen
launch
"$driver" --port "$port" text >"$artifacts/layout-gap-after-ui.txt"
"$driver" --port "$port" screenshot "$artifacts/layout-gap-after.png"
wait_for 'panel=[0-9]* editor=none'
assert_exact_native_clients 1
"$driver" --port "$port" text >"$artifacts/layout-gap-settled-ui.txt"
"$driver" --port "$port" screenshot "$artifacts/layout-gap-settled.png"
if ! grep -Fq layout-gap-marker "$artifacts/layout-gap-settled-ui.txt"; then
  echo 'FAIL: explicit terminal name missing after observed-gap crash' | tee -a "$artifacts/results.log"
  exit 1
fi
echo 'PROBE PASS: named panel terminal recovered after observed-gap crash (not matrix acceptance)' | tee -a "$artifacts/results.log"
