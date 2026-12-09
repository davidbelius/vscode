#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/wait-restored-panel-titles.sh"

port=${1:-19421}
repo=${VSCODE_SOURCE_REPO:-$HOME/src/vscode-terminal-editor-fix}
base=${VSCODE_TS_HANDOFF_BASE:-$HOME/vscode-ts-bidirectional-test}
test_home="$base/home"
profile="$base/user-data"
extensions="$base/extensions"
workspace="$base/workspace"
session_workspace=$workspace
artifacts="$base/artifacts"
driver=${VSCODE_CDP_DRIVER:-$HOME/vscode-source-terminal-restore-test/cdp_driver.py}
x11_driver=${VSCODE_X11_DRIVER:-$HOME/vscode-source-terminal-restore-test/x11_keys.py}
x11_python=${VSCODE_X11_PYTHON:-$HOME/vscode-stress-tools/bin/python}
vsix=${VSCODE_TEST_EXTENSION_VSIX:-${TERMINAL_SESSIONS_VSIX:-$HOME/vscode-stable-terminal-fix-test/packages/terminal-sessions-native-first-0.22.1.vsix}}
extension_id_pattern=${VSCODE_TEST_EXTENSION_ID_PATTERN:-'^(visul\.terminal-sessions|codex-local\.terminal-sessions-native-first)@'}
installer=${VSCODE_EXTENSION_INSTALLER:-$HOME/.local/opt/vscode-stable-terminal-fix-1.135.0/bin/code-oss}
binary=${VSCODE_BINARY:-$repo/.build/electron/code-oss}
launcher=${VSCODE_LAUNCHER:-$repo/scripts/code.sh}
remote_authority=${VSCODE_REMOTE_AUTHORITY:-}
remote_ssh_extensions=${VSCODE_REMOTE_SSH_EXTENSIONS_SOURCE:-}
remote_ssh_config=${VSCODE_REMOTE_SSH_CONFIG:-}
remote_server_install_path=${VSCODE_REMOTE_SERVER_INSTALL_PATH:-}
remote_server_data_dir=${VSCODE_REMOTE_SERVER_DATA_DIR:-}
remote_server_commit=${VSCODE_REMOTE_SERVER_COMMIT:-}
prefix=handofftest
external_launch=${VSCODE_EXTERNAL_LAUNCH:-}
external_kill=${VSCODE_EXTERNAL_KILL:-}
external_push_settings=${VSCODE_EXTERNAL_PUSH_SETTINGS:-}
external_gui_input=${VSCODE_EXTERNAL_GUI_INPUT:-}
skip_client_setup=${VSCODE_SKIP_CLIENT_SETUP:-false}
count_tmux_directly=${VSCODE_TS_COUNT_TMUX_DIRECTLY:-false}
create_terminal_command=${VSCODE_TS_CREATE_COMMAND:-Terminal Sessions: New Persistent Terminal}

export DISPLAY=${DISPLAY:-:2}
export XAUTHORITY=${XAUTHORITY:-$HOME/.Xauthority}
toolchain="$HOME/.local/toolchains/node-v24.18.0-linux-x64/bin"
real_home=$HOME
state_home=${VSCODE_TS_STATE_HOME:-$test_home}
if [[ -n $remote_authority && -z ${VSCODE_TS_STATE_HOME:-} ]]; then
  # Workspace extensions execute on the SSH host and use that host user's
  # actual home, not the synthetic HOME passed to the local UI process.
  state_home=$real_home
fi

indexed_session_count() {
  if [[ $count_tmux_directly == true ]]; then
    # Isolate this run from the many intentionally surviving tmux sessions
    # created by other regression profiles.  Counting every prefix match made
    # the delta unstable whenever an unrelated test process exited while this
    # harness was creating terminals.
    tmux list-sessions -F '#{session_name}|#{session_path}' 2>/dev/null |
      awk -F '|' -v prefix="${prefix}-" -v workspace="$workspace" \
        'index($1, prefix) == 1 && $2 == workspace { count++ } END { print count + 0 }'
    return
  fi
  jq -r '[.workspaces[]?.sessions | keys[]] | length' \
    "$state_home/.terminal-sessions/index.json" 2>/dev/null || printf '0\n'
}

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
  # Preserve the detached pty host across a hard desktop-client restart. It is
  # an Electron utility process with the same executable and profile path, so
  # kill only the main process (the one without a --type= argument).
  pids=$(ps -u "$(id -u)" -o pid=,args= |
    awk -v binary="$binary" '$2 == binary && index($0, " --type=") == 0 { print $1 }')
  [[ -z "$pids" ]] || kill -KILL $pids 2>/dev/null || true
  fuser -k "${port}/tcp" >/dev/null 2>&1 || true
  for _ in $(seq 1 100); do
    curl --max-time 1 -fsS "http://127.0.0.1:$port/json/version" >/dev/null 2>&1 || return 0
    sleep .05
  done
}

setup() {
  mkdir -p "$test_home" "$profile/User" "$extensions" "$workspace" "$artifacts"
  if [[ $skip_client_setup != true ]]; then
    if [[ -n $remote_ssh_extensions ]]; then
      cp -a "$remote_ssh_extensions"/. "$extensions"/
    fi
    if ! find "$extensions" -mindepth 1 -maxdepth 1 -type d \
        \( -name 'visul.terminal-sessions-*' -o -name 'codex-local.terminal-sessions-native-first-*' \) \
        -print -quit | grep -q .; then
      HOME="$test_home" "$installer" --user-data-dir="$profile" \
        --extensions-dir="$extensions" --install-extension "$vsix" --force
    fi
  fi
  if [[ -n $remote_authority ]]; then
    local server_cli
    if [[ -z $remote_server_data_dir && -n $remote_server_install_path ]]; then
      # Remote-SSH appends product.json's serverDataFolderName to the configured
      # install path. This source build uses .vscode-server-oss.
      remote_server_data_dir="$remote_server_install_path/.vscode-server-oss"
    fi
    if [[ -z $remote_server_data_dir ]]; then
      printf 'VSCODE_REMOTE_SERVER_DATA_DIR is required for Terminal Sessions Remote-SSH tests\n' >&2
      return 1
    fi
    if [[ -n $remote_server_commit ]]; then
      server_cli=$(find "$remote_server_data_dir/bin/$remote_server_commit/bin" -maxdepth 1 \
        -type f -name 'code-server-*' -print 2>/dev/null | sort | tail -n 1)
    else
      server_cli=$(find "$remote_server_data_dir/bin" -mindepth 3 -maxdepth 3 \
        -type f -name 'code-server-*' -print 2>/dev/null | sort | tail -n 1)
    fi
    if [[ -z $server_cli ]]; then
      printf 'No code-server CLI found under %s/bin\n' "$remote_server_data_dir" >&2
      return 1
    fi
    mkdir -p "$remote_server_data_dir/extensions"
    remote_extensions=$("$server_cli" --server-data-dir "$remote_server_data_dir" \
      --extensions-dir "$remote_server_data_dir/extensions" \
      --list-extensions --show-versions)
    if ! grep -Eq "$extension_id_pattern" <<<"$remote_extensions"; then
      "$server_cli" --server-data-dir "$remote_server_data_dir" \
        --extensions-dir "$remote_server_data_dir/extensions" \
        --install-extension "$vsix" --force
      remote_extensions=$("$server_cli" --server-data-dir "$remote_server_data_dir" \
        --extensions-dir "$remote_server_data_dir/extensions" \
        --list-extensions --show-versions)
    fi
    grep -Eq "$extension_id_pattern" <<<"$remote_extensions"
  fi
  printf '%s\n' \
    '{' \
    '  "terminal.integrated.enablePersistentSessions": true,' \
    '  "terminal.integrated.persistentSessionReviveProcess": "onExitAndWindowClose",' \
    '  "terminal.integrated.commandsToSkipShell": ["terminalSessions.newPersistent", "workbench.action.terminal.moveToEditor", "workbench.action.terminal.moveToTerminalPanel", "workbench.action.terminal.focus", "workbench.action.terminal.new"],' \
    "  \"terminalSessions.sessionPrefix\": \"$prefix\"," \
    '  "terminalSessions.pruneAfterDays": 0,' \
    '  "workbench.welcomePage.experimentalOnboarding": false,' \
    '  "security.workspace.trust.enabled": false,' \
    '  "update.mode": "none"' \
    '}' >"$profile/User/settings.json"
  printf '# Terminal Sessions bidirectional handoff test\n' >"$workspace/README.md"
  printf '[]\n' >"$profile/User/keybindings.json"
  if [[ -n $remote_ssh_config ]]; then
    tmp_settings="$profile/User/settings.json.tmp"
    jq --arg path "$remote_ssh_config" --arg host "${remote_authority#ssh-remote+}" --arg install "$remote_server_install_path" \
      '. + {"remote.SSH.configFile": $path, "remote.SSH.path": "/usr/bin/ssh", "remote.SSH.useLocalServer": true, "remote.SSH.useExecServer": false, "remote.SSH.connectTimeout": 60, "extensions.supportNodeGlobalNavigator": true}
       | if $install != "" then . + {"remote.SSH.serverInstallPath": {($host): $install}} else . end' \
      "$profile/User/settings.json" >"$tmp_settings"
    mv "$tmp_settings" "$profile/User/settings.json"
  fi
  # External clients (notably the Windows GUI matrix) already carry their own
  # platform-specific SSH config path, but still need each staged test to select
  # the exact matching server payload. Do not require a Linux SSH-config path
  # merely to write this product-independent server-install setting.
  if [[ -n $remote_authority && -n $remote_server_install_path && -z $remote_ssh_config ]]; then
    tmp_settings="$profile/User/settings.json.tmp"
    jq --arg host "${remote_authority#ssh-remote+}" --arg install "$remote_server_install_path" \
      '. + {"remote.SSH.serverInstallPath": {($host): $install}}' \
      "$profile/User/settings.json" >"$tmp_settings"
    mv "$tmp_settings" "$profile/User/settings.json"
  fi
}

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
  for attempt in 1 2 3; do
    if [[ -n $external_launch ]]; then
      "$external_launch" "$port" "$phase" "$workspace" >"$artifacts/$phase-launch.log" 2>&1
      launch_pid=
    else
      env -u TMUX -u TMUX_PANE HOME="$test_home" PATH="$toolchain:/usr/local/sbin:/usr/local/bin:/usr/bin" \
        VSCODE_SKIP_PRELAUNCH=1 nohup "$launcher" --log=trace \
        --disable-updates --no-proxy-server --user-data-dir="$profile" \
        --extensions-dir="$extensions" --remote-debugging-address=127.0.0.1 \
        --remote-debugging-port="$port" --new-window "${workspace_args[@]}" \
        >"$artifacts/$phase-launch.log" 2>&1 </dev/null &
      launch_pid=$!
    fi
    for _ in $(seq 1 400); do
      if curl --max-time 1 -fsS "http://127.0.0.1:$port/json/version" >/dev/null 2>&1; then
        ready=true
        break
      fi
      sleep .05
    done
    if [[ $ready == true && -n $remote_authority ]]; then
      remote_label=${remote_authority#ssh-remote+}
      remote_ready=false
      for _ in $(seq 1 480); do
        # Read the same visible workbench text that the assertions use.  An
        # expression evaluated against a renderer selected during navigation
        # can remain attached to the superseded page even though `text` has
        # already found the newly connected workbench.  Also reject VS Code's
        # progress/error strings: the title contains `[SSH: host]` before the
        # tunnel and remote extension host are actually ready.
        remote_ui=$("$driver" --port "$port" text 2>/dev/null || true)
        # Remote-SSH can leave its informational "Setting up SSH tunnel"
        # notification visible after the explorer and remote extension host are
        # usable.  Treat the actual remote workspace contents as readiness and
        # reject only navigation/error states.
        if grep -Fq "SSH: $remote_label" <<<"$remote_ui" \
            && grep -Fq 'README.md' <<<"$remote_ui" \
            && ! grep -Eqi 'Opening Remote|Reconnecting to SSH|Disconnected from SSH|Could not establish connection|Cannot reconnect|Failed to connect|Downloading VS Code Server' <<<"$remote_ui"; then
          remote_ready=true
          break
        fi
        sleep .5
      done
      if [[ $remote_ready != true && -n $external_launch && $attempt -lt 3 ]]; then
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
  if [[ -n $remote_authority && $remote_ready != true ]]; then
    printf 'Remote SSH workbench did not become ready for %s after %s launch attempts\n' "$remote_authority" "$attempt" >&2
    find "$profile/logs" -type f -iname '*remote*ssh*.log' -exec tail -n 120 {} \; 2>/dev/null || true
    exit 1
  fi
  sleep 4

  # The extension may offer optional AI-agent hook installation on first use.
  # Dismiss it so notification UI cannot consume the command-palette keystrokes.
  gui_shortcut escape >/dev/null 2>&1 || true
  sleep .5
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
  # A freshly installed workspace extension can finish activating after the
  # workbench itself is ready.  In that interval the command palette is valid,
  # but the extension's contributed command is not registered yet.  Retry the
  # lookup instead of treating extension-host startup latency as a product
  # failure (particularly common in a fresh graceful-restart test profile).
  local command_attempt opened=false matched=false query expected state
  query=$(jq -Rn --arg v "$1" '$v')
  expected=$(jq -Rn --arg v ">$1" '$v')
  # Retry the complete visible sequence. Windows can transfer focus while a
  # remote extension host starts; a palette that opened successfully can be
  # dismissed before the next separately delivered key chord.
  for command_attempt in $(seq 1 20); do
    opened=false
    gui_shortcut escape >/dev/null 2>&1 || true
    gui_shortcut ctrl+shift+p
    for _ in $(seq 1 20); do
      if "$driver" --port "$port" eval \
        '!![...document.querySelectorAll(".quick-input-widget")].find(e=>e.offsetParent&&(e.querySelector("input")?.value||"").startsWith(">"))' 2>/dev/null |
        grep -q '"value": true'; then
        opened=true
        break
      fi
      sleep .1
    done
    [[ $opened == true ]] || { sleep .5; continue; }
    gui_replace_palette_query ">$1" || { sleep .5; continue; }
    # A remote workspace can already expose its Explorer while the remote
    # extension host is still registering workspace-extension commands. Keep
    # this exact visible query alive for a short interval, and restart the
    # whole sequence if focus closed or replaced its palette.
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
    printf 'HARNESS FAIL: command did not become available in the palette: %s\n' "$1" |
      tee -a "$artifacts/results.log"
    "$driver" --port "$port" eval \
      '(()=>{const w=[...document.querySelectorAll(".quick-input-widget")].find(e=>e.offsetParent);return {input:w?.querySelector("input")?.value,rows:[...(w?.querySelectorAll(".monaco-list-row")||[])].filter(e=>e.offsetParent).map(e=>e.textContent.trim()).slice(0,10)}})()' \
      >"$artifacts/$phase-command-palette-failure.json" 2>&1 || true
    "$driver" --port "$port" text >"$artifacts/$phase-command-palette-failure-ui.txt" 2>/dev/null || true
    gui_shortcut escape >/dev/null 2>&1 || true
    return 2
  fi
  # The highlighted command must be activated through the same visible input
  # path as a user.  In particular, do not call the command service or a DOM
  # element's click method here.
  local activated=false
  for _ in 1 2 3; do
    gui_shortcut enter
    sleep .5
    if ! "$driver" --port "$port" eval \
      '!![...document.querySelectorAll(".quick-input-widget")].find(e=>e.offsetParent&&(e.querySelector("input")?.value||"").startsWith(">"))' 2>/dev/null |
      grep -q '"value": true'; then
      activated=true
      break
    fi
  done
  if [[ $activated != true ]]; then
    printf 'HARNESS FAIL: visible command did not activate from the palette: %s\n' "$1" |
      tee -a "$artifacts/results.log"
    return 2
  fi
}

rename_active_terminal() {
	local name=$1 attempt
	local input_ready=false hit coords
	for attempt in 1 2 3; do
		gui_shortcut escape >/dev/null 2>&1 || true
		gui_shortcut escape >/dev/null 2>&1 || true
		command 'Terminal: Rename...'
		for _ in $(seq 1 30); do
			if "$driver" --port "$port" eval \
				'!![...document.querySelectorAll("input")].find(e=>e.offsetParent&&((e.getAttribute("aria-label")||"").toLowerCase().includes("terminal name")||(e.getAttribute("aria-label")==="input"&&e.closest(".quick-input-widget"))))' \
				2>/dev/null | grep -q '"value": true'; then
				input_ready=true
				break 2
			fi
			sleep .1
		done
	done
	if [[ $input_ready != true ]]; then
		printf 'FAIL: terminal rename input did not appear for %s\n' "$name" | tee -a "$artifacts/results.log"
		"$driver" --port "$port" text >"$artifacts/failed-rename-input-$name-ui.txt" 2>/dev/null || true
		return 1
	fi
	# A delayed first-run notification can take focus after the rename prompt
	# appears. Restore focus through a real mouse click on the visible input,
	# matching what a user would do before typing.
	hit=$("$driver" --port "$port" eval \
		'(()=>{const e=[...document.querySelectorAll("input")].find(e=>e.offsetParent&&((e.getAttribute("aria-label")||"").toLowerCase().includes("terminal name")||(e.getAttribute("aria-label")==="input"&&e.closest(".quick-input-widget"))));if(!e)return null;const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()' \
		2>/dev/null || true)
	coords=$(jq -r '(.result.result.value // empty) | "\(.x),\(.y)"' <<<"$hit" 2>/dev/null || true)
	if [[ -z $coords ]]; then
		printf 'FAIL: terminal rename input disappeared before focus for %s\n' "$name" | tee -a "$artifacts/results.log"
		return 1
	fi
	gui_click "$coords"
	sleep .2
	gui_shortcut ctrl+a
	gui_type "$name"
	gui_shortcut enter
	for _ in $(seq 1 100); do
		"$driver" --port "$port" text | grep -Fq "$name" && return 0
		sleep .1
	done
	{
		printf 'FAIL: GUI rename did not expose terminal title %s\n' "$name" | tee -a "$artifacts/results.log"
		"$driver" --port "$port" text >"$artifacts/failed-rename-$name-ui.txt" 2>/dev/null || true
		return 1
	}
}

save_workspace_as_gui() {
	local target=$1
	local dialog_ready=false dialog_mode=dom
	# Invoke the visible Save Workspace As entry through the Command Palette.
	# This is usable in all three GUI settings and, unlike an internal command
	# call or DOM click, exercises the same keyboard-driven workbench path as a
	# user selecting the command.
	command 'Workspaces: Save Workspace As...'
	for _ in $(seq 1 50); do
		if "$driver" --port "$port" eval \
			'!![...document.querySelectorAll("input")].find(e=>e.offsetParent&&(e.getAttribute("aria-label")||"").includes("Folder path - Save Workspace"))' \
			2>/dev/null | grep -q '"value": true'; then
			dialog_ready=true
			break
		fi
		sleep .1
	done
	if [[ $dialog_ready != true ]]; then
		# Electron uses a native file chooser on Linux. It is not represented in
		# the workbench DOM, so drive its active X11 window with real keystrokes.
		# The GTK save chooser opens in the folder being converted and selects
		# only the stem of its default `workspace.code-workspace` filename. Keep
		# that directory and replace the selected stem, exactly as a user would.
		if [[ -n $external_gui_input ]]; then
			dialog_mode=native
			local filename
			filename=$(basename -- "$target")
			"$external_gui_input" type "$filename" 'Save Workspace'
			"$external_gui_input" shortcut alt+s 'Save Workspace'
		elif [[ -x $x11_python && -f $x11_driver ]]; then
			dialog_mode=native
			local filename stem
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
			# Enter does not activate Save in this GTK chooser even while its Name
			# entry has focus. Use the visible button's Alt+S mnemonic.
			"$x11_python" "$x11_driver" --title 'Save Workspace' --require-match shortcut alt+s
		else
			printf 'FAIL: Save Workspace As dialog did not open in the DOM and no X11 driver is available\n' | tee -a "$artifacts/results.log"
			"$driver" --port "$port" text >"$artifacts/save-workspace-dialog-missing-ui.txt" 2>/dev/null || true
			return 1
		fi
	fi
	if [[ $dialog_mode == dom ]]; then
		local save_hit save_coords
		save_hit=$("$driver" --port "$port" eval \
			'(()=>{const e=[...document.querySelectorAll("input")].find(e=>e.offsetParent&&(e.getAttribute("aria-label")||"").includes("Folder path - Save Workspace"));if(!e)return null;const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()' \
			2>/dev/null || true)
		save_coords=$(jq -r '(.result.result.value // empty) | "\(.x),\(.y)"' <<<"$save_hit" 2>/dev/null || true)
		if [[ -z $save_coords ]]; then
			printf 'HARNESS FAIL: Save Workspace input disappeared before focus\n' | tee -a "$artifacts/results.log"
			return 2
		fi
		gui_click "$save_coords"
		sleep .2
		gui_shortcut ctrl+a
		gui_type "$target"
		sleep .2
		local ok_hit ok_coords dialog_still_visible
		for _ in 1 2 3 4 5; do
			ok_hit=$("$driver" --port "$port" eval \
				'(()=>{const w=[...document.querySelectorAll(".quick-input-widget")].find(e=>e.offsetParent);const e=[...(w?.querySelectorAll(".monaco-button")||[])].find(e=>e.offsetParent&&e.textContent.trim()==="OK");if(!e)return null;const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()' \
				2>/dev/null || true)
			ok_coords=$(jq -r '(.result.result.value // empty) | "\(.x),\(.y)"' <<<"$ok_hit" 2>/dev/null || true)
			if [[ -z $ok_coords ]]; then
				# Some platform dialogs bind Enter directly and expose no OK action.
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
	fi
	if [[ $dialog_mode == native ]]; then
		for _ in $(seq 1 80); do
			[[ -f $target ]] && break
			sleep .25
		done
		if [[ ! -f $target ]]; then
			printf 'FAIL: native Save Workspace As dialog did not create %s\n' "$target" | tee -a "$artifacts/results.log"
			return 1
		fi
	fi
	# Do not accept the short interval after closing the dialog but before the
	# workspace reload as a successful transition.
	sleep 3
	for _ in $(seq 1 240); do
		local body
		body=$("$driver" --port "$port" text 2>/dev/null || true)
    if grep -Eqi 'cannot reconnect|please reload window|could not establish connection|Disconnected from SSH:' <<<"$body"; then
      printf 'FAIL: Save Workspace As lost the remote connection\n' | tee -a "$artifacts/results.log"
      printf '%s\n' "$body" >"$artifacts/save-workspace-disconnect-ui.txt"
      return 1
    fi
		if grep -Fq 'README.md' <<<"$body" \
			&& ! grep -Fq 'Save Workspace' <<<"$body" \
			&& { [[ -z $remote_authority ]] || grep -Fq 'SSH:' <<<"$body"; }; then
      printf '%s\n' "$body" >"$artifacts/save-workspace-success-ui.txt"
      return 0
    fi
    sleep .25
  done
  printf 'FAIL: Save Workspace As GUI did not settle\n' | tee -a "$artifacts/results.log"
  return 1
}

wait_for_remote_renderer_generation() {
	local previous_time_origin=$1 context=$2
	[[ -n $remote_authority ]] || { sleep 3; return 0; }
	local remote_label current_time_origin body
	remote_label=${remote_authority#ssh-remote+}
	for _ in $(seq 1 480); do
		current_time_origin=$($driver --port "$port" eval 'performance.timeOrigin' 2>/dev/null |
			jq -r '.result.result.value // empty' 2>/dev/null || true)
		body=$("$driver" --port "$port" text 2>/dev/null || true)
		if [[ -n $current_time_origin && $current_time_origin != "$previous_time_origin" ]] \
				&& grep -Fq "SSH: $remote_label" <<<"$body" \
				&& ! grep -Eqi 'Reconnecting to SSH|Opening Remote|Activating Extensions|cannot reconnect|please reload window' <<<"$body"; then
			return 0
		fi
		sleep .25
	done
	printf 'HARNESS FAIL: %s did not finish a new connected renderer generation\n' "$context" |
		tee -a "$artifacts/results.log"
	return 2
}

drag_active_terminal_to_editor() {
  local geometry x1 y1 x2 y2
  geometry=$("$driver" --port "$port" eval \
    '(()=>{const s=document.querySelector(".terminal-tabs-entry.active")||document.querySelector(".terminal-tabs-entry");const t=document.querySelector(".editor-group-container");if(!s||!t)return null;const a=s.getBoundingClientRect(),b=t.getBoundingClientRect();return [a.x+a.width/2,a.y+a.height/2,b.x+b.width/2,b.y+b.height/2]})()')
  x1=$(jq -r '.result.result.value[0]' <<<"$geometry")
  y1=$(jq -r '.result.result.value[1]' <<<"$geometry")
  x2=$(jq -r '.result.result.value[2]' <<<"$geometry")
  y2=$(jq -r '.result.result.value[3]' <<<"$geometry")
  [[ "$x1" != null && "$x2" != null ]] || {
    printf 'FAIL: could not locate terminal tab/editor drop geometry\n' | tee -a "$artifacts/results.log"
    exit 1
  }
  gui_drag "$x1,$y1,$x2,$y2"
  sleep 1
}

db_ids() {
  local db panel editor
  if [[ -n $remote_authority || -n $external_launch ]]; then
    # A remote backend owns panel layout in the remote pty service rather than
    # the client's workspace SQLite database. Inspect the live workbench here;
    # use disjoint synthetic IDs because wait_for needs counts/locations, while
    # tmux/index checks below verify the actual process identities.
    local counts panel_count editor_count
    # Count terminals by their structural workbench classes, never by their
    # displayed names. The exact GUI workflow deliberately renames terminals,
    # so filtering for the fixture's original `workspace#N` title reports a
    # restored, renamed terminal editor as missing.
    counts=$("$driver" --port "$port" eval \
      '({panel:[...document.querySelectorAll(".terminal-tabs-entry,.single-terminal-tab")].filter(e=>e.offsetParent).length,editor:[...document.querySelectorAll(".editor-group-container .tabs-container .tab")].filter(e=>e.offsetParent&&e.querySelector(".terminal-tab")).length})' 2>/dev/null || true)
    panel_count=$(jq -r '.result.result.value.panel // 0' <<<"$counts" 2>/dev/null || printf 0)
    editor_count=$(jq -r '.result.result.value.editor // 0' <<<"$counts" 2>/dev/null || printf 0)
    panel=$(seq -s, 1 "$panel_count" 2>/dev/null || true)
    editor=$(seq -s, 1001 "$((1000 + editor_count))" 2>/dev/null || true)
    printf 'panel=%s editor=%s' "${panel:-none}" "${editor:-none}"
    return
  fi
  # Save Workspace As creates a new workspace-storage directory while leaving
  # the former folder-workspace database behind. Read the database belonging
  # to the active, most recently written workspace rather than `find`'s
  # arbitrary first result.
  db=$(find "$profile/User/workspaceStorage" -name state.vscdb -printf '%T@ %p\n' |
    sort -n | tail -n1 | cut -d' ' -f2-)
  panel=$(sqlite3 -cmd '.timeout 1000' "$db" "select cast(value as text) from ItemTable where key='terminal.integrated.layoutInfo';" |
    jq -r '[.tabs[]?.terminals[]?.terminal] | unique | join(",")' 2>/dev/null || true)
  editor=$(sqlite3 -cmd '.timeout 1000' "$db" "select cast(value as text) from ItemTable where key='memento/workbench.parts.editor';" |
    jq -r '[.. | objects | select(.id? == "workbench.editors.terminal") | .value | fromjson | .id] | unique | join(",")' 2>/dev/null || true)
  printf 'panel=%s editor=%s' "${panel:-none}" "${editor:-none}"
}

live_snapshot() {
  "$driver" --port "$port" eval \
    '({editors:[...document.querySelectorAll(".editor-group-container .tabs-container .tab")].map(e=>({text:e.textContent.trim(),active:e.classList.contains("active")})),panelTabs:[...document.querySelectorAll(".terminal-tabs-entry")].map(e=>({text:e.textContent.trim(),active:e.classList.contains("active")})),visibleTerminals:[...document.querySelectorAll(".terminal-instance")].filter(e=>e.offsetParent).map(e=>e.textContent.trim().slice(0,80))})' 2>/dev/null |
    jq -c '.result.result.value' 2>/dev/null || printf '{}\n'
}

# Moving a remote terminal updates the workbench DOM before the editor memento
# is durably written. A hard restart in that interval tests an unsaved UI state,
# not restoration. Wait for the client workspace database to contain the
# expected number of terminal editors before deliberately killing VS Code.
wait_for_persisted_editor_count() {
  local expected=$1 db count
  if [[ -n $external_launch ]]; then
    # The Windows client database is on the other test host. Its workbench
    # storage flush is debounced, so allow it to become durable before the
    # external lifecycle hook terminates the application.
    sleep 3
    return 0
  fi
  db=$(find "$profile/User/workspaceStorage" -name state.vscdb -printf '%T@ %p\n' |
    sort -n | tail -n1 | cut -d' ' -f2-)
  [[ -n $db ]] || return 1
  for _ in $(seq 1 100); do
    count=$(sqlite3 -cmd '.timeout 1000' "$db" \
      "select cast(value as text) from ItemTable where key='memento/workbench.parts.editor';" |
      jq -r '[.. | objects | select(.id? == "workbench.editors.terminal")] | length' 2>/dev/null || printf 0)
    [[ $count == "$expected" ]] && return 0
    sleep .1
  done
  printf 'FAIL: editor UI settled but only %s of %s terminal editors were persisted\n' \
    "$count" "$expected" | tee -a "$artifacts/results.log"
  return 1
}

assert_unique_locations() {
  local label=$1 state panel editor id db buffer panel_pid panel_tmux editor_id editor_pid editor_tmux
  state=$(db_ids)
  panel=${state#panel=}; panel=${panel%% *}
  editor=${state##* editor=}
  if [[ "$panel" != none && "$editor" != none ]]; then
    while IFS= read -r id; do
      if tr ',' '\n' <<<"$editor" | grep -Fxq "$id"; then
        printf 'FAIL: %s has terminal ID %s in both panel and editor (%s)\n' \
          "$label" "$id" "$state" | tee -a "$artifacts/results.log"
        "$driver" --port "$port" text >"$artifacts/duplicate-$label-ui.txt" 2>/dev/null || true
        return 1
      fi
    done < <(tr ',' '\n' <<<"$panel")

    # External GUI drivers expose structural synthetic ids. The real client
    # workspace database lives on the external host, so PID/session identity
    # checks below cannot use this harness profile. Disjoint structural ids,
    # followed by the tmux client checks in each case, are the available and
    # relevant assertions here.
    [[ -n $external_launch ]] && return 0

    db=$(find "$profile/User/workspaceStorage" -name state.vscdb -printf '%T@ %p\n' |
      sort -n | tail -n1 | cut -d' ' -f2-)
    buffer=$(sqlite3 -cmd '.timeout 1000' "$db" \
      "select cast(value as text) from ItemTable where key='terminal.integrated.bufferState';")
    while IFS= read -r id; do
      panel_pid=$(jq -r --argjson id "$id" '.state[]? | select(.id == $id) | .processDetails.pid // empty' <<<"$buffer" | head -n1)
      panel_tmux=$(jq -r --argjson id "$id" '.state[]? | select(.id == $id) | .shellLaunchConfig.args as $a | (($a | index("-s")) // ($a | index("-t"))) as $i | if $i == null then empty else $a[$i + 1] | sub("^="; "") end' <<<"$buffer" | head -n1)
      [[ -n "$panel_pid" ]] || continue
      while IFS= read -r editor_id; do
        editor_pid=$(jq -r --argjson id "$editor_id" '.state[]? | select(.id == $id) | .processDetails.pid // empty' <<<"$buffer" | head -n1)
        editor_tmux=$(jq -r --argjson id "$editor_id" '.state[]? | select(.id == $id) | .shellLaunchConfig.args as $a | (($a | index("-s")) // ($a | index("-t"))) as $i | if $i == null then empty else $a[$i + 1] | sub("^="; "") end' <<<"$buffer" | head -n1)
        if [[ -n "$editor_pid" && "$panel_pid" == "$editor_pid" ]]; then
          printf 'FAIL: %s has process PID %s in panel ID %s and editor ID %s (%s)\n' \
            "$label" "$panel_pid" "$id" "$editor_id" "$state" | tee -a "$artifacts/results.log"
          return 1
        fi
        if [[ -n "$panel_tmux" && "$panel_tmux" == "$editor_tmux" ]]; then
          printf 'FAIL: %s has tmux session %s in panel ID %s and editor ID %s (%s)\n' \
            "$label" "$panel_tmux" "$id" "$editor_id" "$state" | tee -a "$artifacts/results.log"
          return 1
        fi
      done < <(tr ',' '\n' <<<"$editor")
    done < <(tr ',' '\n' <<<"$panel")
  fi
}

visible_ids() {
  local counts panel_count editor_count panel editor
  counts=$("$driver" --port "$port" eval \
    '(()=>{const visible=s=>[...document.querySelectorAll(s)].filter(e=>e.offsetParent);return {panel:visible(".terminal-tabs-entry").length||visible(".single-terminal-tab").length,editor:visible(".editor-group-container .tabs-container .tab").filter(e=>e.querySelector(".terminal-tab")).length}})()' 2>/dev/null || true)
  panel_count=$(jq -r '.result.result.value.panel // 0' <<<"$counts" 2>/dev/null || printf 0)
  editor_count=$(jq -r '.result.result.value.editor // 0' <<<"$counts" 2>/dev/null || printf 0)
  panel=$(seq -s, 1 "$panel_count" 2>/dev/null || true)
  editor=$(seq -s, 1001 "$((1000 + editor_count))" 2>/dev/null || true)
  printf 'panel=%s editor=%s' "${panel:-none}" "${editor:-none}"
}

wait_for() {
  local expected=$1 state visible
  for _ in $(seq 1 80); do
    state=$(db_ids)
    visible=$(visible_ids)
    if layout_matches "$state" "$expected" && layout_matches "$visible" "$expected"; then
      assert_unique_locations "wait-for-${phase}" || {
        kill_build
        exit 1
      }
      return 0
    fi
    sleep .1
  done
  printf 'FAIL: expected %s, got stored=%s visible=%s\n' "$expected" "$state" "$visible" | tee -a "$artifacts/results.log"
  "$driver" --port "$port" text >"$artifacts/failed-ui.txt" 2>/dev/null || true
  kill_build
  exit 1
}

record_expected_tmux_sessions() {
  local expected=$1 sample names previous='{}'
  [[ ! -f $artifacts/expected-tmux-sessions.json ]] || previous=$(cat "$artifacts/expected-tmux-sessions.json")
  for sample in $(seq 1 100); do
    names=$(HOME="$state_home" timeout 10 tmux list-sessions -F '#{session_name}|#{session_path}' 2>/dev/null |
      awk -F '|' -v prefix="${prefix}-" -v workspace="$session_workspace" \
        'index($1, prefix) == 1 && $2 == workspace { print $1 }' |
      jq -Rn '[inputs] | map({key:.,value:1}) | from_entries')
    if jq -e --argjson expected "$expected" --argjson previous "$previous" \
      'length == $expected and (($previous | keys) - keys | length == 0)' <<<"$names" >/dev/null; then
      printf '%s\n' "$names" >"$artifacts/expected-tmux-sessions.json"
      return 0
    fi
    sleep .3
  done
  printf 'FAIL: could not record %s original tmux session identities\n' "$expected" |
    tee -a "$artifacts/results.log"
  return 1
}

assert_settled_topology() {
  local expected=$1 sample stored visible
  for sample in $(seq 1 10); do
    stored=$(db_ids)
    visible=$(visible_ids)
    printf 'sample=%s stored=%s visible=%s\n' "$sample" "$stored" "$visible" \
      >>"$artifacts/$phase-settled-topology.txt"
    if ! layout_matches "$stored" "$expected" || ! layout_matches "$visible" "$expected"; then
      "$driver" --port "$port" text >"$artifacts/$phase-late-topology-ui.txt" 2>&1 || true
      "$driver" --port "$port" screenshot "$artifacts/$phase-late-topology.png" || true
      printf 'FAIL: late topology changed: expected %s, stored=%s visible=%s\n' \
        "$expected" "$stored" "$visible" | tee -a "$artifacts/results.log"
      return 1
    fi
    sleep 1
  done
  "$driver" --port "$port" screenshot "$artifacts/$phase-settled-topology.png"
}

wait_for_tmux_clients() {
  local expected=$1 sample stable=0 count expected_map
  expected_map=$(cat "$artifacts/expected-tmux-sessions.json")
  [[ $(jq length <<<"$expected_map") == "$expected" ]] || return 1
  for sample in $(seq 1 30); do
    HOME="$state_home" timeout 10 tmux list-clients \
      -F '#{session_name}|#{client_pid}|#{client_tty}|#{session_path}' 2>/dev/null |
      awk -F '|' -v prefix="${prefix}-" -v workspace="$session_workspace" \
        'index($1, prefix) == 1 && $4 == workspace { print $1 "|" $2 "|" $3 }' \
      >"$artifacts/$phase-clients-$sample.txt" || true
    count=$(wc -l <"$artifacts/$phase-clients-$sample.txt")
    if [[ $count == "$expected" ]] && python3 "$(dirname "${BASH_SOURCE[0]}")/assert-tmux-client-counts.py" \
      "$expected_map" "$artifacts/$phase-clients-$sample.txt" \
      >"$artifacts/$phase-client-oracle-$sample.json" 2>&1; then
      stable=$((stable + 1))
      [[ $stable -ge 3 ]] && return 0
    else
      stable=0
    fi
    sleep 1
  done
  printf 'FAIL: expected exactly one client on each of %s original tmux sessions; got %s clients\n' \
    "$expected" "$count" | tee -a "$artifacts/results.log"
  "$driver" --port "$port" text >"$artifacts/$phase-client-failure-ui.txt" 2>&1 || true
  "$driver" --port "$port" screenshot "$artifacts/$phase-client-failure.png" || true
  return 1
}

source "$(dirname "${BASH_SOURCE[0]}")/graceful-test-window-close.sh"

setup
if [[ -n $external_push_settings ]]; then
  "$external_push_settings" "$profile/User/settings.json"
fi
kill_build
initial_session_count=$(indexed_session_count)

phase=create-and-move
launch
target_sessions=2
case ${VSCODE_TS_TEST_MODE:-basic} in
  comprehensive|duplicate-id|exact-gui-workflow|save-workspace-panel-layout) target_sessions=3 ;;
  panel-renamed-restart) target_sessions=1 ;;
esac
for _ in $(seq 1 4); do
  session_count=$(indexed_session_count)
  [[ "$session_count" -ge "$((initial_session_count + target_sessions))" ]] && break
  before_command_count=$session_count
  command "$create_terminal_command"
  # The first command can also be the remote extension's activation event.
  # On a cold Windows -> SSH server that activation scans optional agent hooks
  # and may take several seconds. Do not issue more create commands (or declare
  # failure) while VS Code is still waiting to dispatch the first one.
  for _wait in $(seq 1 300); do
    session_count=$(indexed_session_count)
    [[ "$session_count" -gt "$before_command_count" ]] && break
    sleep .1
  done
  # This notification is first triggered by creating a persistent terminal and
  # can otherwise intercept the next command-palette sequence.
  gui_shortcut escape >/dev/null 2>&1 || true
  sleep .5
done
session_count=$(indexed_session_count)
created_session_count=$((session_count - initial_session_count))
if [[ "$created_session_count" -ne "$target_sessions" ]]; then
  printf 'FAIL: setup created %s indexed tmux sessions instead of %s\n' "$created_session_count" "$target_sessions" |
    tee "$artifacts/results.log"
  kill_build
  exit 1
fi
record_expected_tmux_sessions "$target_sessions"

if [[ ${VSCODE_TS_TEST_MODE:-basic} == panel-renamed-restart ]]; then
  panel_name=${VSCODE_TS_PANEL_NAME:-panel-persistent-name}
  wait_for 'panel=[0-9]* editor=none'
  rename_active_terminal "$panel_name"
  command 'Terminal: Focus Terminal'
  before_ui=$("$driver" --port "$port" text)
  if ! grep -Fq "$panel_name" <<<"$before_ui"; then
    printf 'FAIL: renamed panel terminal %s was not visible before restart\n' "$panel_name" |
      tee -a "$artifacts/results.log"
    exit 1
  fi
  printf '%s\n' "$before_ui" >"$artifacts/panel-renamed-before-restart-ui.txt"
  restart_test_build

  phase=panel-renamed-after-restart
  launch
  command 'Terminal: Focus Terminal'
  wait_for 'panel=[0-9]* editor=none'
  wait_for_tmux_clients 1
  read_restored_panel_titles 1 '
    (() => {
      const visible = selector => [...document.querySelectorAll(selector)].filter(e => e.offsetParent);
      const tabs = visible(".terminal-tabs-entry");
      const rows = tabs.length ? tabs : visible(".single-terminal-tab");
      return rows.map(e => (e.querySelector(".label-name")?.textContent ?? e.innerText ?? "").trim());
    })()' >"$artifacts/$phase-titles.json"
  after_ui=$("$driver" --port "$port" text)
  if ! grep -Fq "$panel_name" <<<"$after_ui"; then
    printf 'FAIL: panel terminal survived restart but lost exact name %s\n' "$panel_name" |
      tee -a "$artifacts/results.log"
    printf '%s\n' "$after_ui" >"$artifacts/panel-renamed-name-lost-ui.txt"
    exit 1
  fi
  final_session_count=$(indexed_session_count)
  if [[ $final_session_count -ne $((initial_session_count + 1)) ]]; then
    printf 'FAIL: renamed panel restart expected one new persistent session, got %s\n' \
      "$((final_session_count - initial_session_count))" | tee -a "$artifacts/results.log"
    exit 1
  fi
  printf '%s\n' "$after_ui" >"$artifacts/panel-renamed-after-restart-ui.txt"
  # An opt-in inspection pause is useful for native UI diagnostics (for
  # example, reading a terminal-status hover) without weakening the normal
  # non-interactive regression path.
  if [[ -n ${VSCODE_TEST_PAUSE_AFTER_FINAL_RESTART:-} ]]; then
    sleep "$VSCODE_TEST_PAUSE_AFTER_FINAL_RESTART"
  fi
  kill_build
  printf 'PASS: named Terminal Sessions panel terminal retained session and exact title after restart\n' |
    tee -a "$artifacts/results.log"
  exit 0
fi

if [[ ${VSCODE_TS_TEST_MODE:-basic} == save-workspace-panel-layout ]]; then
  workspace_file="$workspace/save-workspace-layout.code-workspace"
  wait_for 'panel=[0-9]*,[0-9]*,[0-9]* editor=none'
  before_save_time_origin=$($driver --port "$port" eval 'performance.timeOrigin' 2>/dev/null |
    jq -r '.result.result.value // empty' 2>/dev/null || true)
  "$driver" --port "$port" text >"$artifacts/before-save-workspace-ui.txt"
  save_workspace_as_gui "$workspace_file"
  wait_for_remote_renderer_generation "$before_save_time_origin" 'Save Workspace As'
  "$driver" --port "$port" text >"$artifacts/after-save-workspace-ui.txt"
  restart_test_build

  phase=after-save-workspace-reopen
  workspace=$workspace_file
  launch
  wait_for 'panel=[0-9]*,[0-9]*,[0-9]* editor=none'
  "$driver" --port "$port" text >"$artifacts/after-save-workspace-reopen-ui.txt"
  wait_for_tmux_clients 3
  kill_build
  printf 'PASS: Save Workspace As retained three Terminal Sessions panel terminals\n' |
    tee -a "$artifacts/results.log"
  exit 0
fi

if [[ ${VSCODE_TS_TEST_MODE:-basic} == exact-gui-workflow ]]; then
  workspace_file="$workspace/exact-gui.code-workspace"
  wait_for 'panel=[0-9]*,[0-9]*,[0-9]* editor=none'

  # Reproduce the user's visible workflow: create persistent terminals from
  # the palette, rename them using VS Code's rename prompt, move one to the
  # editor through the palette, and save the folder as a workspace through the
  # visible save dialog.
  rename_active_terminal exact-gui-c
  command 'Terminal: Focus Terminal'
  rename_active_terminal exact-gui-b
  command 'Terminal: Move Terminal into Editor Area'
  wait_for 'panel=[0-9]*,[0-9]* editor=[0-9]*'
  "$driver" --port "$port" text >"$artifacts/exact-before-save-ui.txt"
  if [[ ${VSCODE_BEFORE_SAVE_DELAY:-0} != 0 ]]; then
    sleep "$VSCODE_BEFORE_SAVE_DELAY"
  fi
  before_save_time_origin=$($driver --port "$port" eval 'performance.timeOrigin' 2>/dev/null |
    jq -r '.result.result.value // empty' 2>/dev/null || true)
  save_workspace_as_gui "$workspace_file"

  # Saving a remote workspace can reload the workbench. The same visible
  # remote window must settle without a reconnect dialog and retain topology.
  phase=exact-after-save-workspace
  wait_for_remote_renderer_generation "$before_save_time_origin" 'Save Workspace As'
  wait_for 'panel=[0-9]*,[0-9]* editor=[0-9]*'
  if [[ ${VSCODE_AFTER_SAVE_DELAY:-0} != 0 ]]; then
    sleep "$VSCODE_AFTER_SAVE_DELAY"
  fi

  # Exercise the user's explicit Reload Window path through the command
  # palette. A renderer reload may close the CDP request that clicked it.
  before_reload_time_origin=$($driver --port "$port" eval 'performance.timeOrigin' 2>/dev/null |
    jq -r '.result.result.value // empty' 2>/dev/null || true)
  command 'Developer: Reload Window' >/dev/null
  phase=exact-after-reload-window
  wait_for_remote_renderer_generation "$before_reload_time_origin" 'Reload Window'
  wait_for 'panel=[0-9]*,[0-9]* editor=[0-9]*'

  # Close the visible window through native input and reopen it with the same
  # launcher/profile. This intentionally retains all accumulated profile and
  # workspace state from the preceding transitions.
  close_test_window_gracefully
  phase=exact-after-gui-close-reopen
  workspace=$workspace_file
  launch
  wait_for 'panel=[0-9]*,[0-9]* editor=[0-9]*'
  final_ui=$("$driver" --port "$port" text)
  if grep -Eqi 'cannot reconnect|please reload window|could not establish connection|Disconnected from SSH:' <<<"$final_ui"; then
    printf 'FAIL: reconnect dialog visible after exact GUI workflow\n' | tee -a "$artifacts/results.log"
    exit 1
  fi
  printf '%s\n' "$final_ui" >"$artifacts/exact-final-ui.txt"
  assert_unique_locations exact-gui-final
  wait_for_tmux_clients 3
  kill_build
  printf 'PASS: exact GUI Save Workspace As, reload, and close/reopen workflow retained terminal topology\n' |
    tee -a "$artifacts/results.log"
  exit 0
fi

if [[ ${VSCODE_TS_TEST_MODE:-basic} == duplicate-id ]]; then
  wait_for 'panel=[0-9]*,[0-9]*,[0-9]* editor=none'
  if [[ ${VSCODE_TS_MOVE_DRIVER:-command} == drag ]]; then
    drag_active_terminal_to_editor
  else
    command 'Terminal: Move Terminal into Editor Area'
  fi
  wait_for 'panel=[0-9]*,[0-9]* editor=[0-9]*'
  command 'Terminal: Focus Terminal'
  if [[ ${VSCODE_TS_MOVE_DRIVER:-command} == drag ]]; then
    drag_active_terminal_to_editor
  else
    command 'Terminal: Move Terminal into Editor Area'
  fi
  wait_for 'panel=[0-9]* editor=[0-9]*,[0-9]*'
  printf 'duplicate-regression-before-restart %s\n' "$(db_ids)" | tee "$artifacts/results.log"
  assert_unique_locations duplicate-regression-before-restart
  restart_test_build

  phase=duplicate-regression-after-restart
  launch
  wait_for 'panel=[0-9]* editor=[0-9]*,[0-9]*'
  printf 'duplicate-regression-after-restart %s\n' "$(db_ids)" | tee -a "$artifacts/results.log"
  assert_unique_locations duplicate-regression-after-restart
  wait_for_tmux_clients 3
  kill_build
  printf 'PASS: Terminal Sessions three-terminal locations remain globally unique\n' |
    tee -a "$artifacts/results.log"
  exit 0
fi

if [[ ${VSCODE_TS_TEST_MODE:-basic} == comprehensive ]]; then
  wait_for 'panel=[0-9]*,[0-9]*,[0-9]* editor=none'
  command 'Terminal: Move Terminal into Editor Area'
  wait_for 'panel=[0-9]*,[0-9]* editor=[0-9]*'
  command 'Terminal: Focus Terminal'
  command 'Terminal: Move Terminal into Editor Area'
  wait_for 'panel=[0-9]* editor=[0-9]*,[0-9]*'
  printf 'round-1-before-restart %s\n' "$(db_ids)" | tee "$artifacts/results.log"
  wait_for_persisted_editor_count 2
  restart_test_build

  phase=round-1-after-restart
  launch
  wait_for 'panel=[0-9]* editor=[0-9]*,[0-9]*'
  wait_for_tmux_clients 3
  if [[ ${VSCODE_LATE_TOPOLOGY_FINAL_ONLY:-0} != 1 ]]; then
    assert_settled_topology 'panel=[0-9]* editor=[0-9]*,[0-9]*'
  fi
  printf 'round-1-after-restart %s\n' "$(db_ids)" | tee -a "$artifacts/results.log"
  printf 'round-1-live %s\n' "$(live_snapshot)" | tee -a "$artifacts/results.log"

  command 'Terminal: Move Terminal into Panel'
  wait_for 'panel=[0-9]*,[0-9]* editor=[0-9]*'
  printf 'after-move-to-panel %s live=%s\n' "$(db_ids)" "$(live_snapshot)" | tee -a "$artifacts/results.log"
  command 'Terminal: Focus Terminal'
  printf 'after-focus-panel %s live=%s\n' "$(db_ids)" "$(live_snapshot)" | tee -a "$artifacts/results.log"
  command 'Terminal: Move Terminal into Editor Area'
  wait_for 'panel=[0-9]* editor=[0-9]*,[0-9]*'
  printf 'round-2-before-restart %s\n' "$(db_ids)" | tee -a "$artifacts/results.log"
  wait_for_persisted_editor_count 2
  restart_test_build

  phase=round-2-after-restart
  launch
  wait_for 'panel=[0-9]* editor=[0-9]*,[0-9]*'
  wait_for_tmux_clients 3
  if [[ ${VSCODE_LATE_TOPOLOGY_FINAL_ONLY:-0} != 1 ]]; then
    assert_settled_topology 'panel=[0-9]* editor=[0-9]*,[0-9]*'
  fi
  printf 'round-2-after-restart %s\n' "$(db_ids)" | tee -a "$artifacts/results.log"

  before_command_count=$(indexed_session_count)
  command 'Terminal Sessions: New Persistent Terminal'
  for _ in $(seq 1 300); do
    session_count=$(indexed_session_count)
    [[ "$session_count" -gt "$before_command_count" ]] && break
    sleep .1
  done
  created_session_count=$((session_count - initial_session_count))
  [[ "$created_session_count" -eq 4 ]] || {
    printf 'FAIL: expected four indexed sessions after post-restart creation, got %s\n' "$created_session_count" |
      tee -a "$artifacts/results.log"
    "$driver" --port "$port" text >"$artifacts/post-restart-create-failed-ui.txt" 2>/dev/null || true
    tmux list-sessions -F 'session=#{session_name} path=#{session_path} attached=#{session_attached}' \
      >"$artifacts/post-restart-create-failed-tmux.txt" 2>&1 || true
    kill_build
    exit 1
  }
  wait_for 'panel=[0-9]*,[0-9]* editor=[0-9]*,[0-9]*'
  record_expected_tmux_sessions 4
  command 'Terminal: Move Terminal into Editor Area'
  wait_for 'panel=[0-9]* editor=[0-9]*,[0-9]*,[0-9]*'
  printf 'round-3-before-restart %s\n' "$(db_ids)" | tee -a "$artifacts/results.log"
  wait_for_persisted_editor_count 3
  restart_test_build

  phase=round-3-after-restart
  launch
  wait_for 'panel=[0-9]* editor=[0-9]*,[0-9]*,[0-9]*'
  wait_for_tmux_clients 4
  assert_settled_topology 'panel=[0-9]* editor=[0-9]*,[0-9]*,[0-9]*'
  session_count=$(indexed_session_count)
  created_session_count=$((session_count - initial_session_count))
  printf 'round-3-after-restart %s tmux-sessions=%s\n' "$(db_ids)" "$created_session_count" |
    tee -a "$artifacts/results.log"
  if [[ -n ${VSCODE_TEST_PAUSE_AFTER_FINAL_RESTART:-} ]]; then
    sleep "$VSCODE_TEST_PAUSE_AFTER_FINAL_RESTART"
  fi
  kill_build
  [[ "$created_session_count" -eq 4 ]] || exit 1
  printf 'PASS: comprehensive Terminal Sessions topology survived three evolving restarts\n' |
    tee -a "$artifacts/results.log"
  exit 0
fi

command 'Terminal: Move Terminal into Editor Area'
sleep .5
command 'Terminal: Focus Terminal'
sleep .3
command 'Terminal: Move Terminal into Editor Area'
sleep 1
printf 'before-kill %s\n' "$(db_ids)" | tee "$artifacts/results.log"
assert_unique_locations before-kill
"$driver" --port "$port" text >"$artifacts/before-kill-ui.txt"
restart_test_build

phase=post-kill-restart
launch
printf 'post-restart %s\n' "$(db_ids)" | tee -a "$artifacts/results.log"
assert_unique_locations post-restart
"$driver" --port "$port" text >"$artifacts/post-restart-ui.txt"

session_count=$(indexed_session_count)
session_count=$((session_count - initial_session_count))
client_count=$(HOME="$state_home" tmux list-clients -F '#{session_name}' 2>/dev/null |
  awk -v prefix="$prefix-" 'index($0, prefix) == 1 { count++ } END { print count + 0 }')
printf 'tmux sessions=%s clients=%s\n' "$session_count" "$client_count" | tee -a "$artifacts/results.log"
wait_for_tmux_clients 2

state=$(db_ids)
panel=${state#panel=}; panel=${panel%% *}
editor=${state##* editor=}
kill_build

if [[ "$panel" != none ]]; then
  printf 'FAIL: stale panel location survived: %s\n' "$panel" | tee -a "$artifacts/results.log"
  exit 1
fi
if [[ "$editor" == none || "$editor" != *,* ]]; then
  printf 'FAIL: expected two terminal editors, got: %s\n' "$editor" | tee -a "$artifacts/results.log"
  exit 1
fi
if [[ "$session_count" -ne 2 ]]; then
  printf 'FAIL: expected two indexed tmux sessions\n' | tee -a "$artifacts/results.log"
  exit 1
fi

printf 'PASS: Terminal Sessions panel-to-editor handoff survived a true restart\n' | tee -a "$artifacts/results.log"
