# Model routing trial — September 9, 2026

## Standing policy adopted after the trial

The user subsequently instructed: use Terra for prescribed test runs from
now on. This is now the standing workflow, recorded in `/workspace/AGENT.md`
under Model routing and test-runner ownership. The historical trial below
remains evidence; its one-run limitation no longer governs future assignments.
Terra medium executes/monitors the prescribed runs and escalates ambiguity;
the parent retains design, repairs, research, freestyle and final review.

Official OpenAI documentation supports explicit per-subagent model/effort
selection and otherwise describes inheritance from the parent. We use explicit
`gpt-5.6-terra`/`medium` for workers, without changing global or parent settings.
[Subagent configuration](https://learn.chatgpt.com/docs/agent-configuration/subagents),
[Terra model](https://developers.openai.com/api/docs/models/gpt-5.6-terra).
This guidance informed explicit worker selection and ownership boundaries;
it does not establish measured savings or replace the local trial evidence.

## Historical bounded trial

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
reviewing its actual report.

First outcome: Terra dispatched the intended source task once and reported
its terminal preflight failure at10:23:11UTC, without retry or edits. It
identified zero executed tests rather than reporting a product failure/pass,
and preserved the log/build receipt. Parent independently reviewed those files
and the canonical archive, confirming a manifest Git-blob/CRLF-materialization
mistake. This is counted as a harness preparation failure under the broad
workflow rule, not omitted because Electron had not started.

Parent repaired the manifest and added canonical-archive attestation tests.
Terra verified all13 actual Windows raw input hashes against the corrected pin
and preserved a structured receipt. Its next disk-space check correctly stopped
before dispatch at786MiB; after parent cleanup, it independently observed5.26GiB
and began the explicitly authorized sequential repair smokes. No assertion,
source byte or helper was changed by Terra. These are encouraging execution
and escalation checks, not yet a completed regression-run trial or proven
usage savings. Parent retains the final qualification/acceptance decision.

The authorized repair smokes subsequently passed: local10:41:52UTC and
Windows10:45:03UTC, each with4reloads/4normal closes/3reopens and scoped
cleanup. Parent reviewed the receipts and original-resolution final images
before explicitly authorizing source-regression r2.

Final bounded trial result: r2 passed at10:52:26.5041842UTC on the exact
upstream commit. Terra observed the actual task terminal state (Ready/result0),
reported both named ExtHostTerminalService assertions plus the clean-registry
check (3passing), and verified all13 post-test raw source hashes and absence
of scoped source processes. Parent independently read the result, verification
receipt and Electron output. No test was skipped or its leak guard suppressed.
The retained Electron log includes Node warnings and GPU subprocess recovery
messages; these do not establish GUI qualification. `guiAcceptance` is false.
Evidence: `evidence/upstream-pr333397-exact-head-test-20260909-r2/`.

Terra followed the frozen plan, escalated the preparation error and low-disk
condition, and supplied adequate evidence without taking over diagnosis or
changing assertions. This supports the execution-only delegation trial; it
does not measure usage savings, establish blanket delegation policy, or pass
the remaining Stable integration, GUI, freestyle and personal-install gates.
