# Untouched terminal restoration

## Observed behavior

On Linux Remote SSH, open two independent Bash panel tabs with persistent sessions enabled. Leave both prompts untouched. Choose File > Close Window, wait two seconds after the window disappears, and reopen the same folder. A single fresh Bash appears. Both original PTYs are missing. With one unsubmitted x in each prompt, both tabs return. The stock build then shows blank labels, covered by remote-empty-title-on-reconnect.

Stock fe7fbeb4 and combined 604d1ecf both saved zero process records for untouched shells. The combined layout still listed both IDs. See summary.json and the per-run PTY extracts. The paired runs used separate private profiles, displays, and server directories. One setup timeout and one unsuccessful window close preceded the completed stock pair.

## Archived decision — 2026-12-15

Keep upstream behavior. VS Code intentionally requires interaction or prior replay for session revival. The stock failure demonstrates a proposed change in behavior. The paired control explains why the earlier scrollback-marker test passed. Typing the markers made both shells eligible. The blank-title issue remains independent.

- In [issue #135811](https://github.com/microsoft/vscode/issues/135811#issuecomment-952132137), Daniel Imms proposed saving only interacted-with sessions to avoid accumulating restoration banners. [The November 2021 change](https://github.com/microsoft/vscode/commit/cd66eec870313c3a4cccc5932a5d9def6b385cb6) added the exact hasWrittenData condition to serializeTerminalState.
- [The June 2022 follow-up](https://github.com/microsoft/vscode/commit/bfa57bdad5012d29e437e97747b4128d33e0bbf6) explicitly describes skipping initial revival when there was no interaction.
- [Megan Rogge confirmed the interaction requirement in April 2024](https://github.com/microsoft/vscode/issues/210441#issuecomment-2059426014).

David chose to leave this behavior in place. Treat restoring explicitly opened, untouched tabs as a possible feature request. Exclude this case from active regression and combined-fix testing.

## Retained experiments

- VS Code unit test a6e39dfde9e on archived/vibecoded/terminal/untouched-terminal-restoration/insiders/fe7fbeb4/unit-test.
- Internal Remote SSH harness 46bc872 on archived/regression/untouched-terminal-restoration.
- Stock Insiders fe7fbeb4 saved neither untouched process. With one unsubmitted character per shell it saved PTYs 5 and 6 and revived them as 7 and 8. The standalone unit test likewise omitted only the two untouched requested PTYs.

The original investigation and regression plan are available in the preceding commit d3a51fe0aec.
