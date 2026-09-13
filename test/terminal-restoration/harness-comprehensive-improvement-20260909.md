# Comprehensive harness improvement I-017 — September 9, 13:26 UTC

Status: QUALIFIED September 13, 10:32 UTC. Retained Docker/Arch boundary and
local GUI evidence plus TERRA-014's actual Windows literal/dependency/refusal
controls and TERRA-015's Windows GUI smoke complete the audited scope.
Parent reviewed raw output, configured payload identities, matching server,
four-reload/four-close/three-reopen log, terminal controller status and original
final PNG (SHA256 0a1deff9f039f8ba8e5de6524c449ce524cf82284e35cc723355abb77e939c15).
Evidence: `evidence/h031-i017-windows-smoke-20260913-r1/`.
Reset the comprehensive improvement counter and audited staging/dispatch/
handoff subsystem counters at qualification, preserving all historical failures
and independent rolling REPAIR accounting. Operational post-change sample is
one configuration and one Windows smoke without unexpected failures; no claim
of a statistically established failure-rate improvement is made.

September 13 recovery: TERRA-014 ran all six real Windows dispatch controls
once, completing at 10:22 UTC. Three literal/nested/dependency success controls
returned 0; the wrong-helper, missing-dependency and wrong-dependency controls
each returned 2 with the intended guard message. Parent reviewed the original
combined output. No unexpected failure; evidence is in
`evidence/h031-i017-windows-dispatch-20260913-r1/dispatch-receipts.txt`.
TERRA-015 now owns one-time retained Stable2600 configuration and a fresh
Windows GUI smoke. Qualification and counter reset still await that evidence.

September 9 qualification checkpoints:

- TERRA-012: original Docker and Arch logs confirm 6 dispatch, 106 runtime,
  3 archive-hash, 2 Windows-archive and 1 verified-helper tests per environment
  (118 each), all passing by 13:31 UTC. The worker's initially transposed count
  summary was corrected against the original logs; it was not a test failure.
- TERRA-013 assigned at 13:41 UTC: qualify the subsequent typed nested-map
  change with 8 dispatcher and 106 runtime checks in each environment.
  PASS: Docker completed 13:41:24 and Arch 13:41:47 UTC, all exits zero;
  parent reviewed original logs and exits. Evidence:
  `evidence/i017-nested-dispatch-docker-20260909-r1` and
  `evidence/i017-nested-dispatch-arch-20260909-r1`.
- Windows connectivity rechecked at 13:40 UTC: SSH still reports no route to
  10.73.42.138. Arch is reachable with 285,126,115,328 bytes available. This is
  a diagnostic observation of the existing outage, not a new failed test attempt.

Triggered by H-029/H-030/H-031 under the user's new three-cycle rule. Scope:
source-staging identity/encoding, maintenance transport/dispatch and runner
handoff prerequisites. This is a class-wide audit, not a relabeling of H-031.
Its relevant checks can share H-031 qualification evidence; do not duplicate
test jobs solely to obtain another session label.

## Initial audit findings

- H-029: archive paths and JSON-array boundaries crossed native Windows
  code-page/PowerShell contracts. The existing UTF-8 archive reader and real
  multi-file/Unicode fixture address that boundary. Preserve those assertions.
- H-030: repository blob bytes were confused with Git-archive materialization.
  The existing attestation compares canonical exported bytes, including EOL
  attributes; do not normalize bytes or trust synthetic cache HEAD metadata.
- H-031: ad-hoc maintenance callers still constructed nested shell/Python/
  PowerShell source. Pinned JSON requests and the shared encoded dispatcher
  remove that construction from prescribed handoffs. Actual raw output must
  accompany summaries; no unrequested timing wrappers or tools.
- Adjacent gap found by reading both staging helpers: `prepare-cached-windows-source.ps1`
  invokes the cache-copy and core-stage scripts; core staging invokes
  `windows-source-archive.py`. The new Windows dispatcher initially pinned only
  its entry point, unlike Linux's existing `run-verified-helper.py` dependency
  gate. Missing/stale imported helpers must be checked before the entry point
  can start any copy/rotation. Make the dependency list explicit, including an
  explicit empty list for standalone helpers, and add refusal coverage.
- The scheduled-build launcher accepts a parameter hashtable. Scalar-only
  dispatch would push that caller back to ad-hoc source construction. Add
  bounded literal hashtable encoding (not eval/interpolated JSON source), with
  nested-type/refusal tests and a real Windows fixture. Keep executable logic
  in pinned scripts; data remains data across the complete call chain.

## Qualification and effectiveness

Required before qualification: dispatcher/dependency failure-injection checks,
the existing archive materialization/Unicode and Linux helper controls, real
Windows literal/dependency/hash refusal controls, and affected GUI smoke/cleanup
checks. H-031's earlier local smoke remains retained; changed dispatcher inputs
need their own exact qualification. Windows10.73.42.138 is currently unreachable;
that does not waive its checks or establish an additional product defect.

Assess robustness only after comparable post-change operational samples exist.
Keep GUI run/attempt outcomes separate by lane/type and maintenance attempts in
a separate denominator. No before/after rate or improvement percentage has yet
been established. Prior failures remain; successful fixture injections do not
dilute failure rates. Only qualified completion resets the overall counter and
the three explicitly audited subsystem counters.
