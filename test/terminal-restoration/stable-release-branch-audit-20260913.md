# Stable release branch audit — September 13, 2026

Read-only canonical repository audit during the full Windows matrix. This is
branch/source evidence, not a new regression run or release acceptance.

Tested runtime: `63bb58a8cd6ee2fe607d3b282a523fb296f7390d`.
Current integration branch documentation head:
`2595194eac377be2e485d85008b6b95ae041ee77`.
`git diff` between these revisions is empty for `src`, `build`, `extensions`,
`remote`, `package.json` and `package-lock.json`. Documentation updates have
not changed the source/package candidate under test.

The following `git merge-base --is-ancestor` checks against63bb returned0:

- Previously qualified twenty-five-fix Stable combination50faeb0d141850041688e5fc8f8f97bc05938517.
- Independent profile-focus260074367b8bc1adbe79d6ca9c65cc39a527f17f.
- Independent transient-resizee515c54abc86c4538d04ba4fa98369ca275a1c66.
- Upstream disposal backportc107dba2e6cd7f1204941df141dd28bf0c0b81c7.

Rejected ordinary-readiness combination929a75ede5693a27479252c3a79355b8974e862f
returned1: it is not an ancestor. This ancestry check complements, but does
not replace, the earlier production-parity audit and nonpersistent-neighbor
regression controls.

Inspected complete commit chains of the three new Stable fix branches. Each
starts directly from unmodified Stable08d4889f9ec4a1685d257b9b95de036c8e1ce1e5;
none merges either of the other two branches. Profile and resize retain their
own tests, documentation and fix refinements. Disposal is the independent
upstream backport plus its documentation commit. All three independent refs
remain present in the canonical repository; the combined branch is separate.

This audit does not assert that every historical experimental branch is an
accepted fix or that every current branch-tip documentation commit was packaged.
The existing twenty-five-fix composition/source evidence remains in
`stable-verified-backports-integration-20260908.md`; current package and GUI
evidence is in `stable-disposal-integration-20260913.md`.
