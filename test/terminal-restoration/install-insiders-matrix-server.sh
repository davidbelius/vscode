#!/usr/bin/env bash
set -euo pipefail

source_root=${1:-$HOME/src/vscode-reh-linux-x64}
commit=${2:-}
install_root=${3:-$HOME/.vscode-server-oss-insiders-matrix}
official_product=${4:-$HOME/src/VSCode-linux-x64/resources/app/product.json}
official_vsda=${5:-$HOME/src/VSCode-linux-x64/resources/app/node_modules/vsda}

if [[ ! $commit =~ ^[0-9a-f]{40}$ ]]; then
	printf 'Usage: %s SOURCE_ROOT CLIENT_COMMIT [INSTALL_ROOT [OFFICIAL_PRODUCT_JSON [OFFICIAL_VSDA]]]\n' "$0" >&2
	printf 'CLIENT_COMMIT is required: use the commit requested in the Remote-SSH client log.\n' >&2
	exit 2
fi

# A source-built Code OSS client uses the OSS data-folder identity, while the
# Microsoft Remote-SSH extension selects the Insiders launcher. Keep those two
# independent pieces of identity explicit. Installing under a stale generic
# bin/ path can make Remote-SSH silently download and run an unpatched server.
server_data_folder=.vscode-server-oss
server_application_name=code-server-insiders
target=$install_root/$server_data_folder/bin/$commit

test -x "$source_root/node"
test -f "$source_root/out/server-main.js"
test -f "$source_root/out/vs/platform/terminal/node/ptyHostMain.js"
# Release bundles inline the terminal service into ptyHostMain.js, while an
# otherwise equivalent development compile keeps it in ptyService.js. Accept
# either layout, but require the launch configuration in the runtime payload.
if ! grep -q shellLaunchConfig "$source_root/out/vs/platform/terminal/node/ptyHostMain.js"; then
	test -f "$source_root/out/vs/platform/terminal/node/ptyService.js"
	grep -q shellLaunchConfig "$source_root/out/vs/platform/terminal/node/ptyService.js"
fi

mkdir -p "$target"
cp -a "$source_root/." "$target/"

test -f "$official_product"
test -d "$official_vsda"
cp "$official_product" "$target/product.json"
mkdir -p "$target/node_modules"
cp -a "$official_vsda" "$target/node_modules/"

node - "$target/product.json" "$commit" "$server_data_folder" "$server_application_name" "$source_root/package.json" <<'NODE'
const fs = require('fs');
const [path, commit, serverDataFolderName, serverApplicationName, sourcePackage] = process.argv.slice(2);
const product = JSON.parse(fs.readFileSync(path, 'utf8'));
product.commit = commit;
product.version = JSON.parse(fs.readFileSync(sourcePackage, 'utf8')).version;
product.quality = 'insider';
product.serverDataFolderName = serverDataFolderName;
product.serverApplicationName = serverApplicationName;
fs.writeFileSync(path, JSON.stringify(product, null, 2) + '\n');
NODE

# OSS-built server archives retain the code-server-oss launcher even after an
# official Insiders product.json is applied. Remote-SSH probes the branded
# launcher name when deciding whether the private commit is already installed.
if [[ ! -e $target/bin/$server_application_name && -x $target/bin/code-server-oss ]]; then
	ln -s code-server-oss "$target/bin/$server_application_name"
fi

printf 'Installed matching Insiders matrix server: %s\n' "$target"
node - "$target/product.json" <<'NODE'
const product = require(process.argv[2]);
console.log(JSON.stringify({
	commit: product.commit,
	quality: product.quality,
	serverApplicationName: product.serverApplicationName,
	serverDataFolderName: product.serverDataFolderName
}, null, 2));
NODE
"$target/bin/$server_application_name" --version
