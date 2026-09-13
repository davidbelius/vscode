# Palette opening must not send Escape to the shell

Scope: isolated harness correction, not a VS Code/Terminal Sessions patch and
not a comprehensive IMPROVE session. Original failure19:51:45UTC, September13.

## Evidence and diagnosis

Fresh Stable63bb Windows→SSH freestyle created a persistent panel terminal,
renamed it through the palette, then typed a tmux identity query. The query
started with `mux` instead of `tmux`; screenshots and tmux capture agreed.
Initial suspicion of Windows injection loss was corrected after reading the
original client trace: it sent t/m/u/x. Earlier the same trace sent a bare ESC
before opening Rename. Returned bytes began BEL/m/u/x.

The shared `gui-command-palette.sh` sent `gui_shortcut escape` unconditionally
before Ctrl+Shift+P, including when the terminal was focused. Bash Readline's
Escape-t binding is transpose-words; on an empty prompt it consumes t and rings
the bell. The GUI control below verifies this diagnosis independently of tmux
and Terminal Sessions. This differs from previous unfocused-BODY typing and
worker foreground/palette-dismissal failures; do not reopen a historical repair
merely because both involve input focus.

## Correction and qualification

Open the palette with its own shortcut; do not reset arbitrary focused controls
with Escape. Retain exact query/row validation, bounded observation, single
activation and refusal to replay unacknowledged commands. This does not modify
the old frozen freestyle run.

- Old helper SHA:0f290731f41848c5bc7d8db76801a7c0d65af9b661cab0bd4826724d8c433852.
- Corrected helper SHA:ec5d6fa4652dd28d72ecf26c011e7058545b6e9566043ad641bdd552273bb963.
- Unit suite SHA:e06d6b71ae2d84c847cdaf966ad38dfd1385b7621f7b62717722d1ed055a2682.
- TERRA065:five tests, sole new assertion RED on old helper. TERRA066:five tests
  GREEN after correction; shell syntax GREEN. Parent reviewed original outputs.
- Native GUI control SHA:1f25aca8eb14989eef615ae62cf908abb50c0fb0799c8f4e3177aa04f43c4b81.
  It creates ordinary Bash, renames with the native palette, verifies focused
  input, types a literal t and checks one-cell cursor advance. Original screenshots
  require parent inspection. It does not edit settings/storage or invoke private
  VS Code APIs. Run once in a fresh native operator; retain failures and cleanup.
- TERRA067 local old-helper negative control is running. Corrected local and
  Windows→SSH GUI controls remain pending; no GUI qualification claimed yet.

## Accounting and acceptance boundary

One spontaneous input failure is retained at its original time. Deliberate
negative controls are not additional unexpected failures. The third-in30min
trigger has not fired. No comprehensive improvement counter is reset. If
qualification uncovers a genuine unexpected failure, retain and classify it
before applying the rolling/recurrence rules.

The original freestyle ended without acceptance at20:05UTC; parent verified
controller71812 and actor74825 dead20:06. Source/package product identities did
not change. Both inner matrices remain documented as their actual historical
passes; fresh changed-harness qualification and fresh Windows freestyle are
required before personal handoff. No user profile/install was changed.

The disappearing untouched ordinary Bash was separate: backend serialization
requested708/713/714 but returned708/714, matching the explicit hasWrittenData
gate. That observation is not counted as a newly diagnosed product defect.

See [freestyle evidence](stable-freestyle-20260913.md) and
[chronological ledger](master-workflow-log.md).
