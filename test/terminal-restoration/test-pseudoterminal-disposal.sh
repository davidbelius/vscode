#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/pseudoterminal-disposal-regression.sh"
open='disposal-probe-1 opened=1 closeCalls=0 terminalClosed=false liveTerminal=true subscriptions write=1 close=1 dimensions=1 name=1'
closed='disposal-probe-1 opened=1 closeCalls=1 terminalClosed=true liveTerminal=false subscriptions write=0 close=0 dimensions=0 name=0'
validate_disposal_report 1 false "$open"
validate_disposal_report 1 true "$closed"
validate_disposal_report 2 false "$closed ${open/disposal-probe-1/disposal-probe-2}"
validate_disposal_report 2 true "$closed ${closed/disposal-probe-1/disposal-probe-2}"
for bad in '' 'NO DISPOSAL TERMINALS CREATED' "$open" "${closed/write=0/write=1}" "${closed/terminalClosed=true/terminalClosed=false}" "$closed $closed"; do
  if validate_disposal_report 1 true "$bad"; then
    printf 'Unexpected acceptance of invalid disposal report: %s\n' "$bad" >&2
    exit 1
  fi
done
printf 'PASS: four positive disposal-report controls and six expected refusals\n'
