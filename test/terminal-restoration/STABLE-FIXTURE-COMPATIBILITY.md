# Vibe coded integration regression-fixture compatibility

This test-only branch is based on Stable integration
`5c2e8e2eb17082abeae7f45c689eb36ee9c9b8f1`. It does not add a product fix,
change an independent fix branch, or alter packaged runtime behavior.

The full source gate exposed five stale fixture failures in
`~/master-source-stable-20260907-r1` on ArchSurface. Backport the existing
Insiders editor `processReady`, terminal-group `instances`, and backend
`whenReady` fixtures. The native desktop source gate passed first on Insiders
`08c61b7872fd56d98df0270a41294b6c0eea22a4` at
`~/master-source-insiders-20260907-r2` (1,244 tests passing, 15 pending).

Stable publishes layout separately immediately before snapshot persistence;
Insiders passes layout in the persistence call. Accordingly, the shutdown
regression must assert one intentional pre-snapshot layout write on Stable
and no additional write from a topology event while persistence is pending.
It still requires the process snapshot to be pending and still rejects a
disposal-driven overwrite. Exercise `_saveTopologyState`, as the current
Insiders regression does, rather than the old debounced event path.

Run these tests in the repository's desktop Electron unit runner. The web
runner intentionally skips native shutdown revival and is not an equivalent
gate. A corrected source pass is not a substitute for the enabled GUI matrices
or fresh Windows freestyle acceptance.

The package under GUI test remains the original 5c2e8e2 candidate. Record
this test revision separately and verify the diff contains only tests and
documentation. Do not relabel the package as this test-only revision.
