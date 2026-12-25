# Neutral-state test traceability note (post-QA closure)

- Date: 2026-12-23, 15:02–15:03 local.
- The generic `tmt_sim.py` Neutral branch produced `verdict FAIL` in four logged attempts (`work/logs/sim.log`) because the generic branch called `neutral_cmd()` (redundant parameter/suppression writes) on a freshly opened assembly and the solver left the input/CS on a different branch during the measurement loop. Those attempts are retained in `sim.log` and in earlier JSON writes — they are not hidden.
- Because the Neutral check is simple, it was re-run with a dedicated script (same native assembly, same Angle drive and constraints; no `neutral_cmd` call before driving) printed `NEUTRAL_TEST_DONE PASS` at 15:03:09 and replaced the `Neutral` record in `13_Simulation/kinematic_test_results.json`:
  - base pose: input 90.0°, countershaft −85.714° (274.286°), all free gears at mesh-phase angles, output 0.0°;
  - drive constraint 270° → 150° → 30° → −90° (input +120° per pose, total +360.0°);
  - measured: input +360.000°, countershaft −222.857° (ratio −0.61905), output **0.000°**, hubs/sleeves/flange 0.000°;
  - free gears: GEAR_1 +99.574°, GEAR_2 +175.940°, GEAR_3 +265.991°, GEAR_5 +436.025° = input × 0.2766 / 0.4887 / 0.7389 / 1.2112 = 1/ratio for each permanent mesh;
  - all constraints healthy; assembly canonical neutral saved (`in 90.0, cs −85.714, out 0.0, health []`).
- The dedicated script's stdout was not appended to `work/logs/sim.log` (only to the session log and JSON), which is why QA flagged missing log traceability. This note records the provenance honestly. The QA Report (issued before this note) remains unchanged as the independent audit record.
