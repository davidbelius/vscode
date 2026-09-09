# Harness repair2329 — repeated screenshot misinterpretation

Reopened2026-09-08 at23:29UTC under the immediate same-repaired-mechanism
recurrence rule, not by waiting for three failures. This is21 actual repair
activations on September8, plus the previously recorded retrospective trigger.
Original erroneous observations were23:07–23:10 (mixed terminal layout) and
23:19–23:21 (native no-input frame). They remain retained with corrections.

## Diagnosis and change

The agent described a full prompt as blank even after reopening the original
image. Default-resolution viewing and repeated prose were insufficient; lack
of prompt text in `body.innerText` also says nothing about xterm canvas output.
No capture code, production source or GUI assertion caused this error.

New read-only `screenshot_region.py` records original PNG SHA256, explicit
original-pixel rectangle, dominant background, contrast threshold, foreground
count/bounds and RGB-region hash. It rejects out-of-bounds/oversized regions,
nonopaque/non-PNG inputs and output overwrite. It does NOT create edited
images, focus controls, perform OCR, or assert product correctness. Workflow
rules now require original-resolution inspection plus this numeric cross-check
before describing absent canvas output. Foreground alone is not a pass.

## Qualification

- Docker:9 pixel tests PASS,3 PNG tests explicitly SKIPPED (Pillow absent).
- ArchSurface:all12 tests PASS, reconfirmed during this repair, including actual PNG
  read-only hash, transparency rejection and no-overwrite fixtures.
- Retained966 mixed round3 and native rapid-close no-input5s PNGs: rectangle
  `(360,625,590,30)` has1545 foreground pixels each, bounds
  `(370,631)-(727,649)` and identical region hash
  `2d0d9b44f32a89cb74a08910c36b08d8f24d45a73b98c930619550dca1f56ffc`.
  Original-resolution visual inspection confirms the complete prompt.
- Negative control `(360,700,590,30)` in that same native image has0 foreground
  pixels. This proves only that selected region is uniform, not a missing shell.
- Fresh native GUI operator966 passed its own four-cycle smoke, created bash,
  closed/reopened normally, and captured the physical display with Chat focused
  and no corrective terminal input. Physical PNG SHA256
  `7d6d22935960dc50eda61a5375d494b4d428e423e61bc4992003aa4b45aa9dcc`;
  rectangle `(600,715,500,40)` has1507 foreground pixels. Operator cleanup
  completed23:29:24; controller2254423/start37333758 and child2256707 gone.
- Retained actual Windows raw-f7 failure image,2734x1728 pixels, SHA256
  `43232de4b06e45fc364d526353e63faf1273584391a8e0f4ef44c671618d5547`:
  original-resolution prompt inspection and rectangle `(745,1180,660,45)`
  give5269 foreground pixels, bounds `(750,1186)-(1389,1219)`. The focus
  regression remains RED: this image check does not change its assertion.

JSON receipts are in `evidence/screenshot-region-repair-20260908-r1` (same
basename in the Arch account home); source-image paths/hashes are recorded
inside. Native operator evidence is `evidence/inactive-panel-native-local-20260908-r1`.
All previous images and mistaken descriptions are retained.

## Resumption scope

Qualified23:44UTC for read-only evidence inspection. The frozen full33 local
run is unchanged and PASS23:21:09, controller2178554/start37110334 and child
2181013 verified gone. No full-matrix assertion was invalidated by the prose
error, so replaying that unchanged suite is not a substitute for the still
missing Windows gates. Independent824 Windows focused GUI is next, with its
own fresh smoke; then integration966 focused/full Windows. No Stable focus
backport yet, no personal installation changed. Hint/cursor-resize investigation,
Stable gates, fresh freestyle and exact permanent-launcher handoff remain open.
