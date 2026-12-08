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
