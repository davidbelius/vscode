# Revealed panel changes after reopening a Remote SSH workspace

The combined Stable client at `9ac14952213` includes the generalized process-title fix. The tests pair it with the existing combined Stable server at `6f424f1e276`. Each attempt uses a new workspace, client profile, and server attempt.

The Row 5 startup sequence creates named split terminals `panel-A` and `panel-B`, moves a terminal into an editor, and hides and reveals the panel. At the revealed-panel checkpoint, close the named panel terminals and establish a single default Bash terminal. Gracefully close all client processes and reopen the same workspace. Compare the complete layout once the panel contains at least one terminal. If the first comparison passes, repeat that close and reopen once in the same fixture.

The classifier records a blank-title outcome only if the comparison moves from one `bash` terminal to one empty title and the rest of the compared layout matches. It separately records the earlier named split terminals returning. The prior four fresh attempts yielded two blank titles, one pass, and one return of the named split. Both signatures occurred through the normal close and reopen path without injecting titles or editing persisted state.

## Run a batch

From the test harness repository, use the combined client stage and split client/server role receipt used in the retest.

```sh
python /path/to/diagnosis-revealed-panel-reopen/reproduce.py \
  --roles /path/to/combined-stable-roles.json \
  --root /path/to/owned/qualification-root \
  --stage /path/to/combined-client-stage \
  --output /tmp/revealed-panel-reopen-new
```

The batch records separate observations and stops after seeing both signatures or reaching the attempt limit. It retains per-attempt logs and consults cleanup receipts before counting a comparison. Exit zero from a single underlying runner only means it settled. The product outcome comes from the comparison. The batch returning both signatures demonstrates reproduction, while per-attempt timing and the underlying causes remain open.

Use `--outcome blank-title` or `--outcome restored-old-split` to run a batch for
one signature. The optional `--immediate-close` experiment uses the first
inventory showing only Bash as the before snapshot and goes straight to the
normal close and reopen command. This shortens the interval after changing
the panel without modifying the stored layout.

## Live verification

The normal batch reproduced the blank title in four of five fresh fixtures
that reached the target assertion. Three hit it on their second reopen and
one on its first. The other three fixtures stopped before that comparison
with harness errors. The named split was observed in the fourth original
fixture and did not recur in this batch.

The first immediate-close fixture kept Bash on both target reopens, then
hit a later harness failure. The next two attempts stopped at launch because
the staged client's dependency tree was a symlink to a donor checkout that
was no longer present. This experiment did not establish a repeatable
trigger for the split.

## Controlled reproduction of the blank title

Use this procedure for the blank-title observations from original attempts
1 and 2. It uses the same combined Stable client and the real Linux Remote
SSH server. The narrower fixture retains two editor groups, a named
terminal editor, the named panel split and the single default Bash
replacement, while omitting the unrelated editor moves.

The diagnostic client has one change in the compiled terminal contribution.
When armed for a reopen, it pauses before starting a restored Bash terminal
with a process title source. While paused, the driver requires exactly one
visible row, verifies the accessible title is empty for that instance and
compares the full layout against the pre-close layout. It then releases the
original startup and requires the same instance to acquire the `bash` title.
The hook releases automatically after 60 seconds if the driver fails to
acknowledge it. It never assigns a title or modifies saved terminal metadata.

Create the private stage on the Linux test host from the combined client
stage and an extracted, working Stable `c445` runtime's `resources/app`
directory. The runtime supplies real dependencies, avoiding links into a
disposable build checkout.

```sh
python stage_deterministic.py /path/to/combined-client-stage \
  /path/to/diagnostic-client-stage --runtime-app /path/to/stable/resources/app
```

From the test harness repository, run one fresh fixture per command and
choose the reopen to hold. A second-reopen trial first verifies a normal
reopen with the Bash title present.

```sh
python /path/to/diagnosis-revealed-panel-reopen/deterministic.py \
  --roles /path/to/combined-stable-roles.json \
  --root /path/to/owned/qualification-root \
  --stage /path/to/diagnostic-client-stage \
  --output /tmp/blank-title-first --hold-reopen 1
```

Repeat with `--hold-reopen 2` and a new output directory for the second
reopen. The driver exits successfully only when it verified the blank-title
comparison at the requested reopen, release and recovery of the same
terminal instance, and cleanup. The controlled ordering establishes a
repeatable way to trigger the symptom. A passive trace of a spontaneous
failure also found genuinely empty saved metadata and eventual Bash
title initialization. The exact timing responsible for every spontaneous
failure remains unconfirmed.

### Root cause observed in an unpaused reopen

A fresh Linux Remote SSH run on `9ac14952213` reproduced the original
one-row blank title with passive tracing only. The trace sampled DOM rows and
title events together in the same renderer, using the same monotonic clock.

- The restored persistent process supplied empty title metadata. VS Code
  created the panel row before the remote Bash process was ready, so the row
  had an empty title.
- The startup harness's readiness check accepted an empty terminal list.
  The follow-up wait accepted the first visible terminal row as soon as the
  panel contained one row, without checking its title readiness again. This
  was the snapshot used for the failed comparison.
- Bash then reported ready and the normal client initialization assigned
  `bash`. The same terminal instance rendered `bash` in the next sample,
  140.8 ms after the test read the blank row, without focus or input.
- VS Code subsequently received the empty saved title at the post-create
  application point while its title already read `bash`. The generalized
  guard preserved `bash`.

The title can therefore be blank during real restoration even though the
eventual title is correct. The observed startup test failure comes from
sampling before title initialization. The diagnosis covers the blank-title
signature. The old named split reappearing has a separate investigation.

See `root-cause-observation.json` for the event order and evidence digests.
