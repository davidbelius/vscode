# Controlled reproduction of the old split

This test constrains the ordering of two real Remote SSH operations on the
combined Stable client at `9ac14952213` and its server at `6f424f1e276`.
It creates a named split through the workbench, waits for that layout to be
acknowledged, closes the two terminals in the UI, and creates a default Bash
terminal. Before closing the window, the visible panel must contain only Bash.

The `hold-both` mode leaves the exact two old PTY shutdown calls undelivered
and holds later layout publications until the old window closes. It uses the
actual close and reopen actions, the actual serialization response from the
remote PTY host, and the actual workspace storage on reopen. It reads the
stored layout IDs and original PTY titles in the new renderer. The new
renderer starts normally with all gates off. The test supplies no terminal
titles, layout records, or serialized process payloads.

The no-holds control uses the same instrumented stage and fixture steps,
with neither RPC gated. Its oracle is whether the old split comes back. A
blank rendering of the replacement Bash is a separate outcome and still
satisfies that control if the saved layout and serialized process identify
Bash alone. The two single-hold modes let the two effects be observed
independently.

This demonstrates a sufficient ordering for the observed split return. The
original intermittent fixture did not record the outgoing RPCs or saved
process IDs, so its exact ordering remains unverified.

## Run

Run `stage_ordering_probe.py` on the Linux desktop host. Pass the original
combined client stage, the extracted dependencies from the matching Linux
runtime, and a fresh absolute destination. The probe makes a private copy
with two instrumented modules and recomputes their staged output hashes.

```sh
python stage_ordering_probe.py ORIGINAL_STAGE DEPENDENCY_NODE_MODULES DIAGNOSTIC_STAGE
```

From the harness repository, run on an owned display with its private
Xauthority file. Use the split client/server role receipt for the combined
Stable candidate. Specify a fresh result path.

```sh
nice -n19 python -B /path/to/reproduce_ordering.py \
  --roles /path/to/combined-stable-roles.json \
  --root /path/to/owned/qualification-root \
  --stage /path/to/diagnostic-stage \
  --display :43 --xauthority /path/to/owned/qualification-root/authority \
  --mode hold-both --output /tmp/old-split-held
python /path/to/check_ordering.py /tmp/old-split-held
```

The underlying harness produces a failed layout assertion when the target
bug occurs. The checker validates the observed failure signature and reports
success only when the requested evidence and complete client and server
cleanup are present. Pass the result directory from a separate
`--mode control` run to validate the matched control.

## Verified outcomes

Three fresh fixtures with both holds all restored the old split. The saved
layout named the two old PTY IDs, and the genuine serialized buffer contained
those two processes plus Bash. Both no-holds controls restored only the new
process. The two single-hold runs also kept the old split out of the panel.
With only the layout held, the old IDs remained in the saved layout but the
old processes were absent from the serialized buffer. With only shutdown
held, the old processes remained in the buffer but the saved layout named
only Bash. Several of these controls displayed a blank title on the single
replacement terminal. The persisted process title in each was still Bash.

`ordering-observations.json` records the seven settled fixtures, their
comparison results and hashes, the layout and buffer read on reopen, and
verified client and server disposal.
