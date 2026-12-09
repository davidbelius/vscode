# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root.

# Return the latest CDP observation for the caller's normal title comparison.
read_restored_panel_titles() {
  local expected_rows=$1 expression=$2 deadline=$((SECONDS + 30))
  local sample readiness
  while (( SECONDS < deadline )); do
    sample=$(timeout "$((deadline - SECONDS))" "$driver" --port "$port" eval "$expression") || return
    readiness=$(jq -er --argjson count "$expected_rows" '
      .result.result.value
      | if type != "array" then error("missing panel title inventory")
        elif length > $count then "ready"
        elif length < $count then "pending"
        elif all(.[];
          (if type == "object" then .label else . end) // "" | test("\\S"))
        then "ready"
        else "pending"
        end' <<<"$sample") || return
    if [[ $readiness == ready ]]; then
      break
    fi
    sleep .3
  done
  printf '%s\n' "$sample"
}
