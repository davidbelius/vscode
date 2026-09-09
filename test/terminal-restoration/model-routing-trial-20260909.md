# Model routing trial — September 9, 2026

The user authorized one Terra medium test-runner trial after discussing this
division: Astra xhigh retains orchestration, regression design, diagnosis,
upstream research, product/harness fixes, freestyle exploration and acceptance;
Terra medium executes specified tests with the existing harness.

This is a bounded trial, not yet a blanket change to all workflow stages.
No tool has changed the main conversation's model or reasoning setting.

## Assignment

Subagent `terra_pr333397_trial` uses `gpt-5.6-terra`, reasoning `medium`, with
a concise task handoff rather than the complete conversation history. It owns
only the existing Windows source-regression task for exact upstream PR333397
head `481d87fda375a8fb427c5cb79ad98bc1c965b968`. The parent finishes repair
documentation concurrently; no second test controller or GUI run is permitted.

- Verify the completed build and all pinned helper/manifest checksums.
- Dispatch the existing source-test script once, into fresh scoped evidence.
- Monitor authoritative task/process state and collect the actual test results.
- Report unexpected failures or ambiguity to the parent without modifications,
  retries, relaxed assertions or improvised recovery.
- Preserve logs and provide a concise report with exact revision, timestamps,
  named assertions, counts, cleanup, artifact paths and scope limitations.

The parent must inspect the decisive evidence before allowing the next gate.
The test is source validation, not Windows GUI restoration acceptance. Routine
test-script transpilation/Electron preparation is permitted; manually changing
dependencies, source or harness is not. The existing memory limits, isolated
profiles, sequential GUI ownership and failure-accounting rules remain intact.

## Evaluation

Check whether Terra follows the frozen test plan, notices real stoppages,
preserves failures, reports the correct test scope, and returns sufficient
evidence without requiring the parent to duplicate routine monitoring. Do not
claim savings from model pricing alone or call this trial successful before
reviewing its actual report. Results are pending.
