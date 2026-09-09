# Delegated build handoff clarification

September 9, 2026, 12:20:37 UTC: TERRA-007 paused before Linux staging because
the dependency donor's synthetic Git HEAD was `0246ad523261932d8c26a2992a1d476fc093b486`,
not its packaged source identity `84b23ed04cae9c3f41160b4448a9305d4c3de62c`.
This was an erroneous additional worker preflight gate, not source divergence
or a product failure. The archived cache and synthetic Git metadata had been
documented; the assignment should explicitly name actual-file validation as
authoritative rather than leave room to infer a HEAD gate.

The parent ran the unchanged `run-vscode-build.py::validate_source_inputs`
against the canonical mirror and expected84b. It passed for the complete core,
Node version file, root package/lock/product metadata, build package/lock and
Electron checksums. Canonical84b→2600 also has no dependency, build-tooling or
extension-source changes. No donor files were modified.

The worker was instructed to use that validator and the runner's uid1002
cgroup path, not guessed Git metadata or the root cgroup. Staging started once
at12:23:09 and completed12:23:58UTC. No failed build was retried. This isolated
failed preflight adds one actual harness attempt (September9 total20), not a
formal repair activation or product defect; the third-in30-minute trigger did
not fire. Previous failures remain retained.

The subsequent read-only desktop memory plan correctly reported insufficient
headroom after copying the cache. No build started. This preventive resource
observation is not another failed build or permission to retry unchanged.

TERRA-006 also ended monitoring turns while its Windows copy remained live.
The parent promptly continued the same assignment/task; no task restart or
test failure occurred. Workers must keep owning live jobs, or explicitly hand
them over. A claim that monitoring continues is not itself a live observer.
These ownership corrections belong to this improvement session, not extra
failed test attempts.
