#!/usr/bin/env bash
set -euo pipefail

# VS Code-native end-to-end regression test. tmux only keeps the shell process
# alive across the hard restart; no terminal persistence extension is installed.

port=${1:-19422}
repo=${VSCODE_SOURCE_REPO:-$HOME/src/vscode-terminal-editor-fix}
base=${VSCODE_NATIVE_HANDOFF_BASE:-$HOME/vscode-native-tmux-handoff-test}
profile="$base/user-data"
extensions="$base/extensions"
workspace="$base/workspace"
artifacts="$base/artifacts"
driver=${VSCODE_CDP_DRIVER:-$(dirname "${BASH_SOURCE[0]}")/cdp_driver.py}
x11_driver=${VSCODE_X11_DRIVER:-$(dirname "${BASH_SOURCE[0]}")/x11_keys.py}
x11_python=${VSCODE_X11_PYTHON:-$HOME/vscode-stress-tools/bin/python}
binary=${VSCODE_BINARY:-$repo/.build/electron/code-oss}
launcher=${VSCODE_LAUNCHER:-$repo/scripts/code.sh}
remote_authority=${VSCODE_REMOTE_AUTHORITY:-}
remote_ssh_extensions=${VSCODE_REMOTE_SSH_EXTENSIONS_SOURCE:-}
remote_ssh_config=${VSCODE_REMOTE_SSH_CONFIG:-}
remote_server_install_path=${VSCODE_REMOTE_SERVER_INSTALL_PATH:-}
state_workspace_root=${VSCODE_STATE_WORKSPACE_ROOT:-$profile/User/workspaceStorage}
session="native-handoff-${port}"
separate_tmux_sessions=false
if [[ ${VSCODE_TEST_MODE:-} == save-workspace-mixed-close-reopen || ${VSCODE_RAPID_CLOSE_MIXED_WORKSPACE:-0} == 1 ]]; then
  separate_tmux_sessions=true
fi
external_launch=${VSCODE_EXTERNAL_LAUNCH:-}
external_kill=${VSCODE_EXTERNAL_KILL:-}
external_pull_state=${VSCODE_EXTERNAL_PULL_STATE:-}
external_push_state=${VSCODE_EXTERNAL_PUSH_STATE:-}
external_push_settings=${VSCODE_EXTERNAL_PUSH_SETTINGS:-}
external_gui_input=${VSCODE_EXTERNAL_GUI_INPUT:-}
minimal_terminal_extension=${VSCODE_MINIMAL_TERMINAL_EXTENSION:-}
minimal_terminal_profile=${VSCODE_MINIMAL_TERMINAL_PROFILE:-false}
process_home=${VSCODE_PROCESS_HOME:-$HOME}

workspace_db() {
  local candidate match=${1:-$workspace}
  if [[ -n $external_pull_state ]]; then
    "$external_pull_state" "$state_workspace_root" "$match"
  fi
  if [[ ${VSCODE_STRICT_WORKSPACE_STATE:-0} == 1 ]]; then
    [[ -z $remote_authority || $match != /* ]] || match="vscode-remote://$remote_authority$match"
    python3 "$(dirname "${BASH_SOURCE[0]}")/find-windows-workspace-state.py" --root "$state_workspace_root" "$match"
    return
  fi
  # A copied Windows workspaceStorage tree has fresh, nearly identical mtimes,
  # and a Save Workspace As run leaves both the folder and file-workspace
  # databases present on every platform. Match the authoritative workspace URI
  # before falling back to timestamps.
  while IFS= read -r candidate; do
    if grep -Fq "$match" "$candidate" 2>/dev/null; then
      candidate="${candidate%/workspace.json}/state.vscdb"
      if [[ $(sqlite3 -cmd '.timeout 1000' "$candidate" \
        "select count(*) from sqlite_master where type='table' and name='ItemTable';" 2>/dev/null) == 1 ]]; then
        printf '%s\n' "$candidate"
        return
      fi
    fi
  done < <(find "$state_workspace_root" -name workspace.json -type f 2>/dev/null)
  while IFS= read -r candidate; do
    if [[ $(sqlite3 -cmd '.timeout 1000' "$candidate" \
      "select count(*) from sqlite_master where type='table' and name='ItemTable';" 2>/dev/null) == 1 ]]; then
      printf '%s\n' "$candidate"
      return
    fi
  done < <(find "$state_workspace_root" -name state.vscdb -printf '%T@ %p\n' 2>/dev/null |
    sort -nr | cut -d' ' -f2-)
}

export DISPLAY=${DISPLAY:-:2}
export XAUTHORITY=${XAUTHORITY:-$HOME/.Xauthority}
export PATH="$HOME/.local/toolchains/node-v24.18.0-linux-x64/bin:$PATH"
export VSCODE_SKIP_PRELAUNCH=1

kill_build() {
  if [[ -n $external_kill ]]; then
    "$external_kill" >/dev/null
    return
  fi
  local pids
  if [[ ${VSCODE_RESTART_MODE:-hard} == graceful && -n ${launch_pid:-} ]] && kill -0 "$launch_pid" 2>/dev/null; then
    kill -TERM "$launch_pid" 2>/dev/null || true
    for _ in $(seq 1 200); do
      kill -0 "$launch_pid" 2>/dev/null || break
      sleep .05
    done
  fi
  # Kill only the desktop main process. Electron utility processes use the same
  # executable with a --type= argument; one of those is the deliberately
  # detached pty host and must survive a hard client restart for native process
  # revival tests to be valid. Renderer/GPU children terminate when their main
  # process disappears.
  pids=$(ps -u "$(id -u)" -o pid=,args= |
    awk -v binary="$binary" '$2 == binary && index($0, " --type=") == 0 { print $1 }')
  [[ -z "$pids" ]] || kill -KILL $pids 2>/dev/null || true
  # Stable can spawn `dconf watch` with the DevTools listener inherited. Kill
  # any helper retaining this test's dedicated port after the workbench exits.
  fuser -k "${port}/tcp" >/dev/null 2>&1 || true
  for _ in $(seq 1 100); do
    curl --max-time 1 -fsS "http://127.0.0.1:$port/json/version" >/dev/null 2>&1 || return 0
    sleep .05
  done
}

source "$(dirname "${BASH_SOURCE[0]}")/graceful-test-window-close.sh"

cleanup() {
  kill_build
  tmux kill-session -t "$session" 2>/dev/null || true
  if [[ $separate_tmux_sessions == true ]]; then
    while IFS= read -r generated_session; do
      [[ -z $generated_session ]] || tmux kill-session -t "=$generated_session" 2>/dev/null || true
    done < <(tmux list-sessions -F '#{session_name}' 2>/dev/null | grep -E "^${session}-[0-9]+$" || true)
  fi
}
trap cleanup EXIT

if [[ -e "$base" ]]; then
  printf 'Refusing to reuse %s; choose a fresh VSCODE_NATIVE_HANDOFF_BASE.\n' "$base" >&2
  exit 2
fi
mkdir -p "$profile/User" "$extensions" "$workspace" "$artifacts"
mkdir -p "$process_home"
if [[ -n $minimal_terminal_extension ]]; then
  cp -a "$minimal_terminal_extension" "$extensions/vscode-regression-test.minimal-terminal-creator-0.0.1"
fi
if [[ -n $remote_ssh_extensions ]]; then
  cp -a "$remote_ssh_extensions"/. "$extensions"/
fi
printf '%s\n' \
  '{' \
  '  "terminal.integrated.enablePersistentSessions": true,' \
  '  "terminal.integrated.persistentSessionReviveProcess": "onExitAndWindowClose",' \
  '  "terminal.integrated.commandsToSkipShell": ["workbench.action.terminal.renameWithArg", "workbench.action.terminal.moveToEditor", "workbench.action.terminal.moveToTerminalPanel", "workbench.action.terminal.focus", "workbench.action.terminal.new"],' \
  '  "terminal.integrated.profiles.linux": {' \
  "    \"Matrix native tmux\": { \"path\": \"/usr/bin/tmux\", \"args\": [\"new-session\", \"-A\", \"-s\", \"$session\"] }" \
  '  },' \
  '  "terminal.integrated.defaultProfile.linux": "Matrix native tmux",' \
  '  "workbench.startupEditor": "none",' \
  '  "workbench.welcomePage.experimentalOnboarding": false,' \
  '  "security.workspace.trust.enabled": false,' \
  '  "update.mode": "none"' \
  '}' >"$profile/User/settings.json"
if [[ $separate_tmux_sessions == true ]]; then
  # Fixed per-terminal arguments survive process revival. $PPID is neither
  # unique per terminal nor stable across a pty-host restart.
  tmp_settings="$profile/User/settings.json.tmp"
  jq --arg session "$session" \
    '."terminal.integrated.profiles.linux" = (reduce range(1;4) as $i ({};
      .["Matrix native tmux \($i)"] = {"path":"/usr/bin/tmux","args":["new-session","-A","-s",($session + "-" + ($i|tostring))]}))
     | ."terminal.integrated.defaultProfile.linux" = "Matrix native tmux 1"' \
    "$profile/User/settings.json" >"$tmp_settings"
  mv "$tmp_settings" "$profile/User/settings.json"
fi
if [[ $minimal_terminal_profile == true ]]; then
  tmp_settings="$profile/User/settings.json.tmp"
  jq '."terminal.integrated.defaultProfile.linux" = "Minimal API Profile"' \
    "$profile/User/settings.json" >"$tmp_settings"
  mv "$tmp_settings" "$profile/User/settings.json"
fi
if [[ -n $remote_ssh_config ]]; then
  tmp_settings="$profile/User/settings.json.tmp"
  jq --arg path "$remote_ssh_config" --arg host "${remote_authority#ssh-remote+}" --arg install "$remote_server_install_path" \
    '. + {"remote.SSH.configFile": $path, "remote.SSH.path": "/usr/bin/ssh", "remote.SSH.useLocalServer": true, "remote.SSH.useExecServer": false, "remote.SSH.connectTimeout": 60, "extensions.supportNodeGlobalNavigator": true}
     | if $install != "" then . + {"remote.SSH.serverInstallPath": {($host): $install}} else . end' \
    "$profile/User/settings.json" >"$tmp_settings"
  mv "$tmp_settings" "$profile/User/settings.json"
fi
# External clients already have their platform-specific SSH config, but each
# case must still select the matching private server package explicitly.
if [[ -n $remote_authority && -n $remote_server_install_path && -z $remote_ssh_config ]]; then
  tmp_settings="$profile/User/settings.json.tmp"
  jq --arg host "${remote_authority#ssh-remote+}" --arg install "$remote_server_install_path" \
    '. + {"remote.SSH.serverInstallPath": {($host): $install}}' \
    "$profile/User/settings.json" >"$tmp_settings"
  mv "$tmp_settings" "$profile/User/settings.json"
fi
printf '# Native tmux handoff test\n' >"$workspace/README.md"
mkdir -p "$workspace/.vscode"
# Terminal profiles are machine-scoped. In a remote window, the local user
# settings file configures the client machine and is not authoritative for the
# remote terminal backend. Seed the same fixture settings at workspace scope so
# local, Linux Remote-SSH, and Windows Remote-SSH create the identical command.
jq '{
  "terminal.integrated.enablePersistentSessions": .["terminal.integrated.enablePersistentSessions"],
  "terminal.integrated.persistentSessionReviveProcess": .["terminal.integrated.persistentSessionReviveProcess"],
  "terminal.integrated.commandsToSkipShell": .["terminal.integrated.commandsToSkipShell"],
  "terminal.integrated.profiles.linux": .["terminal.integrated.profiles.linux"],
  "terminal.integrated.defaultProfile.linux": .["terminal.integrated.defaultProfile.linux"]
}' "$profile/User/settings.json" >"$workspace/.vscode/settings.json"
printf '[]\n' >"$profile/User/keybindings.json"

# An externally hosted GUI has its own local user-data directory. Stage this
# case's settings there before launch so Remote-SSH uses the exact server root
# and the terminal fixture profile defined above. Without this, a prior matrix
# run can silently retain a stale serverInstallPath.
if [[ -n $external_push_settings ]]; then
  "$external_push_settings" "$profile/User/settings.json"
fi

launch() {
  local -a workspace_args=("$workspace")
  local attempt ready=false remote_ready=true remote_label=
  if [[ -n $remote_authority ]]; then
    if [[ $workspace == *.code-workspace ]]; then
      workspace_args=("--file-uri=vscode-remote://$remote_authority$workspace")
    else
      workspace_args=("--folder-uri=vscode-remote://$remote_authority$workspace")
    fi
  fi
  local launch_attempts=${VSCODE_LAUNCH_ATTEMPTS:-3}
  for attempt in $(seq 1 "$launch_attempts"); do
    if [[ -n $external_launch ]]; then
      "$external_launch" "$port" "$phase" "$workspace" >"$artifacts/$phase-launch.log" 2>&1
      launch_pid=
    else
      env -u TMUX -u TMUX_PANE HOME="$process_home" nohup "$launcher" --log=trace --disable-updates --no-proxy-server \
        --disable-extension codex-local.terminal-sessions-native-first \
        --disable-extension visul.terminal-sessions \
        --user-data-dir="$profile" --extensions-dir="$extensions" \
        --remote-debugging-address=127.0.0.1 --remote-debugging-port="$port" \
        --new-window "${workspace_args[@]}" >"$artifacts/$phase-launch.log" 2>&1 </dev/null &
      launch_pid=$!
    fi
    for _ in $(seq 1 400); do
      if curl --max-time 1 -fsS "http://127.0.0.1:$port/json/version" >/dev/null 2>&1; then
        ready=true
        break
      fi
      sleep .05
    done
    if [[ $ready == true && ${VSCODE_LAUNCH_RETURN_AT_RENDERER:-0} == 1 ]]; then
      # Diagnostic timing probe: caller owns readiness and early GUI close.
      # Normal acceptance launches retain all remote-readiness checks below.
      return 0
    fi
    if [[ $ready == true && -n $remote_authority ]]; then
      remote_label=${remote_authority#ssh-remote+}
      remote_ready=false
      for _ in $(seq 1 480); do
        # The title and recent-workspace list contain `[SSH: host]` before the
        # remote authority is usable.  Require a visible file from this fixture
        # and reject all connection/download states.  This deliberately uses
        # the rendered GUI text, matching what the later assertions observe.
        remote_ui=$("$driver" --port "$port" text 2>/dev/null || true)
        if grep -Fq "SSH: $remote_label" <<<"$remote_ui" \
            && grep -Fq 'README.md' <<<"$remote_ui" \
            && ! grep -Eqi 'Opening Remote|Reconnecting to SSH|Disconnected from SSH|Could not establish connection|Cannot reconnect|Failed to connect|Downloading VS Code Server' <<<"$remote_ui"; then
          remote_ready=true
          break
        fi
        sleep .5
      done
      if [[ $remote_ready != true && -n $external_launch && $attempt -lt $launch_attempts ]]; then
        printf 'Launch attempt %s exposed DevTools but Remote SSH did not connect; retrying the whole client\n' "$attempt" >>"$artifacts/$phase-launch.log"
        kill_build
        ready=false
        continue
      fi
    fi
    [[ $ready == true ]] && break
    [[ -n $external_launch ]] && break
    printf 'Launch attempt %s did not expose DevTools; retrying\n' "$attempt" >>"$artifacts/$phase-launch.log"
    kill_build
  done
  if [[ $ready != true ]]; then
    printf 'VS Code did not expose DevTools on port %s during phase %s\n' "$port" "$phase" >&2
    tail -n 120 "$artifacts/$phase-launch.log" >&2 || true
    exit 1
  fi
  # Fresh development profiles register user keybindings and terminal
  # contributions after the workbench becomes remotely debuggable.
  if [[ -n $remote_authority && $remote_ready != true ]]; then
    printf 'Remote SSH workbench did not become ready for %s after %s launch attempts\n' "$remote_authority" "$attempt" >&2
    find "$profile/logs" -type f -iname '*remote*ssh*.log' -exec tail -n 120 {} \; 2>/dev/null || true
    exit 1
  fi
  sleep 10
  gui_shortcut escape >/dev/null 2>&1 || true
}

gui_shortcut() {
  if [[ -n $external_gui_input ]]; then
    "$external_gui_input" shortcut "$1"
  elif [[ -x $x11_python && -f $x11_driver ]]; then
    "$x11_python" "$x11_driver" --title "${VSCODE_GUI_WINDOW_TITLE:-Visual Studio Code}" shortcut "$1"
  else
    "$driver" --port "$port" shortcut "$1"
  fi
}

gui_type() {
  if [[ -n $external_gui_input ]]; then
    "$external_gui_input" type "$1"
  elif [[ -x $x11_python && -f $x11_driver ]]; then
    "$x11_python" "$x11_driver" --title "${VSCODE_GUI_WINDOW_TITLE:-Visual Studio Code}" type "$1"
  else
    "$driver" --port "$port" type "$1"
  fi
}

gui_drag() {
  if [[ -n $external_gui_input ]]; then
    "$external_gui_input" drag "$1"
  elif [[ -x $x11_python && -f $x11_driver ]]; then
    "$x11_python" "$x11_driver" --title "${VSCODE_GUI_WINDOW_TITLE:-Visual Studio Code}" drag "$1"
  else
    printf 'HARNESS FAIL: no OS GUI drag driver is configured\n' >&2
    return 2
  fi
}

gui_click() {
  if [[ -n $external_gui_input ]]; then
    "$external_gui_input" click "$1"
  elif [[ -x $x11_python && -f $x11_driver ]]; then
    "$x11_python" "$x11_driver" --title "${VSCODE_GUI_WINDOW_TITLE:-Visual Studio Code}" click "$1"
  else
    printf 'HARNESS FAIL: no OS GUI click driver is configured\n' >&2
    return 2
  fi
}

source "$(dirname "${BASH_SOURCE[0]}")/gui-palette-input.sh"
source "$(dirname "${BASH_SOURCE[0]}")/layout-matches.sh"

command() {
	if [[ -n $remote_authority && $1 == 'Terminal: Create New Terminal' ]]; then
		set -- 'Terminal: Create New Terminal (In Active Workspace)'
	fi
	local attempt opened=false matched=false query expected state activated=false
	query=$(jq -Rn --arg value "$1" '$value')
	expected=$(jq -Rn --arg value ">$1" '$value')
	for attempt in $(seq 1 20); do
		opened=false
		gui_shortcut escape >/dev/null 2>&1 || true
		gui_shortcut ctrl+shift+p
		for _ in $(seq 1 20); do
			if "$driver" --port "$port" eval \
				'!![...document.querySelectorAll(".quick-input-widget")].find(e=>e.offsetParent&&(e.querySelector("input")?.value||"").startsWith(">"))' \
				2>/dev/null | grep -q '"value": true'; then
				opened=true
				break
			fi
			sleep .1
		done
		[[ $opened == true ]] || { sleep .5; continue; }
		gui_replace_palette_query ">$1" || { sleep .5; continue; }
		for _ in $(seq 1 30); do
			state=$("$driver" --port "$port" eval \
				"(()=>{const w=[...document.querySelectorAll('.quick-input-widget')].find(e=>e.offsetParent);return {input:w?.querySelector('input')?.value||'',match:!![...(w?.querySelectorAll('.monaco-list-row')||[])].filter(e=>e.offsetParent).find(e=>e.textContent.trim().includes($query))}})()" \
				2>/dev/null || true)
			if grep -q '"match": true' <<<"$state" && grep -Fq "\"input\": $expected" <<<"$state"; then
				matched=true
				break 2
			fi
			grep -Fq "\"input\": $expected" <<<"$state" || break
			sleep .2
		done
		sleep .5
	done
	if [[ $matched != true ]]; then
		printf 'HARNESS FAIL: command did not become available in the palette: %s\n' "$1" | tee -a "$artifacts/results.log"
		"$driver" --port "$port" eval \
			'(()=>{const w=[...document.querySelectorAll(".quick-input-widget")].find(e=>e.offsetParent);return {input:w?.querySelector("input")?.value,rows:[...(w?.querySelectorAll(".monaco-list-row")||[])].filter(e=>e.offsetParent).map(e=>e.textContent.trim()).slice(0,10)}})()' \
			>"$artifacts/$phase-command-palette-failure.json" 2>&1 || true
		gui_shortcut escape >/dev/null 2>&1 || true
		return 2
	fi
	for _ in 1 2 3; do
		gui_shortcut enter
		sleep .5
		if ! "$driver" --port "$port" eval \
			'!![...document.querySelectorAll(".quick-input-widget")].find(e=>e.offsetParent&&(e.querySelector("input")?.value||"").startsWith(">"))' \
			2>/dev/null | grep -q '"value": true'; then
			activated=true
			break
		fi
	done
	[[ $activated == true ]] || {
		printf 'HARNESS FAIL: visible command did not activate: %s\n' "$1" | tee -a "$artifacts/results.log"
		return 2
	}
}

rename_active_terminal() {
  local name=$1 hit coords attempt renamed name_json
  name_json=$(jq -Rn --arg v "$name" '$v')
  for attempt in 1 2 3; do
    coords=
    command 'Terminal: Rename...'
    for _ in $(seq 1 60); do
      hit=$("$driver" --port "$port" eval \
        '(()=>{const e=[...document.querySelectorAll("input")].find(e=>e.offsetParent&&((e.getAttribute("aria-label")||"").toLowerCase().includes("terminal name")||(e.getAttribute("aria-label")==="input"&&e.closest(".quick-input-widget"))));if(!e)return null;const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()' \
        2>/dev/null || true)
      coords=$(jq -r '(.result.result.value // empty) | "\(.x),\(.y)"' <<<"$hit" 2>/dev/null || true)
      [[ -n $coords ]] && break
      sleep .1
    done
    if [[ -z $coords ]]; then
      gui_shortcut escape >/dev/null 2>&1 || true
      continue
    fi
    gui_click "$coords"
    sleep .2
    gui_shortcut ctrl+a
    gui_type "$name"
    gui_shortcut enter
    renamed=false
    for _ in $(seq 1 60); do
      if "$driver" --port "$port" eval \
        "[...document.querySelectorAll('.terminal-tabs-entry,.single-terminal-tab,.editor-group-container .tabs-container .tab')].filter(e=>e.offsetParent).some(e=>e.textContent.includes($name_json))" \
        2>/dev/null | grep -q '"value": true'; then
        renamed=true
        break
      fi
      sleep .1
    done
    [[ $renamed == true ]] && return 0
    gui_shortcut escape >/dev/null 2>&1 || true
  done
  printf 'HARNESS FAIL: terminal rename did not produce the visible title %s after three verified attempts\n' "$name" |
    tee -a "$artifacts/results.log"
  "$driver" --port "$port" text >"$artifacts/$phase-rename-failed-ui.txt" 2>&1 || true
  return 2
}

save_workspace_as_gui() {
  local target=$1 filename stem dialog_mode=dom dialog_ready=false
  command 'Workspaces: Save Workspace As...'
  # Remote workspaces use VS Code's visible in-workbench path picker.
  for _ in $(seq 1 50); do
    if "$driver" --port "$port" eval \
      '!![...document.querySelectorAll("input")].find(e=>e.offsetParent&&(e.getAttribute("aria-label")||"").includes("Folder path - Save Workspace"))' \
      2>/dev/null | grep -q '"value": true'; then
      dialog_ready=true
      break
    fi
    sleep .1
  done
  if [[ $dialog_ready == true ]]; then
    local hit coords ok_hit ok_coords dialog_still_visible
    hit=$("$driver" --port "$port" eval \
      '(()=>{const e=[...document.querySelectorAll("input")].find(e=>e.offsetParent&&(e.getAttribute("aria-label")||"").includes("Folder path - Save Workspace"));if(!e)return null;const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()' \
      2>/dev/null || true)
    coords=$(jq -r '(.result.result.value // empty) | "\(.x),\(.y)"' <<<"$hit" 2>/dev/null || true)
    [[ -n $coords ]] || { printf 'HARNESS FAIL: Save Workspace input disappeared before focus\n' >&2; return 2; }
    gui_click "$coords"
    sleep .2
    gui_shortcut ctrl+a
    gui_type "$target"
    sleep .2
    for _ in 1 2 3 4 5; do
      ok_hit=$("$driver" --port "$port" eval \
        '(()=>{const w=[...document.querySelectorAll(".quick-input-widget")].find(e=>e.offsetParent);const e=[...(w?.querySelectorAll(".monaco-button")||[])].find(e=>e.offsetParent&&e.textContent.trim()==="OK");if(!e)return null;const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()' \
        2>/dev/null || true)
      ok_coords=$(jq -r '(.result.result.value // empty) | "\(.x),\(.y)"' <<<"$ok_hit" 2>/dev/null || true)
      if [[ -z $ok_coords ]]; then
        gui_shortcut enter
        break
      fi
      gui_click "$ok_coords"
      sleep 1
      dialog_still_visible=$("$driver" --port "$port" eval \
        '!![...document.querySelectorAll("input")].find(e=>e.offsetParent&&(e.getAttribute("aria-label")||"").includes("Folder path - Save Workspace"))' \
        2>/dev/null || true)
      grep -q '"value": true' <<<"$dialog_still_visible" || break
    done
  elif [[ -n $external_gui_input ]]; then
    dialog_mode=native
    filename=$(basename -- "$target")
    "$external_gui_input" type "$filename" 'Save Workspace'
    "$external_gui_input" shortcut alt+s 'Save Workspace'
  elif [[ -x $x11_python && -f $x11_driver && -z $external_launch ]]; then
    # Local Linux Electron uses a native GTK chooser. It opens in the folder
    # being converted with the default workspace filename stem selected.
    dialog_mode=native
    filename=$(basename -- "$target")
    stem=${filename%.code-workspace}
    local native_ready=false
    for _ in $(seq 1 50); do
      if "$x11_python" "$x11_driver" --title 'Save Workspace' --require-match type "$stem" 2>/dev/null; then
        native_ready=true
        break
      fi
      sleep .1
    done
    if [[ $native_ready != true ]]; then
      printf 'HARNESS FAIL: native Save Workspace dialog did not become ready\n' | tee -a "$artifacts/results.log"
      return 2
    fi
    "$x11_python" "$x11_driver" --title 'Save Workspace' --require-match shortcut alt+s
  else
    printf 'HARNESS FAIL: Save Workspace dialog could not be driven in this environment\n' |
      tee -a "$artifacts/results.log"
    return 2
  fi
  for _ in $(seq 1 120); do
    [[ -f $target ]] && return 0
    sleep .25
  done
  printf 'HARNESS FAIL: Save Workspace As did not create %s\n' "$target" |
    tee -a "$artifacts/results.log"
  return 2
}

visible_terminal_count() {
  "$driver" --port "$port" eval \
    '(()=>{const rows=[...document.querySelectorAll(".terminal-tabs-entry")].filter(e=>e.offsetParent).length;const single=[...document.querySelectorAll(".single-terminal-tab")].filter(e=>e.offsetParent).length;const editors=[...document.querySelectorAll(".editor-group-container .tabs-container .tab")].filter(e=>e.offsetParent&&e.querySelector(".terminal-tab")).length;return (rows||single)+editors})()' \
    2>/dev/null | jq -r '.result.result.value // 0'
}

terminal_profile_counter=0
create_terminal() {
  local before after profile_name='Matrix native tmux'
  if [[ $separate_tmux_sessions == true ]]; then
    profile_name="Matrix native tmux $((terminal_profile_counter + 1))"
  fi
  before=$(visible_terminal_count)
  for _attempt in 1 2 3; do
    if [[ -n $minimal_terminal_extension ]]; then
      if [[ $minimal_terminal_profile == true ]]; then
        command 'Terminal: Create New Terminal' \
          >"$artifacts/create-terminal-command-${_attempt}.log" 2>&1 || true
      else
        command 'Regression: Create Minimal API Terminal' \
          >"$artifacts/create-terminal-command-${_attempt}.log" 2>&1 || true
      fi
      for _ in $(seq 1 60); do
        after=$(visible_terminal_count)
        [[ "$after" -gt "$before" ]] && return 0
        sleep .1
      done
      continue
    fi
    # Select the fixture's profile explicitly. In a Remote-SSH window the
    # generic New Terminal action can run before remote profile resolution has
    # adopted the user default and silently create the remote login shell.
    # Avoid shifted number-row accelerators here: Chromium can encode
    # Ctrl+Alt+Shift+1 as Ctrl+Alt+! depending on the active XKB layout.
    command 'Create New Terminal (With Profile)' \
      >"$artifacts/create-terminal-command-${_attempt}.log" 2>&1 || true
    sleep .3
    gui_type "$profile_name" >"$artifacts/create-terminal-profile-${_attempt}.log" 2>&1 || true
    gui_shortcut enter >>"$artifacts/create-terminal-profile-${_attempt}.log" 2>&1 || true
    # A cold Remote-SSH backend can accept the command well before its terminal
    # tab is materialized in the client. Do not retry the command during that
    # valid startup interval, as doing so creates duplicate terminals.
    # A CDP probe is a process/network round-trip, not a 100 ms in-process
    # check. Keep this bounded so a dropped automation shortcut is retried
    # promptly, while still allowing a cold remote backend to materialize.
    for _ in $(seq 1 60); do
      after=$(visible_terminal_count)
      if [[ "$after" -gt "$before" ]]; then
        terminal_profile_counter=$((terminal_profile_counter + 1))
        return 0
      fi
      sleep .1
    done
  done
  printf 'HARNESS FAIL: Create New Terminal produced no visible terminal after three verified attempts\n' |
    tee -a "$artifacts/results.log"
  "$driver" --port "$port" text >"$artifacts/create-terminal-failed-ui.txt" 2>&1 || true
  "$driver" --port "$port" eval \
    '({value:document.querySelector(".quick-input-widget input")?.value,visible:!!document.querySelector(".quick-input-widget")?.offsetParent,rows:[...document.querySelectorAll(".quick-input-list .monaco-list-row")].filter(e=>e.offsetParent).slice(0,20).map(e=>e.textContent.trim())})' \
    >"$artifacts/create-terminal-failed-quick-input.json" 2>&1 || true
  return 2
}

drag_active_terminal_to_editor() {
  local geometry x1 y1 x2 y2
  geometry=$("$driver" --port "$port" eval \
    '(()=>{const rows=[...document.querySelectorAll(".terminal-tabs-entry,.terminal-tabs .monaco-list-row,.single-terminal-tab")].filter(e=>e.offsetParent);const s=rows.find(e=>e.classList.contains("active")||e.classList.contains("focused"))||rows[0];const t=document.querySelector(".editor-group-container .editor-group")||document.querySelector(".editor-group-container");if(!s||!t)return null;const a=s.getBoundingClientRect(),b=t.getBoundingClientRect(),x=b.x+b.width/2,y=b.y+b.height/2;return {points:[a.x+a.width/2,a.y+a.height/2,x,y],source:{className:s.className,text:s.textContent.trim(),rect:[a.x,a.y,a.width,a.height]},target:{className:t.className,text:t.textContent.trim().slice(0,160),rect:[b.x,b.y,b.width,b.height],elementAtPoint:document.elementFromPoint(x,y)?.className}}})()')
  printf '%s\n' "$geometry" >"$artifacts/$phase-drag-geometry.json"
  "$driver" --port "$port" screenshot "$artifacts/$phase-drag-before.png" >/dev/null 2>&1 || true
  x1=$(jq -r '.result.result.value.points[0]' <<<"$geometry")
  y1=$(jq -r '.result.result.value.points[1]' <<<"$geometry")
  x2=$(jq -r '.result.result.value.points[2]' <<<"$geometry")
  y2=$(jq -r '.result.result.value.points[3]' <<<"$geometry")
  [[ "$x1" != null && "$x2" != null ]] || {
    printf 'FAIL: could not locate terminal tab/editor drop geometry\n' | tee -a "$artifacts/results.log"
    "$driver" --port "$port" eval \
      '([...document.querySelectorAll("[class*=terminal],[class*=editor-group]")].filter(e=>e.offsetParent).map(e=>({tag:e.tagName,cls:String(e.className),text:e.textContent.trim().slice(0,40),rect:(()=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()})).slice(0,100))' \
      >"$artifacts/drag-geometry-failure.json" 2>/dev/null || true
    return 1
  }
  gui_drag "$x1,$y1,$x2,$y2"
  "$driver" --port "$port" screenshot "$artifacts/$phase-drag-after.png" >/dev/null 2>&1 || true
}

visible_ids() {
    local panel editor
    local counts panel_count editor_count
    # For Remote-SSH, the remote pty service owns panel topology. The client
    # SQLite copy can be partially stale (not merely empty) while all rendered
    # terminals are already present, so use the visible GUI for placement and
    # verify process survival separately through tmux attachment checks.
    counts=$("$driver" --port "$port" eval \
      '(()=>{const rows=[...document.querySelectorAll(".terminal-tabs-entry")].filter(e=>e.offsetParent).length;const single=[...document.querySelectorAll(".single-terminal-tab")].filter(e=>e.offsetParent).length;return {panel:rows||single,editor:[...document.querySelectorAll(".editor-group-container .tabs-container .tab")].filter(e=>e.offsetParent&&e.querySelector(".terminal-tab")).length}})()' 2>/dev/null || true)
    panel_count=$(jq -r '.result.result.value.panel // 0' <<<"$counts" 2>/dev/null || printf 0)
    editor_count=$(jq -r '.result.result.value.editor // 0' <<<"$counts" 2>/dev/null || printf 0)
    panel=$(seq -s, 1 "$panel_count" 2>/dev/null || true)
    editor=$(seq -s, 1001 "$((1000 + editor_count))" 2>/dev/null || true)
    printf 'panel=%s editor=%s' "${panel:-none}" "${editor:-none}"
}

ids() {
  local db panel editor buffer all snapshot
  if [[ -n $external_launch || -n $remote_authority || ${VSCODE_TEST_MODE:-} == hidden-tmux-client ]]; then
    visible_ids
    return
  fi
  db=$(workspace_db)
  # Read every topology key in one SQLite snapshot. During revival the storage
  # service rewrites these keys independently; separate sqlite3 invocations can
  # otherwise combine two valid generations into an impossible overlap.
  snapshot=$(sqlite3 -json -cmd '.timeout 1000' "$db" \
    "begin; select key,cast(value as text) as value from ItemTable where key in ('terminal.integrated.layoutInfo','memento/workbench.parts.editor','terminal.integrated.bufferState'); commit;")
  panel=$(jq -r '.[] | select(.key == "terminal.integrated.layoutInfo") | .value' <<<"$snapshot" |
    jq -r '[.tabs[]?.terminals[]?.terminal] | unique | join(",")' 2>/dev/null || true)
  editor=$(jq -r '.[] | select(.key == "memento/workbench.parts.editor") | .value' <<<"$snapshot" |
    jq -r '[.. | objects | select(.id? == "workbench.editors.terminal") | .value | fromjson | .id] | unique | join(",")' 2>/dev/null || true)
  printf 'panel=%s editor=%s' "${panel:-none}" "${editor:-none}"
}

assert_unique_locations() {
  local label=$1 state panel editor id db buffer panel_pid editor_id editor_pid live_panel live_editor
  [[ -z $external_launch ]] || return 0
  state=$(ids)
  panel=${state#panel=}; panel=${panel%% *}
  editor=${state##* editor=}
  if [[ "$panel" != none && "$editor" != none ]]; then
    # During hard revival, a stale serialized panel claim is not a live
    # duplicate unless a panel terminal and terminal editor are both rendered.
    # A stale stored overlap is expected transiently while a real GUI move is
    # being persisted.  This oracle must never turn that transitional state
    # into an unbounded test run if DevTools is between renderer generations.
    read -r live_panel live_editor < <(timeout 8 "$driver" --port "$port" eval \
      '(()=>({panel:[...document.querySelectorAll(".terminal-instance")].filter(e=>e.offsetParent&&e.getBoundingClientRect().width>0&&e.getBoundingClientRect().height>0).length,editor:[...document.querySelectorAll(".editor-group-container .tabs-container .tab")].filter(e=>e.offsetParent&&e.querySelector(".terminal-tab")).length}))()' 2>/dev/null |
      jq -r '[.result.result.value.panel // 0,.result.result.value.editor // 0] | @tsv' 2>/dev/null || printf '0\t0')
    if [[ ${live_panel:-0} -eq 0 || ${live_editor:-0} -eq 0 ]]; then
      return 0
    fi
    while IFS= read -r id; do
      if tr ',' '\n' <<<"$editor" | grep -Fxq "$id"; then
    printf 'FAIL: %s has terminal ID %s in both panel and editor (%s)\n' \
      "$label" "$id" "$state" | tee -a "$artifacts/results.log"
    "$driver" --port "$port" text >"$artifacts/$label-ui.txt" 2>/dev/null || true
    "$driver" --port "$port" eval \
      '({editors:[...document.querySelectorAll(".editor-group-container .tabs-container .tab")].map(e=>e.textContent.trim()),terminals:[...document.querySelectorAll(".terminal-tabs-entry")].map(e=>e.textContent.trim()),terminalRows:[...document.querySelectorAll(".terminal-tabs .monaco-list-row")].filter(e=>e.offsetParent).map(e=>e.textContent.trim()),terminalInstances:[...document.querySelectorAll(".terminal-instance")].map(e=>({visible:!!e.offsetParent,parent:e.parentElement?.parentElement?.className,text:e.textContent.trim().slice(0,80)}))})' \
      >"$artifacts/$label-ui.json" 2>/dev/null || true
    return 1
      fi
    done < <(tr ',' '\n' <<<"$panel")

    db=$(workspace_db)
    buffer=$(sqlite3 -cmd '.timeout 1000' "$db" \
      "select cast(value as text) from ItemTable where key='terminal.integrated.bufferState';")
    while IFS= read -r id; do
      panel_pid=$(jq -r --argjson id "$id" '.state[]? | select(.id == $id) | .processDetails.pid // empty' <<<"$buffer" | head -n1)
      [[ -n "$panel_pid" ]] || continue
      while IFS= read -r editor_id; do
        editor_pid=$(jq -r --argjson id "$editor_id" '.state[]? | select(.id == $id) | .processDetails.pid // empty' <<<"$buffer" | head -n1)
        if [[ -n "$editor_pid" && "$panel_pid" == "$editor_pid" ]]; then
          printf 'FAIL: %s has process PID %s in panel ID %s and editor ID %s (%s)\n' \
            "$label" "$panel_pid" "$id" "$editor_id" "$state" | tee -a "$artifacts/results.log"
          return 1
        fi
      done < <(tr ',' '\n' <<<"$editor")
    done < <(tr ',' '\n' <<<"$panel")
  fi
}

wait_for() {
  local expected=$1 state visible
  for _ in $(seq 1 300); do
    state=$(ids)
    visible=$(visible_ids)
    if layout_matches "$state" "$expected" && layout_matches "$visible" "$expected"; then
      assert_unique_locations "wait-for-${phase}" || exit 1
      return
    fi
    sleep .1
  done
  printf 'FAIL: expected %s, got stored=%s visible=%s\n' "$expected" "$state" "$visible" | tee -a "$artifacts/results.log"
  "$driver" --port "$port" text >"$artifacts/failed-ui.txt" 2>/dev/null || true
  "$driver" --port "$port" screenshot "$artifacts/failed-ui.png" 2>/dev/null || true
  "$driver" --port "$port" eval \
    '({value:document.querySelector(".quick-input-widget input")?.value,visible:!!document.querySelector(".quick-input-widget")?.offsetParent,rows:[...document.querySelectorAll(".quick-input-list .monaco-list-row")].filter(e=>e.offsetParent).slice(0,10).map(e=>e.textContent.trim())})' \
    >"$artifacts/failed-quick-input.json" 2>/dev/null || true
  "$driver" --port "$port" eval '({global: globalThis.__terminalRestoreDiagnosis ?? null, dom: document.documentElement.dataset.terminalRestoreDiagnosis ?? null})' \
    >"$artifacts/terminal-restore-diagnosis.json" 2>/dev/null || true
  exit 1
}

wait_for_tmux_attachment() {
  local expected=${1:-1} attached=0
  # A cold Remote - SSH workbench may spend more than ten seconds activating
  # the resolver and its remote extension host after publishing the terminal
  # layout. Do not mistake that startup latency for a missing PTY attachment.
  for _ in $(seq 1 300); do
    attached=$(tmux display-message -p -t "$session" '#{session_attached}' 2>/dev/null || printf 0)
    [[ "$attached" -ge "$expected" ]] && return 0
    sleep .1
  done
  printf 'FAIL: restored terminal exists but tmux session %s has %s attached clients (expected >= %s)\n' \
    "$session" "$attached" "$expected" | tee -a "$artifacts/results.log"
  "$driver" --port "$port" text >"$artifacts/$phase-ui.txt" 2>/dev/null || true
  tmux list-sessions -F 'session=#{session_name} attached=#{session_attached}' \
    >"$artifacts/$phase-tmux-sessions.txt" 2>&1 || true
  return 1
}

wait_for_persisted_processes() {
	local expected=$1 db count
	# Two terminals can attach two tmux clients before the second VS Code PTY has
	# published its process-revival record. A topology record referring to that
	# pending PTY is not yet a valid restart fixture, so do not close the window
	# until the buffer state confirms every process has become durable.
	for _ in $(seq 1 300); do
		db=$(workspace_db)
		count=$(sqlite3 -cmd '.timeout 1000' "$db" \
			"select cast(value as text) from ItemTable where key='terminal.integrated.bufferState';" 2>/dev/null |
			jq '[.state[]? | select(.processDetails?.pid != null)] | length' 2>/dev/null || printf 0)
		if [[ ${count:-0} -ge $expected ]]; then
			return 0
		fi
		sleep .1
	done
	printf 'FAIL: only %s of %s terminal processes reached durable buffer state before restart\n' \
		"${count:-0}" "$expected" | tee -a "$artifacts/results.log"
	return 1
}

wait_for_rendered_panel_instance() {
	local count=0
	# Restoring the editor and publishing the panel topology happen before the
	# asynchronously recreated panel PTY has mounted its visible xterm surface.
	# The user-visible invariant is that this instance eventually renders after
	# focusing the panel, not that it is synchronous with the layout record.
	for _ in $(seq 1 300); do
		count=$($driver --port "$port" eval \
			'[...document.querySelectorAll(".xterm")].filter(e=>e.offsetParent&&!e.closest(".editor-group-container")&&e.getBoundingClientRect().width>0&&e.getBoundingClientRect().height>0).length' 2>/dev/null |
			jq -r '.result.result.value // 0' 2>/dev/null || printf 0)
		[[ ${count:-0} -ge 1 ]] && return 0
		sleep .1
	done
	printf 'FAIL: terminal panel tab was stored but no terminal instance rendered after focus\n' | tee -a "$artifacts/results.log"
	"$driver" --port "$port" text >"$artifacts/$phase-panel-mount-failure-ui.txt" 2>/dev/null || true
	"$driver" --port "$port" screenshot "$artifacts/$phase-panel-mount-failure-ui.png" 2>/dev/null || true
	"$driver" --port "$port" eval \
		'({panelTabs:[...document.querySelectorAll(".terminal-tabs-entry,.terminal-tabs .monaco-list-row,.single-terminal-tab")].filter(e=>e.offsetParent).map(e=>({text:e.textContent.trim(),className:e.className})),instances:[...document.querySelectorAll(".terminal-instance")].map(e=>({visible:!!e.offsetParent,text:e.textContent.trim().slice(0,100),className:e.className}))})' \
		>"$artifacts/$phase-panel-mount-failure-ui.json" 2>/dev/null || true
	return 1
}

focus_visible_panel_terminal() {
	local geometry x y
	# `Terminal: Focus Terminal` follows the globally active terminal, which can
	# be the restored editor. A user checking the terminal-area tab clicks that
	# tab, so do the same through native X11 input.
	geometry=$($driver --port "$port" eval \
		'(()=>{const e=[...document.querySelectorAll(".terminal-tabs-entry,.terminal-tabs .monaco-list-row,.single-terminal-tab")].find(e=>e.offsetParent);if(!e)return null;const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()' 2>/dev/null || true)
	x=$(jq -r '.result.result.value[0] // empty' <<<"$geometry" 2>/dev/null || true)
	y=$(jq -r '.result.result.value[1] // empty' <<<"$geometry" 2>/dev/null || true)
	[[ -n $x && -n $y ]] || {
		printf 'FAIL: stored terminal panel tab had no visible tab geometry to focus\n' | tee -a "$artifacts/results.log"
		return 1
	}
	gui_click "$x,$y"
}

assert_exact_native_clients() {
  local expected=$1 sample count stable=0 complete expected_map
  if [[ $separate_tmux_sessions == true ]]; then
    expected_map=$(jq -cn --arg session "$session" --argjson count "$expected" \
      'reduce range(1; $count+1) as $i ({}; .[$session + "-" + ($i|tostring)] = 1)')
  else
    expected_map=$(jq -cn --arg session "$session" --argjson count "$expected" '{($session):$count}')
  fi
  # Check only settled end states, never delay the crash/move stimulus.
  # Capture every sample so a transient mismatch is not silently discarded.
  for sample in $(seq 1 30); do
    timeout 10 tmux list-clients -F '#{session_name}|#{client_pid}|#{client_tty}' 2>/dev/null |
      awk -F '|' -v session="$session" '$1 == session || index($1, session "-") == 1' \
      >"$artifacts/$phase-final-clients-$sample.txt" || true
    count=$(wc -l <"$artifacts/$phase-final-clients-$sample.txt")
    complete=false
    if python3 "$(dirname "${BASH_SOURCE[0]}")/assert-tmux-client-counts.py" \
      "$expected_map" "$artifacts/$phase-final-clients-$sample.txt" \
      >"$artifacts/$phase-final-client-oracle-$sample.json" 2>&1; then
      complete=true
    fi
    if [[ $count == "$expected" && $complete == true ]]; then
      stable=$((stable + 1))
      [[ $stable -ge 3 ]] && return 0
    else
      stable=0
    fi
    sleep 1
  done
  printf 'FAIL: %s has %s tmux clients, expected exactly %s with correct session identities\n' \
    "$phase" "$count" "$expected" | tee -a "$artifacts/results.log"
  "$driver" --port "$port" text >"$artifacts/$phase-client-count-failure-ui.txt" 2>&1 || true
  "$driver" --port "$port" screenshot "$artifacts/$phase-client-count-failure.png" || true
  return 1
}

reveal_panel_if_hidden() {
  local visible
  visible=$($driver --port "$port" eval \
    '!!document.querySelector(".part.panel")?.offsetParent' 2>/dev/null |
    jq -r '.result.result.value // false')
  if [[ $visible != true ]]; then
    command 'View: Toggle Panel Visibility'
  fi
}

: >"$artifacts/results.log"
kill_build
phase=create-and-move
if [[ ${VSCODE_RAPID_CLOSE_INITIAL_WORKSPACE_FILE:-0} == 1 ]]; then
  initial_workspace_file="$base/rapid-close-initial.code-workspace"
  jq -n --arg folder "$workspace" '{folders:[{path:$folder}]}' >"$initial_workspace_file"
  workspace=$initial_workspace_file
fi
launch

if [[ ${VSCODE_TEST_MODE:-} == harness-smoke ]]; then
  # Exercise the same native-input and lifecycle adapters without seeding
  # terminal state or treating terminal restoration as harness readiness.
  for smoke_cycle in 1 2; do
    phase="harness-smoke-$smoke_cycle"
    gui_shortcut ctrl+p
    gui_type README.md
    smoke_ready=false
    for _ in $(seq 1 60); do
      ui=$("$driver" --port "$port" eval \
        '({input:document.querySelector(".quick-input-widget input")?.value,rows:[...document.querySelectorAll(".quick-input-list .monaco-list-row")].filter(e=>e.offsetParent).map(e=>e.textContent)})')
      if jq -e '.result.result.value | .input == "README.md" and any(.rows[]; contains("README.md"))' <<<"$ui" >/dev/null; then
        smoke_ready=true; break
      fi
      sleep .2
    done
    [[ $smoke_ready == true ]] || { echo 'HARNESS FAIL: Quick Open did not receive/resolve the requested filename'; exit 2; }
    gui_shortcut enter
    smoke_ready=false
    for _ in $(seq 1 60); do
      geometry=$("$driver" --port "$port" eval \
        '(()=>{let e=[...document.querySelectorAll(".part.editor .tab")].find(e=>e.offsetParent&&e.textContent.includes("README.md"));if(!e)return null;let r=e.getBoundingClientRect();return `${r.x+r.width/2},${r.y+r.height/2}`})()' | jq -r '.result.result.value // empty')
      [[ -z $geometry ]] || { smoke_ready=true; break; }
      sleep .2
    done
    [[ $smoke_ready == true ]] || { echo 'HARNESS FAIL: Quick Open did not open the visible README tab'; exit 2; }
    gui_click "$geometry"
    "$driver" --port "$port" screenshot "$artifacts/$phase.png"
    "$driver" --port "$port" text >"$artifacts/$phase.txt"
    close_test_window_gracefully
    [[ $smoke_cycle == 2 ]] || launch
  done
  printf 'PASS: harness GUI smoke (keyboard, mouse, screenshot, normal close and reopen)\n' | tee -a "$artifacts/results.log"
  exit 0
fi

if [[ ${VSCODE_TEST_MODE:-bidirectional} == reload-close-during-startup ]]; then
  source "${VSCODE_RAPID_CLOSE_SCRIPT:-$(dirname "${BASH_SOURCE[0]}")/reload-close-during-startup.sh}"
  exit 0
fi

if [[ ${VSCODE_TEST_MODE:-bidirectional} == save-workspace-mixed-reload \
    || ${VSCODE_TEST_MODE:-bidirectional} == save-workspace-mixed-close-reopen ]]; then
  create_terminal
  wait_for 'panel=[0-9]* editor=none'
  create_terminal
  wait_for 'panel=[0-9]*,[0-9]* editor=none'
  create_terminal
  wait_for 'panel=[0-9]*,[0-9]*,[0-9]* editor=none'
  command 'Terminal: Move Terminal into Editor Area'
  wait_for 'panel=[0-9]*,[0-9]* editor=[0-9]*'
  workspace_file="$workspace/save-workspace-mixed.code-workspace"
	before_save_time_origin=
	if [[ -n $remote_authority ]]; then
		before_save_time_origin=$($driver --port "$port" eval 'performance.timeOrigin' |
			jq -r '.result.result.value // empty')
	fi
  "$driver" --port "$port" text >"$artifacts/mixed-before-save-ui.txt"
  save_workspace_as_gui "$workspace_file"
	"$driver" --port "$port" text >"$artifacts/mixed-after-save-ui.txt"
	if [[ -n $remote_authority ]]; then
		# Saving a remote folder as a workspace reloads the renderer. A changed
		# title is not sufficient: it occurs before the old renderer unloads.
		# Wait for a genuinely new renderer and for its remote workbench to finish
		# activation before inspecting topology or its workspace database.
		save_reload_ready=false
		for _ in $(seq 1 480); do
			current_time_origin=$($driver --port "$port" eval 'performance.timeOrigin' 2>/dev/null |
				jq -r '.result.result.value // empty' 2>/dev/null || true)
			body=$($driver --port "$port" text 2>/dev/null || true)
			if [[ -n $current_time_origin && $current_time_origin != "$before_save_time_origin" ]] \
					&& grep -Fq "SSH: ${remote_authority#ssh-remote+}" <<<"$body" \
					&& ! grep -Eqi 'Reconnecting to SSH|Opening Remote|Activating Extensions|cannot reconnect|please reload window' <<<"$body"; then
				save_reload_ready=true
				break
			fi
			sleep .25
		done
		if [[ $save_reload_ready != true ]]; then
			printf 'HARNESS FAIL: Save Workspace As did not finish its remote renderer reload\n' |
				tee -a "$artifacts/results.log"
			exit 2
		fi
	fi
	wait_for 'panel=[0-9]*,[0-9]* editor=[0-9]*'
	"$driver" --port "$port" text >"$artifacts/mixed-after-save-reload-ui.txt"
  # Preserve the authoritative saved-workspace state before the explicit
  # reload in every environment. For an external Windows client,
  # workspace_db first pulls the client state; local and Linux Remote-SSH
  # profiles can be read directly.
  pre_reload_db=$(workspace_db "$workspace_file")
  # The live database commonly has committed rows in its WAL. A plain file
  # copy can therefore produce a valid-looking but incomplete snapshot.
  sqlite3 -cmd '.timeout 5000' "$pre_reload_db" \
    ".backup '$artifacts/mixed-before-reload-state.vscdb'"
  phase=mixed-after-reload-window
  before_reload_time_origin=$($driver --port "$port" eval 'performance.timeOrigin' 2>/dev/null |
    jq -r '.result.result.value // empty' 2>/dev/null || true)
  command 'Developer: Reload Window' >/dev/null 2>&1 || true
  reload_ready=false
  for _ in $(seq 1 480); do
    current_time_origin=$($driver --port "$port" eval 'performance.timeOrigin' 2>/dev/null |
      jq -r '.result.result.value // empty' 2>/dev/null || true)
    body=$("$driver" --port "$port" text 2>/dev/null || true)
    if [[ -n $current_time_origin && $current_time_origin != "$before_reload_time_origin" ]] \
        && { [[ -z $remote_authority ]] || grep -Fq "SSH: ${remote_authority#ssh-remote+}" <<<"$body"; } \
        && ! grep -Eqi 'Reconnecting to SSH|Opening Remote|Activating Extensions|cannot reconnect|please reload window' <<<"$body"; then
      reload_ready=true
      break
    fi
    sleep .25
  done
  if [[ $reload_ready != true ]]; then
    printf 'HARNESS FAIL: Reload Window did not finish a new connected renderer generation\n' |
      tee -a "$artifacts/results.log"
    exit 2
  fi
  wait_for 'panel=[0-9]*,[0-9]* editor=[0-9]*'
  "$driver" --port "$port" text >"$artifacts/mixed-after-reload-ui.txt"
  if [[ ${VSCODE_TEST_MODE:-bidirectional} == save-workspace-mixed-close-reopen ]]; then
    close_test_window_gracefully
    phase=mixed-after-gui-close-reopen
    workspace=$workspace_file
    launch
    reveal_panel_if_hidden
    wait_for 'panel=[0-9]*,[0-9]* editor=[0-9]*'
    "$driver" --port "$port" text >"$artifacts/mixed-after-gui-close-reopen-ui.txt"
    assert_exact_native_clients 3
    kill_build
    printf 'PASS: extension-free mixed layout survived Save Workspace As, Reload Window, and GUI close/reopen\n' |
      tee -a "$artifacts/results.log"
    exit 0
  fi
  assert_exact_native_clients 3
  kill_build
  printf 'PASS: extension-free mixed terminal layout survived Save Workspace As and Reload Window\n' |
    tee -a "$artifacts/results.log"
  exit 0
fi

if [[ ${VSCODE_TEST_MODE:-bidirectional} == save-workspace-panel-layout ]]; then
  create_terminal
  if [[ ${VSCODE_SAVE_RENAME_TERMINALS:-0} == 1 ]]; then rename_active_terminal save-close-a; fi
  wait_for 'panel=[0-9]* editor=none'
  create_terminal
  if [[ ${VSCODE_SAVE_RENAME_TERMINALS:-0} == 1 ]]; then rename_active_terminal save-close-b; fi
  wait_for 'panel=[0-9]*,[0-9]* editor=none'
  create_terminal
  if [[ ${VSCODE_SAVE_RENAME_TERMINALS:-0} == 1 ]]; then rename_active_terminal save-close-c; fi
  wait_for 'panel=[0-9]*,[0-9]*,[0-9]* editor=none'
  workspace_file="$workspace/save-workspace-layout.code-workspace"
  before_save_time_origin=
  if [[ -n $remote_authority ]]; then
    before_save_time_origin=$($driver --port "$port" eval 'performance.timeOrigin' |
      jq -r '.result.result.value // empty')
  fi
  "$driver" --port "$port" text >"$artifacts/before-save-workspace-ui.txt"
  save_workspace_as_gui "$workspace_file"
  if [[ -n $remote_authority ]]; then
    # The title changes before the old renderer unloads. Require a new renderer
    # generation as well as a connected remote workbench, otherwise the test
    # can kill VS Code in the middle of the Save Workspace migration.
    remote_label=${remote_authority#ssh-remote+}
    workspace_reconnected=false
    for _ in $(seq 1 480); do
      current_time_origin=$($driver --port "$port" eval 'performance.timeOrigin' 2>/dev/null |
        jq -r '.result.result.value // empty' 2>/dev/null || true)
      body=$("$driver" --port "$port" text 2>/dev/null || true)
      if [[ -n $current_time_origin && $current_time_origin != "$before_save_time_origin" ]] \
          && grep -Fq "SSH: $remote_label" <<<"$body" \
          && ! grep -Eqi 'Reconnecting to SSH|Opening Remote|Activating Extensions|cannot reconnect|please reload window' <<<"$body"; then
        workspace_reconnected=true
        break
      fi
      sleep .25
    done
    if [[ $workspace_reconnected != true ]]; then
      printf 'HARNESS FAIL: saved remote workspace did not finish its renderer reload\n' |
        tee -a "$artifacts/results.log"
      exit 2
    fi
  else
    sleep 3
  fi
  "$driver" --port "$port" text >"$artifacts/after-save-workspace-ui.txt"
  if [[ ${VSCODE_SAVE_CLOSE_WAIT_FOR_TERMINALS:-0} == 1 ]]; then
    wait_for 'panel=[0-9]*,[0-9]*,[0-9]* editor=none'
  fi
  printf 'save-workspace-before-close wait-for-terminals=%s\n' \
    "${VSCODE_SAVE_CLOSE_WAIT_FOR_TERMINALS:-0}" | tee -a "$artifacts/results.log"
  restart_test_build

  phase=after-save-workspace-reopen
  workspace=$workspace_file
  launch
  # A saved workspace can legitimately reopen with the panel hidden. Reveal
  # the terminal view through the same command a user would invoke before
  # asserting its GUI topology; if restoration failed this creates at most one
  # terminal and the expected three-terminal assertion still fails.
  command 'Terminal: Focus Terminal'
  wait_for 'panel=[0-9]*,[0-9]*,[0-9]* editor=none'
  "$driver" --port "$port" text >"$artifacts/after-save-workspace-reopen-ui.txt"
  assert_exact_native_clients 3
  printf 'PASS: Save Workspace As retained three panel terminals\n' |
    tee -a "$artifacts/results.log"
  exit 0
fi

if [[ ${VSCODE_TEST_MODE:-bidirectional} == seeded-overlap-revival ]]; then
  # Wait for the durable topology after each creation. Sampling the debounced
  # layout after a fixed short sleep can miss the second write and create an
  # unintended third terminal before this seeded two-claim fixture begins.
  create_terminal
  wait_for 'panel=[0-9]* editor=none'
  create_terminal
  wait_for 'panel=[0-9]*,[0-9]* editor=none'
  command 'Terminal: Move Terminal into Editor Area'
  wait_for 'panel=[0-9]* editor=[0-9]*'
  printf 'overlap-seed-valid %s\n' "$(ids)" | tee -a "$artifacts/results.log"
  valid_state=$(ids)
  valid_panel=${valid_state#panel=}; valid_panel=${valid_panel%% *}
  valid_editor=${valid_state##* editor=}
  expected_claims=$(printf '%s\n%s\n' "$valid_panel" "$valid_editor" | tr ',' '\n' | grep -vc '^none$')
  kill_build

  db=$(workspace_db)
  editor_id=$(sqlite3 -cmd '.timeout 1000' "$db" \
    "select cast(value as text) from ItemTable where key='memento/workbench.parts.editor';" |
    jq -r '[.. | objects | select(.id? == "workbench.editors.terminal") | .value | fromjson | .id][0]')
  buffer=$(sqlite3 -cmd '.timeout 1000' "$db" \
    "select cast(value as text) from ItemTable where key='terminal.integrated.bufferState';")
  tagged_buffer=$(jq -c --argjson id "$editor_id" \
    '.state |= map(.processDetails.isOrphan = true | if .id == $id then .processDetails.title = "overlap-regression-target" else . end)' \
    <<<"$buffer")
  sqlite3 -cmd '.timeout 1000' "$db" \
    "update ItemTable set value=cast('$(sed "s/'/''/g" <<<"$tagged_buffer")' as blob) where key='terminal.integrated.bufferState';"
  layout=$(sqlite3 -cmd '.timeout 1000' "$db" \
    "select cast(value as text) from ItemTable where key='terminal.integrated.layoutInfo';")
  corrupted=$(jq -c --argjson id "$editor_id" \
    '.tabs += [{"isActive":false,"activePersistentProcessId":$id,"terminals":[{"relativeSize":1,"terminal":$id}]}]' \
    <<<"$layout")
  sqlite3 -cmd '.timeout 1000' "$db" \
    "update ItemTable set value=cast('$(sed "s/'/''/g" <<<"$corrupted")' as blob) where key='terminal.integrated.layoutInfo';"
  if [[ -n $external_push_state ]]; then
    "$external_push_state" "$db"
  fi
  if [[ -n $external_launch ]]; then
    printf 'overlap-seed-corrupted external-db=%s\n' "$db" | tee -a "$artifacts/results.log"
  else
    printf 'overlap-seed-corrupted %s\n' "$(ids)" | tee -a "$artifacts/results.log"
  fi

  phase=overlap-revival-after-restart
  launch
  sleep 2
  state=$(ids)
  printf 'overlap-revival-after-restart %s\n' "$state" | tee -a "$artifacts/results.log"
  ui=$($driver --port "$port" eval \
    '({editors:[...document.querySelectorAll(".editor-group-container .tabs-container .tab")].map(e=>e.textContent.trim()),terminalEditorTabs:[...document.querySelectorAll(".editor-group-container .tabs-container .tab")].filter(e=>e.offsetParent&&e.querySelector(".terminal-tab")).length,panelInstances:[...document.querySelectorAll(".panel .terminal-instance")].filter(e=>e.offsetParent).length})')
  terminal_editor_tabs=$(jq -r '.result.result.value.terminalEditorTabs' <<<"$ui")
  panel_instances=$(jq -r '.result.result.value.panelInstances' <<<"$ui")
  latest_log=$(find "$profile/logs" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | sort | tail -1 || true)
  # Remote - SSH probes cloud metadata with four hidden, transient "Check
  # remote" terminals. They are infrastructure noise, not revival claims.
  if [[ -n $external_launch ]]; then
    target_ctor_count=1
  else
    target_ctor_count=$(rg 'terminalInstance#ctor' "$latest_log/terminal.log" 2>/dev/null |
      grep -Fv '"name":"Check remote"' | wc -l)
  fi
  # A full local client crash also terminates Electron's pty-host utility. In
  # that fallback path, obsolete numeric PTY ids can remain in backend metadata
  # but are not attachable claims and do not render terminals. The user-visible
  # invariant is one constructor, one editor tab, and no panel instance; making
  # stale, dead backend ids part of this oracle incorrectly conflates missing-
  # PTY recovery with live overlapping-claim arbitration.
  [[ "$terminal_editor_tabs" -eq 1 && "$panel_instances" -eq 0 && "$target_ctor_count" -eq 1 ]] || {
    printf 'FAIL: overlapping claim produced state=%s terminal-editor-tabs=%s visible-panel-instances=%s constructors=%s all-editors=%s\n' \
      "$state" "$terminal_editor_tabs" "$panel_instances" "$target_ctor_count" \
      "$(jq -c '.result.result.value.editors' <<<"$ui")" | tee -a "$artifacts/results.log"
    exit 1
  }
  kill_build
  printf 'PASS: startup resolved overlapping panel/editor revival claims\n' | tee -a "$artifacts/results.log"
  exit 0
fi

if [[ ${VSCODE_TEST_MODE:-bidirectional} == drag-location-race ]]; then
  create_terminal
  wait_for 'panel=[0-9]* editor=none'
  command 'Terminal: Focus Terminal'
  # Native tab dragging moves the entire terminal group, not one pane inside a
  # multi-terminal group. Drag a one-terminal tab, then create the independent
  # panel terminal used to test the persisted mixed topology.
  state=$(ids)
  visible=$(visible_ids)
  for _attempt in $(seq 1 5); do
    if ! drag_active_terminal_to_editor; then
      sleep .2
      continue
    fi
    # Each CDP evaluation is a process round-trip (and is particularly costly
    # through the Windows VM tunnel), so use a bounded number of probes rather
    # than hundreds of nominal 5 ms polls.
    for _ in $(seq 1 20); do
      state=$(ids)
      visible=$(visible_ids)
      # The drag is a rendered UI action. Its visible destination is immediate,
      # while SQLite can lag through the normal topology debounce; retrying on
      # storage here can drag newly created terminals and corrupt the fixture.
      [[ "$visible" == 'panel=none editor='[0-9]* ]] && break 2
      sleep .05
    done
  done
  [[ "$visible" == 'panel=none editor='[0-9]* ]] || {
    printf 'HARNESS FAIL: drag did not move a terminal (stored=%s visible=%s)\n' "$state" "$visible" |
      tee -a "$artifacts/results.log"
    "$driver" --port "$port" text >"$artifacts/drag-failed-ui.txt" 2>&1 || true
    "$driver" --port "$port" eval \
      '({panel:[...document.querySelectorAll(".terminal-tabs-entry,.terminal-tabs .monaco-list-row,.single-terminal-tab")].filter(e=>e.offsetParent).map(e=>({text:e.textContent.trim(),className:e.className})),editors:[...document.querySelectorAll(".editor-group-container .tabs-container .tab")].filter(e=>e.offsetParent).map(e=>({text:e.textContent.trim(),className:e.className}))})' \
      >"$artifacts/drag-failed-topology.json" 2>&1 || true
    exit 2
  }
  create_terminal
  wait_for 'panel=[0-9]* editor=[0-9]*'
	# A remote terminal tab can enter the workbench before its pty/tmux client is
	# actually attached. The regression targets the subsequent location-write
	# race, so first prove both persistent processes are fully initialized.
	wait_for_tmux_attachment 2
	sleep 1
  printf 'drag-race-immediate %s\n' "$(ids)" | tee -a "$artifacts/results.log"
  db=$(workspace_db)
  cp "$db" "$artifacts/drag-race-immediate-state.vscdb"
	# New processes are not required to publish a complete buffer-state record
	# before VS Code has run a persistence lifecycle. A hard crash directly
	# after creation therefore cannot distinguish an intentional unsaved state
	# from a regression. First use the exact native close gesture to seed a
	# durable, user-observable recovery snapshot. The hard variant then kills a
	# subsequently restored workbench, so it remains a real crash-consistency
	# test without imposing a false instant-durability contract.
	if [[ ${VSCODE_RESTART_MODE:-hard} == hard ]]; then
		phase=drag-race-seed-normal-close
		close_test_window_gracefully
		wait_for_persisted_processes 2
		db=$(workspace_db)
		cp "$db" "$artifacts/drag-race-after-seed-close-state.vscdb"

		phase=drag-race-after-seed-restart
		launch
		focus_visible_panel_terminal
		wait_for 'panel=[0-9]* editor=[0-9]*'
		wait_for_rendered_panel_instance || exit 1
		wait_for_tmux_attachment 2
		# This invocation follows the configured hard path and deliberately
		# bypasses a second persistence snapshot.
		restart_test_build
	else
		# The graceful path must use the native close gesture, which is when VS
		# Code writes the final process-revival buffer. Calling kill_build here
		# bypasses that user-visible lifecycle.
		restart_test_build
		wait_for_persisted_processes 2
		db=$(workspace_db)
		cp "$db" "$artifacts/drag-race-after-close-state.vscdb"
	fi

	phase=drag-race-after-restart
	launch
	focus_visible_panel_terminal
  # A remote backend can restore the editor immediately, then create a fallback
  # panel process whose persistent ID is published a little later. Wait for the
  # durable two-location topology instead of sampling during that valid revival
  # interval and reporting an already-created panel terminal as missing.
  wait_for 'panel=[0-9]* editor=[0-9]*'
	wait_for_rendered_panel_instance || exit 1
  state=$(ids)
  printf 'drag-race-after-restart %s\n' "$state" | tee -a "$artifacts/results.log"
  db=$(workspace_db)
  cp "$db" "$artifacts/drag-race-after-restart-state.vscdb"
  assert_unique_locations drag-race-after-restart
  panel=${state#panel=}; panel=${panel%% *}
  editor=${state##* editor=}
  [[ "$panel" != none && "$editor" != none ]] || {
    printf 'FAIL: dragged terminal and untouched panel terminal were not both restored\n' | tee -a "$artifacts/results.log"
    exit 1
  }
  assert_exact_native_clients 2
  printf 'PASS: drag-to-editor handoff is immediately crash-consistent\n' | tee -a "$artifacts/results.log"
  exit 0
fi

if [[ ${VSCODE_TEST_MODE:-bidirectional} == mixed-id-collision ]]; then
  create_terminal
  wait_for 'panel=[0-9]* editor=none'
  command 'Terminal: Move Terminal into Editor Area'
  wait_for 'panel=none editor=[0-9]*'
  create_terminal
  wait_for 'panel=[0-9]* editor=[0-9]*'
  command 'Terminal: Focus Terminal'
  command 'Terminal: Move Terminal into Editor Area'
  wait_for 'panel=none editor=[0-9]*,[0-9]*'
  create_terminal
  wait_for 'panel=[0-9]* editor=[0-9]*,[0-9]*'
  printf 'mixed-before-kill %s\n' "$(ids)" | tee -a "$artifacts/results.log"
  for mixed_cycle in $(seq 1 "${VSCODE_MIXED_RESTART_CYCLES:-1}"); do
  restart_test_build

	phase="mixed-post-kill-restart-$mixed_cycle"
	launch
	# A hard restart may correctly revive the panel terminal while restoring the
	# panel itself as hidden. Prove that all three original processes attached
	# before using the visible GUI to reveal the terminal view; this prevents the
	# focus command from masking a missing revival by creating a replacement.
	wait_for_tmux_attachment 3
	reveal_panel_if_hidden
	wait_for 'panel=[0-9]* editor=[0-9]*,[0-9]*'
  state=$(ids)
  printf 'mixed-post-restart %s\n' "$state" | tee -a "$artifacts/results.log"
  panel=${state#panel=}; panel=${panel%% *}
  editor=${state##* editor=}
  [[ "$panel" != none && "$editor" == *,* ]] || {
    printf 'FAIL: expected one panel and two editor terminals after restart\n' | tee -a "$artifacts/results.log"
    exit 1
  }
  if tr ',' '\n' <<<"$editor" | grep -Fxq "$panel"; then
    printf 'FAIL: restored panel ID %s collides with editor IDs %s\n' "$panel" "$editor" |
      tee -a "$artifacts/results.log"
    exit 1
  fi
  assert_exact_native_clients 3
  if [[ ${VSCODE_ASSERT_LATE_PANEL_LAYOUT:-0} == 1 ]]; then
    for sample in $(seq 1 10); do
      state=$(ids)
      visible=$(visible_ids)
      printf 'stored=%s visible=%s\n' "$state" "$visible" >>"$artifacts/$phase-late-topology.txt"
      if ! layout_matches "$state" 'panel=[0-9]* editor=[0-9]*,[0-9]*' || ! layout_matches "$visible" 'panel=[0-9]* editor=[0-9]*,[0-9]*'; then
        "$driver" --port "$port" screenshot "$artifacts/$phase-late-topology.png" || true
        "$driver" --port "$port" text >"$artifacts/$phase-late-topology-ui.txt" 2>&1 || true
        printf 'FAIL: late native topology changed: stored=%s visible=%s\n' "$state" "$visible" | tee -a "$artifacts/results.log"
        exit 1
      fi
      sleep 1
    done
  fi
  done
  printf 'PASS: mixed panel/editor restoration assigned globally unique terminal IDs\n' |
    tee -a "$artifacts/results.log"
  exit 0
fi

create_terminal
wait_for 'panel=[0-9]* editor=none'

if [[ ${VSCODE_TEST_MODE:-bidirectional} == hidden-tmux-client ]]; then
  source "$(dirname "${BASH_SOURCE[0]}")/hidden-tmux-client-regression.sh"
  exit $?
fi

if [[ ${VSCODE_TEST_MODE:-bidirectional} == missing-pty-editor-title ]]; then
  command 'Terminal: Move Terminal into Editor Area'
  wait_for 'panel=none editor=[0-9]*'
  rename_active_terminal missing-pty-title-marker
  # A visible rename alone is not enough: the fallback assertion below depends
  # on the editor serializer having captured this exact explicit title.
  title_persisted=false
  for _ in $(seq 1 60); do
    editor_title=$($driver --port "$port" eval \
      '([...document.querySelectorAll(".editor-group-container .tabs-container .tab")].filter(e=>e.offsetParent).map(e=>e.textContent.trim()))' 2>/dev/null || true)
    if jq -e '.result.result.value | any(contains("missing-pty-title-marker"))' <<<"$editor_title" >/dev/null; then
      title_persisted=true
      break
    fi
    sleep .1
  done
  if [[ $title_persisted != true ]]; then
    printf 'HARNESS FAIL: terminal editor rename was not visibly applied before missing-PTY recovery\n' |
      tee -a "$artifacts/results.log"
    printf '%s\n' "$editor_title" >"$artifacts/missing-pty-editor-title-before-restart-tabs.json"
    exit 2
  fi
  sleep 1
  # Model the user-visible close/reopen lifecycle. The unavailable PTY is
  # established below by detaching the tmux client, not by killing VS Code.
  restart_test_build

  db=$(workspace_db)
  editor_state=$(sqlite3 -cmd '.timeout 1000' "$db" \
    "select cast(value as text) from ItemTable where key='memento/workbench.parts.editor';")
  printf '%s\n' "$editor_state" >"$artifacts/missing-pty-editor-title-before-corruption.json"
  # Reproduce a genuinely unavailable persistent PTY without editing VS Code's
  # database behind its storage service.  tmux survives, while detaching its
  # client makes the backend's saved pty disappear and forces the restored
  # editor to relaunch the serialized tmux command.
  tmux detach-client -s "$session" 2>/dev/null || true
  for _ in $(seq 1 100); do
    [[ $(tmux display-message -p -t "$session" '#{session_attached}' 2>/dev/null || printf 0) -eq 0 ]] && break
    sleep .05
  done
  printf '%s\n' "$editor_state" >"$artifacts/missing-pty-editor-title-after-corruption.json"

  phase=missing-pty-editor-title-after-restart
  launch
  wait_for 'panel=none editor=[0-9]*'
  title_restored=false
  for _ in $(seq 1 300); do
    if "$driver" --port "$port" eval \
      '([...document.querySelectorAll(".editor-group-container .tabs-container .tab")].filter(e=>e.offsetParent).map(e=>e.textContent.trim()))' 2>/dev/null |
        jq -e '.result.result.value | any(contains("missing-pty-title-marker"))' >/dev/null; then
      title_restored=true
      break
    fi
    sleep .1
  done
  if [[ -n $external_pull_state ]]; then
    db=$(workspace_db)
  fi
  restored_editor_state=$(sqlite3 -cmd '.timeout 1000' "$db" \
    "select cast(value as text) from ItemTable where key='memento/workbench.parts.editor';")
  if [[ $title_restored != true ]]; then
    printf 'FAIL: terminal editor fallback relaunched the process but lost its explicit title\n' |
      tee -a "$artifacts/results.log"
    printf '%s\n' "$restored_editor_state" >"$artifacts/$phase-editor-state.json"
    exit 1
  fi
  assert_exact_native_clients 1
  printf 'PASS: missing-pty terminal editor fallback retained its explicit title\n' |
    tee -a "$artifacts/results.log"
  exit 0
fi

if [[ ${VSCODE_TEST_MODE:-bidirectional} == process-reattach ]]; then
  command 'Terminal: Focus Terminal'
  rename_active_terminal native-reattach-marker
  title_set=false
  for _ in $(seq 1 40); do
    ui=$($driver --port "$port" eval \
      '([...document.querySelectorAll(".terminal-tabs-entry,.terminal-tabs .monaco-list-row,.single-terminal-tab")].filter(e=>e.offsetParent).map(e=>e.textContent.trim()))')
    if jq -e '.result.result.value | any(contains("native-reattach-marker"))' <<<"$ui" >/dev/null; then
      title_set=true
      break
    fi
    sleep .1
  done
  [[ $title_set == true ]] || {
    printf 'HARNESS FAIL: explicit terminal title was not applied before restart\n' |
      tee -a "$artifacts/results.log"
    printf '%s\n' "$ui" >"$artifacts/process-reattach-before-restart-terminal-tabs.json"
    exit 2
  }
  # Seeing the rename in the DOM only proves that the synchronous UI update
  # happened. Give the terminal state/backend persistence cycle time to publish
  # the title before testing restoration; otherwise this case accidentally
  # tests an immediate crash during rename rather than process reattachment.
  sleep 1
  wait_for_tmux_attachment 1
  printf 'process-reattach-before-restart %s attached=%s\n' "$(ids)" \
    "$(tmux display-message -p -t "$session" '#{session_attached}')" | tee -a "$artifacts/results.log"
  db=$(workspace_db)
  cp "$db" "$artifacts/process-reattach-before-restart-state.vscdb"
  # Exercise the same close path as a user closing the VS Code window. A hard
  # kill skips VS Code's persistence lifecycle and cannot validate revival.
  # This test can still be explicitly run in hard mode by setting the variable,
  # but graceful close is the only meaningful default for process revive.
  : "${VSCODE_RESTART_MODE:=graceful}"
  restart_test_build

  phase=process-reattach-after-restart
  launch
  wait_for 'panel=[0-9]* editor=none'
  wait_for_tmux_attachment 1
  title_restored=false
  for _ in $(seq 1 200); do
    ui=$($driver --port "$port" eval \
      '([...document.querySelectorAll(".terminal-tabs-entry,.terminal-tabs .monaco-list-row,.single-terminal-tab")].filter(e=>e.offsetParent).map(e=>e.textContent.trim()))')
    if jq -e '.result.result.value | any(contains("native-reattach-marker"))' <<<"$ui" >/dev/null; then
      title_restored=true
      break
    fi
    sleep .1
  done
  [[ $title_restored == true ]] || {
    printf 'FAIL: live tmux process reattached but explicit terminal title was not restored\n' |
      tee -a "$artifacts/results.log"
    printf '%s\n' "$ui" >"$artifacts/$phase-terminal-tabs.json"
    if [[ -n $external_pull_state ]]; then
      db=$(workspace_db)
      cp "$db" "$artifacts/$phase-state.vscdb"
    fi
    exit 1
  }
  assert_exact_native_clients 1
  "$driver" --port "$port" text >"$artifacts/$phase-ui.txt"
  "$driver" --port "$port" screenshot "$artifacts/$phase-ui.png"
  printf 'PASS: restored terminal retained its title and relaunched its tmux client\n' |
    tee -a "$artifacts/results.log"
  exit 0
fi

# The palette command operates on the active terminal.  Creating a terminal
# normally focuses it, but under a busy real X11 workbench that focus event can
# arrive after the creation command has returned.  Explicitly perform the same
# focus action a user takes before moving a tab, so this evolving-layout case
# tests persistence rather than an unfocused command no-op.
command 'Terminal: Focus Terminal'
command 'Terminal: Move Terminal into Editor Area'
wait_for 'panel=none editor=[0-9]*'
command 'Terminal: Move Terminal into Panel'
wait_for 'panel=[0-9]* editor=none'
command 'Terminal: Focus Terminal'
command 'Terminal: Move Terminal into Editor Area'
wait_for 'panel=none editor=[0-9]*'
printf 'before-kill %s\n' "$(ids)" | tee -a "$artifacts/results.log"
restart_test_build

phase=post-kill-restart
launch
wait_for 'panel=none editor=[0-9]*'
printf 'post-restart %s\n' "$(ids)" | tee -a "$artifacts/results.log"
tmux has-session -t "$session"

if [[ ${VSCODE_TEST_MODE:-bidirectional} == post-revival-editor-to-panel ]]; then
  command 'Terminal: Move Terminal into Panel'
  wait_for 'panel=[0-9]* editor=none'
  sleep 2
  wait_for 'panel=[0-9]* editor=none'
  printf 'post-revival-move %s\n' "$(ids)" | tee -a "$artifacts/results.log"
  assert_exact_native_clients 1
  kill_build
  printf 'PASS: a restored editor terminal remains intentionally movable to the panel\n' |
    tee -a "$artifacts/results.log"
  exit 0
fi

if [[ ${VSCODE_STRESS:-0} == 1 ]]; then
  create_terminal
  wait_for 'panel=[0-9]* editor=[0-9]*'
  command 'Terminal: Focus Terminal'
  command 'Terminal: Move Terminal into Editor Area'
  wait_for 'panel=none editor=[0-9]*,[0-9]*'
  create_terminal
  wait_for 'panel=[0-9]* editor=[0-9]*,[0-9]*'
  command 'Terminal: Focus Terminal'
  command 'Terminal: Move Terminal into Editor Area'
  wait_for 'panel=none editor=[0-9]*,[0-9]*,[0-9]*'
  command 'Terminal: Move Terminal into Panel'
  wait_for 'panel=[0-9]* editor=[0-9]*,[0-9]*'
  # The workbench layout is observed immediately, but terminal persistence is
  # saved through a debounce. Give the storage write time to complete before a
  # hard kill so this test exercises restoration, not an intentionally aborted
  # save operation (remote workbenches make the timing gap much more visible).
  sleep 2
  printf 'stress-before-restart-2 %s\n' "$(ids)" | tee -a "$artifacts/results.log"
  restart_test_build

  phase=stress-restart-2
  launch
  wait_for 'panel=[0-9]* editor=[0-9]*,[0-9]*'
  printf 'stress-after-restart-2 %s\n' "$(ids)" | tee -a "$artifacts/results.log"
  command 'Terminal: Focus Terminal'
  command 'Terminal: Move Terminal into Editor Area'
  wait_for 'panel=none editor=[0-9]*,[0-9]*,[0-9]*'
  create_terminal
  wait_for 'panel=[0-9]* editor=[0-9]*,[0-9]*,[0-9]*'
  command 'Terminal: Focus Terminal'
  command 'Terminal: Move Terminal into Editor Area'
  wait_for 'panel=none editor=[0-9]*,[0-9]*,[0-9]*,[0-9]*'
  sleep 2
  printf 'stress-before-restart-3 %s\n' "$(ids)" | tee -a "$artifacts/results.log"
  restart_test_build

  phase=stress-restart-3
  launch
  wait_for 'panel=none editor=[0-9]*,[0-9]*,[0-9]*,[0-9]*'
  printf 'stress-after-restart-3 %s\n' "$(ids)" | tee -a "$artifacts/results.log"
  tmux has-session -t "$session"
fi

if [[ ${VSCODE_STRESS:-0} == 1 ]]; then
  assert_exact_native_clients 4
else
  assert_exact_native_clients 1
fi
printf 'PASS: native VS Code/tmux terminal survived both location handoffs in the editor only\n' |
  tee -a "$artifacts/results.log"
