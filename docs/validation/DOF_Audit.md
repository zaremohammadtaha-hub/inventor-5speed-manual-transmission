# DOF & Constraint Audit ? S5M Main Assembly

Date: 2026-12-23 17:11:37  |  File: `11_Main_Assembly/5Speed_Manual_Transmission.iam`  |  Read-only audit: `14_Automation/Validation_Scripts/tmt_dof_audit.py` ? `13_Simulation/dof_audit.json`

- Occurrences: **60**  |  Constraints: **167**  |  Unhealthy (non-suppressed): **none (0)**  |  Grounded: **['LOWER_CASING']**
- Every one of the 167 constraints is mapped to a functional group below (ungrouped = 0).

## Constraint groups (actual names in the model)

| Group | Count | Names / prefix |
|---|---:|---|
| stationary_3flush_locks | 42 | `LOCK_<part>_X/Y/Z` ? 3 origin-plane flush/mate locks on each of 14 stationary housing/selector parts (42 = 14?3) |
| gear_mesh_relations | 5 | `GEAR_IN_CS`, `GEAR_1_MESH`, `GEAR_2_MESH`, `GEAR_3_MESH`, `GEAR_5_MESH` (always active) |
| reverse_mesh_relations | 2 | `GEAR_REV_CS_IDLER`, `GEAR_REV_IDLER_OUT` (suppressed except Reverse) |
| selectable_locks | 5 | `LOCK_1?LOCK_5` (input/output coupling; suppressed except selected gear; LOCK_4 = direct 1:1) |
| axis_mates | 37 | `AX_/BRGAX_/HUBAX_/SLAX_/RGAX_` ? 37 rotating occurrences aligned to assembly main/CS/idler axes |
| axial_positions | 37 | `POS_/BRGPOS_/HUBPOS_/SLPOS_/RGPOS_` ? one axial position constraint per rotating occurrence (37) |
| rotation_couplings_1to1 | 14 | `HUBROT_/SLROT_/RGROT_/FLANGE_ROT/REVOUT_ROT` ? 1:1 couplings to output shaft/hub (14 = 3 hubs + 3 sleeves + 6 rings + flange + reverse gear) |
| rail_guides | 8 | `RAILGUIDE_<rail>_Y/Z` ? 2 guide constraints per rail (8) |
| rail_positions | 4 | `RAILPOS_<rail>` ? axial slide position, parameter-bound (4) |
| fork_ties | 12 | `FORKTIE_<fork>_X/Y/Z` ? 3 flush constraints fixing each fork to its rail (12 = 4?3) |
| drive_angle | 1 | `DRIVE_INPUT_ANGLE` ? input angle drive constraint (270? nominal) |

## DOF assessment by component class (constraint-based)

| Component class (count) | Constraints present | Free DOF (solver) | Actuated DOF / note |
|---|---|---|---|
| Lower casing (1, grounded) | Grounded | 0 | Reference component |
| Stationary housing / selector parts (14) | 3-flush rigid lock (42 constraints) | 0 | Fully fixed to assembly origin/lower casing |
| Input shaft (1) | 1 axis mate + 1 axial flush + DRIVE_INPUT_ANGLE | 0 | Rotation (1 DOF) actuated by input angle parameter; drives input gear z26 |
| Countershaft cluster (1) | 1 axis mate + 1 axial flush + GEAR_IN_CS | 0 | Rotation driven from input via ?26/42 Rotate-Rotate |
| Output shaft (1) | 1 axis mate + 1 axial flush | **1** (rotation about X) | Free in Neutral; locked to selected gear/input by one LOCK_x in gear (0 free then) |
| Free output gears 1/2/3/5 (4) | axis mate + axial flush + mesh relation | 0 | Rotate at CS-driven mesh ratio; remain free relative to output shaft unless sleeve locks them |
| Synchronizer hubs (3) | axis mate + axial flush + RotateRotate 1:1 to output shaft | 0 | Rotate with output shaft |
| Blocking rings (6) | axis mate + axial flush + RotateRotate 1:1 to hub | 0 | Rotate with hub (friction dynamics not modelled) |
| Synchronizer sleeves (3) | axis mate + axial position (param) + RotateRotate 1:1 to hub | 0 free | 1 axial sliding DOF actuated by `S12_Travel`/`S34_Travel`/`S5_Travel` (?8.8 mm (Rev A.2; design 9.5 mm)); rotation coupled to hub |
| Output flange + reverse output gear (2) | axis mate/flush + RotateRotate 1:1 to output shaft | 0 | Rotate with output shaft |
| Reverse idler (1) | axis mate + axial position (`X_Idler`) | **1** (rotation) in Neutral | Axial slide DOF actuated by `X_Idler` (0 ? ?49 mm); in Reverse the two mesh relations remove the free rotation (driven) |
| Reverse pin + thrust washers (3), bearings/seals/needle cages (12) | axis mate + axial flush | axisymmetric spin about own axis only (non-functional) | Rotationally symmetric components; no functional DOF |
| Shift rails (4) | 2 guide flushes + axial position (param) | 0 free | 1 axial sliding DOF actuated by `Rail_12_Pos`, `Rail_34_Pos`, `Rail_5_Pos`, `Rail_R_Pos` |
| Shift forks (4) | 3 flush ties to rail | 0 | Rigidly follow their rail |

## Summary

- Only intended functional motions exist: input rotation (driven), output rotation (free or coupled by one selector lock), free-gear rotation through permanent meshes, axial sleeve/rail/idler sliding (parameter-actuated), and the reverse-idler rotation (free in neutral, driven in reverse).
- Sleeve/rail/idler strokes are driven directly by native constraint offset parameters instead of friction contacts; therefore they appear as 0-free-DOF (actuated) in a solver sense. Physical travel limits/stops are not modelled as hard contact constraints in the solver; travel values (+/-9.5 mm, ?49 mm) and saved-state positions were verified in `State_Config_Verification.md`.
- DOF evidence is **constraint-based** (from the 167 actual assembly constraints); live per-occurrence DOF readout from Inventor UI was not available via the API used.