# Paired shutdown snapshot experiment

The Stable experiment at `7696079bcdd` captures the current layout at the
shared close call site. The local and Remote SSH backends publish that
layout, capture the process buffers, then store both recovery records
together if the close-time operation completes within its budget.

The local fixture carries forward the older durable hidden-panel
regression from `259a4c37a35`. It uses the real shared shutdown method
and local backend, with a modeled PTY host. The original implementation
failed at the first close because the workspace layout record was absent.
The experimental implementation preserved the six panel terminals, their
order and proportions, and kept the editor separate across two successive
revivals with different process IDs. The whole LocalTerminalBackend suite
passed four tests.

Two live Linux Remote SSH runs used the same two message holds that
previously restored the old split in three fresh fixtures. Both patched
runs restored only Bash and passed the full revealed-panel comparison.
The genuine serialized buffer still contained the two old named processes
and Bash. The saved layout selected only the Bash process. The probe held
the ordinary layout updates and the old shutdown messages. The paired
shutdown itself followed the experimental product code. Both fixtures
verified client and server disposal.

The experiment covers these two reported failure paths. The test matrix
and a production rollout are outside this experiment.

## Integration on the older Insiders branch

The integration applies the paired close path to
`vibecoded/layout/durable-panel-layout-revival/fix`, based on Insiders
`f405fe233bb`. The new RemoteTerminalBackend regression seeds the old
layout, keeps the old PTYs in the buffer, and exercises the shared close
and restore methods. The previous branch tip restored the old layout and
failed the regression. The integrated tip passed the new remote regression
and all eight checks in the local backend suite, including the existing
confirmation and deadline checks. The live Remote SSH results above refer
to the separate Stable experiment.
