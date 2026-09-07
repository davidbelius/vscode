#!/usr/bin/env bash
# Sourced by GUI harnesses. Match numeric terminal lists, not arbitrary text.
layout_matches() {
  local actual=$1 expected=$2
  # Existing callers use [0-9]* as a numeric placeholder. In a shell glob,
  # the star accepts commas and further IDs too; an anchored regex must use +.
  local expression=${expected//\[0-9\]\*/[0-9]+}
  [[ $actual =~ ^${expression}$ ]]
}
