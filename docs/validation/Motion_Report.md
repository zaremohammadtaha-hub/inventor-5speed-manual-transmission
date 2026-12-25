# Motion & Kinematic Simulation Report ? S5M 5-Speed Manual Transmission

Status: **KINEMATIC STATES PASS (Neutral + 6 gears)** ? measured on the native Inventor assembly `11_Main_Assembly/5Speed_Manual_Transmission.iam` (CAD **Rev A.2** after 3D-interference closure); force-based Dynamic Simulation **NOT RUN**.

> Rev A.2 note: after the targeted 3D interference tests (see `Interference_Report_Addendum.md`) sleeve/rail travel was reduced from 9.5 mm to **8.8 mm** (0.2 mm face clearance) and parts were updated; all seven states were re-driven on the updated assembly with identical ratios. The dedicated Neutral test is logged in `work/logs/neutral_dedicated.log` (`13_Simulation/neutral_test_logged.json`), and all 7 saved configurations were individually reopened and verified (`State_Config_Verification.md`, 7/7 PASS). The Neutral entry inside `kinematic_test_results.json` is the pre-closure 15:03 PASS record (not overwritten); the post-fix Neutral evidence is the dedicated re-run `13_Simulation/neutral_test_logged.json` + `work/logs/neutral_dedicated.log`.

## 1. Method (native Inventor constraints, not a software sign flip)

- Kinematic master: `11_Main_Assembly/5Speed_Manual_Transmission.iam` ? 60 occurrences, 167 assembly constraints. Lower casing is the only grounded component (`DOF_Audit.md`).
- Gear relationships are native **Rotate-Rotate** constraints on physical gear axes: `GEAR_IN_CS` (-26/42 = -0.61905), `GEAR_1_MESH` (-21/47), `GEAR_2_MESH` (-30/38), `GEAR_3_MESH` (-37/31), `GEAR_5_MESH` (-45/23), `GEAR_REV_CS_IDLER` (-20/18) and `GEAR_REV_IDLER_OUT` (-18/45). Reverse relations are suppressed unless the reverse idler is shifted into the common mesh plane (X 0 ? ?49 mm).
- Hubs, blocking rings, sleeves and output flange are coupled 1:1 to the output shaft/hub by Rotate-Rotate constraints. Each selectable path has a dedicated coupling (`LOCK_1?LOCK_5`; `LOCK_4` = input?output direct 1:1), suppressed in Neutral; exactly one is released in each engaged state.
- Input drive: native Angle constraint `DRIVE_INPUT_ANGLE` (270.0 deg = nominal mesh pose; decreasing constraint angle rotates input positively).
- Sleeve travel **?8.8 mm**, rail travel ?8.8 mm (reverse 49 mm) and reverse-idler axial travel 49 mm are driven through bound constraint offsets / user parameters `S12_Travel`, `S34_Travel`, `S5_Travel`, `X_Idler`, `Rail_12_Pos`, `Rail_34_Pos`, `Rail_5_Pos`, `Rail_R_Pos`.
- Before each engagement the input angle is set so the 24 dog slots of the target gear (15? pitch) align with the 24 sleeve lugs; the sleeve is slid 8.8 mm and the coupling relation is activated. Engagement jump is recorded from actual transforms.

## 2. Measured results (input 360?, 3 poses/rev; actual occurrence transforms)

| State | Drive align const. [deg] | Input ? [deg] | Output ? [deg] | CS ? [deg] | Measured ratio i = ?_in/?_out | Theoretical | Error | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Neutral | - | 360.000 | 0.000 | -222.857 | free (no drive) | - | - | **PASS** |
| 1st | 276.92 | 360.000 | 99.575 | -222.857 | 3.61538 | 3.61538 | -0.0000 % | **PASS** |
| 2nd | 264.46 | 360.000 | 175.940 | -222.857 | 2.04615 | 2.04615 | 0.0000 % | **PASS** |
| 3rd | 260.08 | 360.000 | 265.991 | -222.857 | 1.35343 | 1.35343 | 0.0000 % | **PASS** |
| 4th | 270.00 | 360.000 | 360.000 | -222.857 | 1.00000 | 1.00000 | 0.0000 % | **PASS** |
| 5th | 270.92 | 360.000 | 436.025 | -222.857 | 0.82564 | 0.82564 | 0.0000 % | **PASS** |
| Reverse | 270.00 | 360.000 | -99.048 | -222.857 | -3.63462 | -3.63462 | -0.0000 % | **PASS** |

Target comparison: 1st 3.615, 2nd 2.046, 3rd 1.353, 4th 1.000 direct, 5th 0.826, Reverse ?3.635 vs ?3.6 target (+0.96% from the independent 20/45/18 tooth set).

### 2.1 Neutral (output decoupled)

- Input +360.0?, countershaft -222.857? (ratio ?0.61905, permanent mesh still transmitting), output shaft 0.000?, hubs/sleeves/flange 0.000?.
- Free-running gears: GEAR_1 %.3f?, GEAR_2 %.3f?, GEAR_3 %.3f?, GEAR_5 %.3f? = input ? 0.27660 / 0.48872 / 0.73886 / 1.21118 = 1/3.615, 1/2.046, 1/1.353, 1/0.826. Dedicated logged test (`work/logs/neutral_dedicated.log`): input +360.000, CS ?222.857 (expected ?222.857), output +0.000, unhealthy [] ? **PASS**.

### 2.2 Per-state evidence

- **1st**: sleeve/rail positions {'SLEEVE_12_X': 268.8, 'SLEEVE_34_X': 110.0, 'SLEEVE_5_X': 353.0, 'REV_IDLER_X': 0.0, 'RAIL_12_X': 8.8, 'RAIL_34_X': 0.0, 'RAIL_5_X': 0.0, 'RAIL_R_X': 0.0}; max |rotation jump| at coupling activation = 0.0000?; hubs/sleeve/flange follow output within 0.05?: True; gear-set deltas {'GEAR_1': 99.5745, 'GEAR_2': 175.9398, 'GEAR_3': 265.9908, 'GEAR_5': 436.0248, 'REV_IDLER': 0.0, 'REV_OUT_GEAR': 99.5745}; constraint health after engagement/final: [] / [].
- **2nd**: sleeve/rail positions {'SLEEVE_12_X': 251.2, 'SLEEVE_34_X': 110.0, 'SLEEVE_5_X': 353.0, 'REV_IDLER_X': 0.0, 'RAIL_12_X': -8.8, 'RAIL_34_X': 0.0, 'RAIL_5_X': 0.0, 'RAIL_R_X': 0.0}; max |rotation jump| at coupling activation = 0.0000?; hubs/sleeve/flange follow output within 0.05?: True; gear-set deltas {'GEAR_1': 99.5745, 'GEAR_2': 175.9398, 'GEAR_3': 265.9908, 'GEAR_5': 436.0248, 'REV_IDLER': 0.0, 'REV_OUT_GEAR': 175.9398}; constraint health after engagement/final: [] / [].
- **3rd**: sleeve/rail positions {'SLEEVE_12_X': 260.0, 'SLEEVE_34_X': 118.8, 'SLEEVE_5_X': 353.0, 'REV_IDLER_X': 0.0, 'RAIL_12_X': 0.0, 'RAIL_34_X': 8.8, 'RAIL_5_X': 0.0, 'RAIL_R_X': 0.0}; max |rotation jump| at coupling activation = 0.0000?; hubs/sleeve/flange follow output within 0.05?: True; gear-set deltas {'GEAR_1': 99.5745, 'GEAR_2': 175.9398, 'GEAR_3': 265.9908, 'GEAR_5': 436.0248, 'REV_IDLER': 0.0, 'REV_OUT_GEAR': 265.9908}; constraint health after engagement/final: [] / [].
- **4th**: sleeve/rail positions {'SLEEVE_12_X': 260.0, 'SLEEVE_34_X': 101.2, 'SLEEVE_5_X': 353.0, 'REV_IDLER_X': 0.0, 'RAIL_12_X': 0.0, 'RAIL_34_X': -8.8, 'RAIL_5_X': 0.0, 'RAIL_R_X': 0.0}; max |rotation jump| at coupling activation = 0.0000?; hubs/sleeve/flange follow output within 0.05?: True; gear-set deltas {'GEAR_1': 99.5745, 'GEAR_2': 175.9398, 'GEAR_3': 265.9908, 'GEAR_5': 436.0248, 'REV_IDLER': 0.0, 'REV_OUT_GEAR': 360.0}; constraint health after engagement/final: [] / [].
- **5th**: sleeve/rail positions {'SLEEVE_12_X': 260.0, 'SLEEVE_34_X': 110.0, 'SLEEVE_5_X': 361.8, 'REV_IDLER_X': 0.0, 'RAIL_12_X': 0.0, 'RAIL_34_X': 0.0, 'RAIL_5_X': 8.8, 'RAIL_R_X': 0.0}; max |rotation jump| at coupling activation = 0.0000?; hubs/sleeve/flange follow output within 0.05?: True; gear-set deltas {'GEAR_1': 99.5745, 'GEAR_2': 175.9398, 'GEAR_3': 265.9908, 'GEAR_5': 436.0248, 'REV_IDLER': 0.0, 'REV_OUT_GEAR': 436.0248}; constraint health after engagement/final: [] / [].
- **Reverse**: sleeve/rail positions {'SLEEVE_12_X': 260.0, 'SLEEVE_34_X': 110.0, 'SLEEVE_5_X': 353.0, 'REV_IDLER_X': -49.0, 'RAIL_12_X': 0.0, 'RAIL_34_X': 0.0, 'RAIL_5_X': 0.0, 'RAIL_R_X': -49.0}; max |rotation jump| at coupling activation = 0.0000?; hubs/sleeve/flange follow output within 0.05?: True; gear-set deltas {'GEAR_1': 99.5745, 'GEAR_2': 175.9398, 'GEAR_3': 265.9908, 'GEAR_5': 436.0248, 'REV_IDLER': 247.619, 'REV_OUT_GEAR': -99.0476}; constraint health after engagement/final: [] / [].

Notes: constraint HealthStatus 11778 = healthy; suppressed constraints report 11784. `sleeve_positions_mm` are global X positions read from transforms: SLEEVE_12 260 ?8.8, SLEEVE_34 110 ?8.8, SLEEVE_5 353 +8.8, REV_IDLER 0 ? ?49; rails 0 ? ?8.8 or ?49.

## 3. 4th gear direct drive
- `LOCK_4` connects input shaft directly to output shaft (ratio 1.0, same sense) through the 3/4 sleeve dog coupling; output ? 360.000? for input ? 360.000? with all output-gear locks suppressed ? true direct mechanical coupling, no fictitious gear pair.

## 4. Reverse gear
- `X_Idler` = ?49 mm slides the idler (on its fixed pin) from neutral [463?521] into reverse plane [414?472] (teeth [432?472]); reverse constraints are released only then. Measured idler +6.878? per +10? input; output gear/output shaft ?2.751? per +10? input ? ratio ?3.63462; output direction opposite to input. No sign-only software reversal.

## 5. Saved operating configurations
- Seven native configurations `13_Simulation/Configurations/State_<Neutral|1st|2nd|3rd|4th|5th|Reverse>.iam` ? regenerated with 8.8 mm travel, each 60 occ / 167 constraints / 0 unhealthy; individually reopened & verified 7/7 PASS (`State_Config_Verification.md`, `state_config_verification.json`). Recipe: `configurations.json`. Interactive switching template: `14_Automation/iLogic_Rules/Select_Gear.iLogic` (travel values updated to 8.8).

## 6. NOT TESTED / limitations (honest)

| Item | Status | Reason / supporting evidence |
|---|---|---|
| Whole-assembly single-call CAD interference | **NOT CHECKED** | Full 60-occurrence call crashed an earlier session; 68 unique targeted 3D pair combinations (70 rows) were run post-fix ? all PASS 0 mm? (`Interference_Report_Addendum.md`). Not every possible pair is covered. |
| Fine-step 360? 3D mesh sweep in assembly | **NOT CHECKED** | Each state measured over 360? input in 3 steps; 2D mesh check covers one full tooth pitch per pair (24+ steps); full 3D 5? sweep not executed. |
| Physical interlock & reverse lockout motion | **NOT TESTED (CAD)** | Parts & gate modeled; rails parameter-driven; interlock pins not solver-coupled. |
| Force-based Dynamic Simulation | **NOT RUN** | No DS joints/forces created; all results are kinematic constraint + Drive. |
| Shift-lever linkage motion | **NOT TESTED (CAD)** | Lever/tower/gate placed & locked static; rails/sleeves parameter-actuated. |
| Synchronizer cone friction dynamics | **NOT CHECKED** | Blocking rings rotate with hub in CAD; cone torque/shift effort by hand calc only. |
| Reverse idler pin cantilever deflection (new rear-pad support) | **NOT RE-VERIFIED** | Internal rib removed to clear sliding idler in Rev A.2; pin now cantilever from upper-cover rear pad ? earlier SF 2.07 assumed straddle supports. |

## 7. Reproduce
- `TMT_STATES=['Neutral','1st','2nd','3rd','4th','5th','Reverse']; exec(open('14_Automation/Validation_Scripts/tmt_sim.py').read())` inside Inventor MCP Python scope. Dedicated neutral: `tmt_neutral_test.py`. Configs: `tmt_make_configs.py`; verify: `tmt_verify_configs.py`.