#!/usr/bin/env bash
set -euo pipefail
source "${1:-$(dirname "${BASH_SOURCE[0]}")/contributed-default-restoration-regression.sh}"
fixture_root=$(mktemp -d /tmp/contributed-default-fixture.XXXXXX)
artifacts=$fixture_root
port=1
driver=fixture_driver
fixture_driver() {
  case "$*" in
    *'eval '*) printf '%s\n' '{"result":{"result":{"value":{"x":1,"y":1,"focused":true,"label":"Terminal 1, retained-panel"}}}}' ;;
    *) return 0 ;;
  esac
}
command() { return 0; }
gui_click() { return 0; }
gui_type() { return 0; }
gui_shortcut() { return 0; }
wait_for_rendered_panel_instance() { return 0; }
wait_for_workbench() { return 0; }
rename_active_terminal() { touch "$fixture_root/renamed"; }
close_test_window_gracefully() { touch "$fixture_root/closed"; }
launch() { touch "$fixture_root/reopened"; }
contributed_default_labels() {
  if [[ -e $fixture_root/renamed ]]; then
    printf '%s\n' '[{"kind":"single","label":"retained-panel"}]'
  elif [[ ! -e $fixture_root/first-observation ]]; then
    touch "$fixture_root/first-observation"
    printf '%s\n' '[{"kind":"single","label":""}]'
  else
    printf '%s\n' '[{"kind":"single","label":"regression-bash-1"}]'
  fi
}
# Exercise the real complete setup/regression function, not a copied predicate.
# Old setup checks the first blank label once and exits before either restart.
run_contributed_default_restoration_regression
test -e "$fixture_root/closed"
test -e "$fixture_root/reopened"
printf 'PASS: real scenario observes transient empty creation label, then establishes fixture and reaches both restarts; %s\n' "$fixture_root"

# Wrong nonempty profile names, extra terminals and a permanently empty label
# remain failures. Zero timeout is a deterministic fixture-only boundary.
for fixture_labels in '[{"kind":"single","label":"bash"}]' \
  '[{"kind":"single","label":""}]' \
  '[{"kind":"single","label":"regression-bash-1"},{"kind":"single","label":"extra"}]'; do
  contributed_default_labels() { printf '%s\n' "$fixture_labels"; }
  if wait_for_contributed_default_fixture 0; then
    printf 'FAIL: invalid/unready fixture was accepted: %s\n' "$fixture_labels" >&2
    exit 1
  fi
done
printf 'PASS: wrong nonempty name, empty-label timeout and extra terminals are refused\n'
