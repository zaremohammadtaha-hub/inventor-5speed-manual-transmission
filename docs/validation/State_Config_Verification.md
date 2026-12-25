# Saved State Configuration Verification (independent reopen of all 7 State_*.iam)

Date: 2026-12-23 19:39:42
Method: `14_Automation/Validation_Scripts/tmt_verify_configs.py` re-opened each saved configuration in Inventor after the Rev A.2 rebuilds, read constraint suppression/health, occurrence origins and orientations (no saving).

| State | Active coupling(s) | Active locks correct | Sleeve/rail/idler positions | Dog-slot phase error (mod 15 deg) | Constraint health | Verdict |
|---|---|---|---:|---:|---|---|
| Neutral | none | PASS | x = {'SLEEVE_12': 260.0, 'SLEEVE_34': 110.0, 'SLEEVE_5': 353.0, 'REV_IDLER': 0.0, 'RAIL_1_2': 0.0, 'RAIL_3_4': 0.0, 'RAIL_5': 0.0, 'RAIL_R': 0.0} | n/a | 0 unhealthy | **PASS** |
| 1st | LOCK_1 | PASS | x = {'SLEEVE_12': 268.8, 'SLEEVE_34': 110.0, 'SLEEVE_5': 353.0, 'REV_IDLER': 0.0, 'RAIL_1_2': 8.8, 'RAIL_3_4': 0.0, 'RAIL_5': 0.0, 'RAIL_R': 0.0} | 0.0 deg | 0 unhealthy | **PASS** |
| 2nd | LOCK_2 | PASS | x = {'SLEEVE_12': 251.2, 'SLEEVE_34': 110.0, 'SLEEVE_5': 353.0, 'REV_IDLER': 0.0, 'RAIL_1_2': -8.8, 'RAIL_3_4': 0.0, 'RAIL_5': 0.0, 'RAIL_R': 0.0} | 0.0 deg | 0 unhealthy | **PASS** |
| 3rd | LOCK_3 | PASS | x = {'SLEEVE_12': 260.0, 'SLEEVE_34': 118.8, 'SLEEVE_5': 353.0, 'REV_IDLER': 0.0, 'RAIL_1_2': 0.0, 'RAIL_3_4': 8.8, 'RAIL_5': 0.0, 'RAIL_R': 0.0} | 0.0 deg | 0 unhealthy | **PASS** |
| 4th | LOCK_4 | PASS | x = {'SLEEVE_12': 260.0, 'SLEEVE_34': 101.2, 'SLEEVE_5': 353.0, 'REV_IDLER': 0.0, 'RAIL_1_2': 0.0, 'RAIL_3_4': -8.8, 'RAIL_5': 0.0, 'RAIL_R': 0.0} | 0.0 deg | 0 unhealthy | **PASS** |
| 5th | LOCK_5 | PASS | x = {'SLEEVE_12': 260.0, 'SLEEVE_34': 110.0, 'SLEEVE_5': 361.8, 'REV_IDLER': 0.0, 'RAIL_1_2': 0.0, 'RAIL_3_4': 0.0, 'RAIL_5': 8.8, 'RAIL_R': 0.0} | 0.0 deg | 0 unhealthy | **PASS** |
| Reverse | GEAR_REV_CS_IDLER, GEAR_REV_IDLER_OUT | PASS | x = {'SLEEVE_12': 260.0, 'SLEEVE_34': 110.0, 'SLEEVE_5': 353.0, 'REV_IDLER': -49.0, 'RAIL_1_2': 0.0, 'RAIL_3_4': 0.0, 'RAIL_5': 0.0, 'RAIL_R': -49.0} | n/a | 0 unhealthy | **PASS** |
- Every configuration: 60 occurrences, 167 constraints, 0 unhealthy constraints; only `LOWER_CASING` grounded; inactive locks/reverse meshes suppressed (HealthStatus 11784 = suppressed).
- Sleeve positions with Rev A.2 travel 8.8 mm: SLEEVE_12 260 ?8.8 (1st +8.8 ? 268.8; 2nd ?8.8 ? 251.2), SLEEVE_34 110 ?8.8 (3rd +8.8 ? 118.8; 4th ?8.8 ? 101.2), SLEEVE_5 353 +8.8 ? 361.8 (5th); reverse idler X = ?49 in Reverse and 0 otherwise; matching rails ?8.8 or ?49; idler needle bearing follows idler (X = 491 + idler X).
- Engaged gear dog-slot phase error relative to output shaft = 0.0 deg (mod 15 deg) for 1st, 2nd, 3rd, 5th; input dog-slot phase = 0.0 deg for 4th; dog alignment confirmed in every saved state.
- Raw data: `13_Simulation/state_config_verification.json`. This closes QA finding that state configurations were not individually reopened.