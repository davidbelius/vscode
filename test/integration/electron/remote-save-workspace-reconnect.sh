#!/usr/bin/env bash
set -euo pipefail

# Vibe-coded GUI regression test for an apparent VS Code bug: converting a
# Remote-SSH folder window to a saved workspace can strand the window in the
# "Cannot reconnect. Please reload the window." state.
#
# This deliberately does not install or activate Terminal Sessions. The
# launcher and CDP driver are injected so the same test can drive Linux and
# Windows clients through their visible GUI.

port=${1:-19670}
base=${VSCODE_GUI_SAVE_BASE:?Set VSCODE_GUI_SAVE_BASE to a fresh test directory}
launcher=${VSCODE_LAUNCHER:?Set VSCODE_LAUNCHER}
driver=${VSCODE_CDP_DRIVER:?Set VSCODE_CDP_DRIVER}
remote_authority=${VSCODE_REMOTE_AUTHORITY:?Set VSCODE_REMOTE_AUTHORITY}
remote_folder=${VSCODE_REMOTE_FOLDER:?Set VSCODE_REMOTE_FOLDER}
external_launch=${VSCODE_EXTERNAL_LAUNCH:-}
external_kill=${VSCODE_EXTERNAL_KILL:-}
profile=$base/user-data
extensions=$base/extensions
artifacts=$base/artifacts
workspace_file=$remote_folder/gui-save-regression.code-workspace

mkdir -p "$profile/User" "$extensions" "$artifacts"
printf '%s\n' '{' \
	'  "window.restoreWindows": "none",' \
	'  "workbench.startupEditor": "none",' \
	'  "security.workspace.trust.enabled": false,' \
	'  "update.mode": "none"' \
	'}' >"$profile/User/settings.json"
printf '[]\n' >"$profile/User/keybindings.json"

stop_client() {
	if [[ -n $external_kill ]]; then
		"$external_kill" >/dev/null 2>&1 || true
	elif [[ -n ${launch_pid:-} ]]; then
		kill "$launch_pid" >/dev/null 2>&1 || true
	fi
}
trap stop_client EXIT
stop_client

if [[ -n $external_launch ]]; then
	"$external_launch" "$port" gui-save-regression "$remote_folder" >"$artifacts/launch.log" 2>&1
else
	nohup "$launcher" --log=trace --disable-updates \
		--user-data-dir="$profile" --extensions-dir="$extensions" \
		--remote-debugging-address=127.0.0.1 --remote-debugging-port="$port" \
		--new-window --folder-uri="vscode-remote://$remote_authority$remote_folder" \
		>"$artifacts/launch.log" 2>&1 </dev/null &
	launch_pid=$!
fi

for _ in $(seq 1 400); do
	curl --max-time 1 -fsS "http://127.0.0.1:$port/json/version" >/dev/null 2>&1 && break
	sleep .1
done
for _ in $(seq 1 240); do
	body=$("$driver" --port "$port" text 2>/dev/null || true)
	if grep -Fq "SSH: ${remote_authority#ssh-remote+}" <<<"$body" \
		&& grep -Fq 'README.txt' <<<"$body" \
		&& ! grep -Eq 'Setting up SSH Host|Could not fetch remote environment|unsupported server' <<<"$body"; then
		break
	fi
	sleep .25
done
grep -Fq 'README.txt' <<<"${body:-}" || { echo 'Remote folder did not become ready' >&2; exit 2; }

"$driver" --port "$port" screenshot "$artifacts/before.png"
"$driver" --port "$port" clicktext File >/dev/null
"$driver" --port "$port" clicktext 'Save Workspace As...' >/dev/null
for _ in $(seq 1 50); do
	"$driver" --port "$port" clicktext 'Folder path - Save Workspace' >/dev/null 2>&1 && break
	sleep .1
done
"$driver" --port "$port" shortcut ctrl+a
"$driver" --port "$port" type "$workspace_file"
"$driver" --port "$port" clicktext OK >/dev/null

# Do not mistake the brief interval between closing the save dialog and the
# ensuing window reload for a successful transition.
sleep 3

result=timeout
for _ in $(seq 1 240); do
	body=$("$driver" --port "$port" text 2>/dev/null || true)
	if grep -Eqi 'cannot reconnect|please reload window|could not establish connection|disconnected from ssh' <<<"$body"; then
		result=disconnected
		break
	fi
	if grep -Fq "SSH: ${remote_authority#ssh-remote+}" <<<"$body" \
		&& grep -Fq 'README.txt' <<<"$body" \
		&& ! grep -Fq 'Save Workspace' <<<"$body"; then
		result=connected
		break
	fi
	sleep .25
done
printf '%s\n' "$body" >"$artifacts/after-ui.txt"
"$driver" --port "$port" screenshot "$artifacts/after.png" 2>/dev/null || true
printf 'result=%s\n' "$result" | tee "$artifacts/result.txt"
[[ $result == connected ]]
