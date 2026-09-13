#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
set -euo pipefail
source_dir=${1:?Fixture source directory}
output=${2:?Fresh absolute VSIX output path}
[[ $output == /* && ! -e $output ]] || { printf 'Require fresh absolute output\n' >&2; exit 2; }
stage=$(mktemp -d)
mkdir "$stage/extension"
cp "$source_dir/package.json" "$source_dir/extension.js" "$stage/extension/"
cp "$source_dir/extension.vsixmanifest" "$source_dir/[Content_Types].xml" "$stage/"
(cd "$stage" && zip -q -X "$output" extension/package.json extension/extension.js extension.vsixmanifest '[Content_Types].xml')
sha256sum "$output"
printf 'Retained packaging stage: %s\n' "$stage"
