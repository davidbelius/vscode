#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/layout-matches.sh"

layout_matches 'panel=12 editor=1001,1002' 'panel=[0-9]* editor=[0-9]*,[0-9]*'
layout_matches 'panel=none editor=7' 'panel=none editor=[0-9]*'
layout_matches 'panel=1,2 editor=none' 'panel=[0-9]*,[0-9]* editor=none'

reject() {
  if layout_matches "$1" "$2"; then
    printf 'FAIL: accepted %s for %s\n' "$1" "$2" >&2
    exit 1
  fi
}
reject 'panel=1,2 editor=1001,1002' 'panel=[0-9]* editor=[0-9]*,[0-9]*'
reject 'panel=1 editor=1001,1002,1003' 'panel=[0-9]* editor=[0-9]*,[0-9]*'
reject 'panel=1 editor=1001' 'panel=[0-9]* editor=[0-9]*,[0-9]*'
reject 'panel=1x editor=none' 'panel=[0-9]* editor=none'
reject 'panel=1 editor=none trailing' 'panel=[0-9]* editor=none'
reject 'panel=none editor=none' 'panel=[0-9]* editor=none'
printf 'PASS: exact topology matching (9 cases)\n'
