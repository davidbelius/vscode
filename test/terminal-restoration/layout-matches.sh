#!/usr/bin/env bash
# Sourced by GUI harnesses. Match numeric terminal lists, not arbitrary text.
layout_matches() {
  local actual=$1 expected=$2
  [[ $actual == $expected ]]
}
