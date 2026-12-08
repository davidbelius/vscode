"""Create a separate test client with a narrow pause before restored Bash starts."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil

SOURCE = '9ac14952213b3152c94ee1199a997b4b73c24a8e'
RUNTIME = 'c4453f8ea430795f941c1b2ff6c9321135a74a02'
MODULE = 'vs/workbench/contrib/terminal/browser/terminalInstance.js'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source_stage', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--runtime-app', type=Path, required=True,
                        help='An extracted, launchable Stable c445 resources/app directory')
    args = parser.parse_args()
    source = args.source_stage.resolve(strict=True)
    runtime = args.runtime_app.resolve(strict=True)
    destination = args.destination.absolute()
    app = source / 'resources/app'
    metadata = json.loads((source / 'qualification-stage.json').read_text())
    if (metadata['sourceCommit'], metadata['runtimeCommit']) != (SOURCE, RUNTIME):
        raise ValueError('Expected the exact combined client and Stable runtime')
    if json.loads((runtime / 'product.json').read_text())['commit'] != RUNTIME:
        raise ValueError('Dependency runtime differs')
    dependencies = (runtime / 'node_modules').resolve(strict=True)
    if not (dependencies / 'minimist/package.json').is_file():
        raise ValueError('The dependency runtime must contain its real Node modules')
    product_module = app / 'out' / MODULE
    raw = product_module.read_bytes()
    if hashlib.sha256(raw).hexdigest() != metadata['outputHashes'][MODULE]:
        raise ValueError('The terminal contribution differs from the client receipt')
    anchor = '      await this._createProcess();'
    source_text = raw.decode()
    if source_text.count(anchor) != 1 or '__vrtBlankTitleGate' in source_text:
        raise ValueError('Expected one original terminal initialization point')
    hook = Path(__file__).with_name('blank-title-gate.js').read_text()
    instrumented = source_text.replace(anchor, hook + anchor, 1).encode()

    def ignore(directory, names):
        if Path(directory) == app:
            return set(names) & {'node_modules', 'node_modules.old-test-donor'}
        return set()

    shutil.copytree(source, destination, symlinks=True, copy_function=os.link, ignore=ignore)
    (destination / 'resources/app/node_modules').symlink_to(dependencies, target_is_directory=True)
    target = destination / 'resources/app/out' / MODULE
    temporary = target.with_suffix('.diagnostic.tmp')
    temporary.write_bytes(instrumented)
    temporary.replace(target)
    metadata.update(stageRoot=str(destination), executable=str(destination / Path(metadata['executable']).name))
    metadata['outputHashes'][MODULE] = hashlib.sha256(instrumented).hexdigest()
    receipt = destination / 'qualification-stage.json'
    temporary = receipt.with_suffix('.diagnostic.tmp')
    temporary.write_text(json.dumps(metadata, indent=2) + '\n')
    temporary.replace(receipt)


if __name__ == '__main__':
    main()
