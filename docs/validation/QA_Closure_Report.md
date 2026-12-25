# Independent QA Closure Report - S5M 5-Speed Manual Transmission (CAD Rev A.2)

- **Audit snapshot:** 2026-12-23 19:53 local (files on disk at that time; see limitation on concurrent edits below).
- **Auditor:** independent QA auditor (closure phase). **Read-only**: no CAD, drawing, export, analysis file, Excel/CSV or existing report was modified. **No Autodesk Inventor / COM session was started or attached.** The only file written is this report.
- **Relation to pre-closure audit:** `15_Validation_Reports/QA_Report.md` (16:10, 59 checks: 28 PASS / 14 FAIL / 14 NOT CHECKED / 1 ASSUMED / 2 N/A) is retained unchanged as the audit record. This report verifies only what the closure phase added or changed and re-issues the verdict.
- **Method:** system Python 3.12 (json/csv/glob/hashlib/Pillow) and the config venv (PyMuPDF/fitz) run read-only from the command line. Every number below was recomputed from the raw JSON/CSV/PDF/scripts on disk or read directly from the file; nothing was taken from a summary claim without checking it.
- **Spec validation:** this is an existing project with a custom folder layout (`00_Design_Basis ... 16_Exports`, `work/`, `5Speed_Manual_Transmission.ipj`); it has **no Excel design spec** and no `.opencode/inventor-project.json`. `spec_tool.py validate` / `spec_sha256` checks are therefore **N/A**; the project design documents (`00_Design_Basis/Design_Specification.md`, `14_Automation/Build_Scripts/tmt_params.py`) are the design basis, as in the original audit.
- **Limitation (live CAD):** no `.ipt/.iam/.idw` geometry, constraint state, occurrence count, interference or iProperty value could be re-measured in Inventor. All CAD statements are verified from the raw simulation JSONs, build scripts, exported/PDF evidence and binary-string scans only. The designer iProperty **field names** (Author/Designer/Engineer) were not read via the Inventor API - only the presence of the string "Taha Zare" in each file.
- **Concurrent edits:** closure documents were still being written while this audit ran (e.g. `BOM.csv` 19:45, `BOM.md` 19:46, `README.md` 19:49, state screenshots 19:50, `README_Exports.md` 19:51). Findings below describe the state at the 19:53 snapshot; documents edited afterwards may already differ.

## 1. Snapshot hashes (SHA-256 first 16 hex)

| Evidence file | Size (B) | sha256-16 |
|---|---:|---|
| `16_Exports/5Speed_Manual_Transmission.step` | 52,305,473 | `9de4c3df2ddd86c7` |
| `16_Exports/S5M_Drawing_Package.pdf` | 3,228,358 | `e2f0d4935cf3fd0d` |
| `16_Exports/Deliverable_Manifest.json` | 2,027 | `3d0203c771096d14` |
| `13_Simulation/interference_postfix_results.json` | 33,939 | `98b23bfd7741fec0` |
| `13_Simulation/interference_postfix_summary.json` | 10,658 | `5ad40aca91e6583f` |
| `13_Simulation/kinematic_test_results.json` | 21,731 | `fc61e0dfac07a0a4` |
| `15_Validation_Reports/closure_calcs.json` | 86,711 | `f262c276cbd3aa94` |
| `15_Validation_Reports/RevB_Design_Closure_Report.md` | 37,497 | `41930c3ae4f6f358` |
| `15_Validation_Reports/Analysis_Closure_Summary.md` | 6,704 | `ecedb6fff28b97d2` |
| `15_Validation_Reports/Fastener_Stack_Check.md` | 24,766 | `3d89fe92d28bb054` |
| `00_Design_Basis/BOM.csv` | 17,651 | `83d3f54ad83e7ac7` |
| `00_Design_Basis/BOM.md` | 24,088 | `2e2aeb2803f968f2` |
| `00_Design_Basis/BOM_Reconciliation.md` | 23,464 | `7a1c5a82a5bbb42b` |
| `16_Exports/README_Exports.md` | 6,763 | `423a7751b8b55224` |
| `README.md` | 13,216 | `3fc45a5bb8c790a3` |

## 2. Closure change verification

Verdicts: PASS / FAIL / NOT CHECKED / ASSUMED / N/A. "PASS with note" means the check executed and passed; the note is either a minor documentation residue tracked in section 4 or a stated scope limit.

### 2.1 Rev A.2 CAD interference closure, kinematics, DOF, FEA, Rev B, fasteners

| ID | Check | Verdict | Evidence / finding |
|---|---|---|---|
| CV-01 | Excel spec validation + `inventor-project.json` | N/A | No Excel spec / no project json in this existing-layout project (same as QA_Report D-10). |
| CV-02 | Pre-fix interference evidence retained | PASS | `Interference_Report.md` (14,284 B) + `interference_results.json` (34,246 B, 67 tests: 37 PASS, 8 numerical <0.1, 2 review, 20 FAIL) present, unchanged. |
| CV-03 | Post-fix interference recomputed from raw JSON | PASS | 128 raw records; last record per (assembly, unordered pair) = **68 unique combos, all status OK, verdict PASS, volume 0.0000 mm3** (max abs volume 0.0). 60 superseded records include 13 non-zero: 6,740.24 (REV_IDLER x LOWER_CASING), 5,086.24 (OUTPUT_SHAFT x UPPER_COVER), 1,270.11 (FORK_R x LOWER_CASING), 477.81 and 367.89 (FORK_R x REV_OUT_GEAR), 123.72 (REAR_COVER x UPPER_COVER), 109.33 (GEAR_2 x SLEEVE_12), 0.18 x6 (forks x sleeves) - each later 0.0. |
| CV-04 | Claimed "70 unique (assembly, pair)" count | FAIL | Summary JSON has 70 rows / "unique_pairs: 70" but only **68 unique unordered combos**: pair (FORK_R, REV_IDLER) is listed twice with reversed order in State_Neutral and State_Reverse (same for `REV_IDLER, FORK_R`). Interference of a pair is symmetric; the 70/70 figure in the Addendum, Final Report addendum, manifest and README_Exports over-counts by 2. All 68 are 0.0000 mm3. |
| CV-05 | Travel 8.8 mm in scripts | FAIL | `tmt_sim.py` (lines 202-206), `tmt_make_configs.py` (22-26), `tmt_verify_configs.py` (68-69), `Select_Gear.iLogic` (33-50) all use +/-8.8 mm and expected sleeve X 268.8/251.2/118.8/101.2/361.8. **But** master `tmt_params.py` line 83 still `SYNC_TRAVEL = 9.5` (feeds RAILS travel dict, not used by geometry) and `tmt_parts_selector.py` still writes user param `Shift_Rail_Travel = 9.5 mm` + description "detent notches at 0/+/-9.5". |
| CV-06 | Gear dog-slot end-lip cut (0.3 mm) | PASS | `tmt_parts_gears.py` lines 57-59: 2nd gear zc0..zc1 = d0..d1+0.3, 1st/3rd/5th = d0-0.3..d1; 24 slots 7.5 deg. |
| CV-07 | Fork fixes (r_in 43.0, arm bottom 49, thickness 7.6, reverse yoke 27.8, 2-segment arm) | PASS | `tmt_parts_selector.py` 140-142: r_in 43.0, poly bottom 49.0, thk 7.6; 159-161: reverse pA (-74.5, 79.5), pB (-35, 96), pC (45, 100), half-width 6.5, r_out 27.8, thk 7.6; |pA - idler axis| = 29.03 mm (code requires ~29). |
| CV-08 | Lower casing S5M-171 fixes | PASS | `tmt_parts_housing.py`: D64 reliefs X 8.65..15.55 (input) and 9.25..15.55 (CS) (lines 93-94); seal bore X -30.6..-16.0, D44 through-relief -16.2..-8.45 (128-129); flange lands split (110-115); idler rib removed (116); 24 flange bolt holes generated (138-143: 8 x-values x2 + 4 y-values x2). Stale comments/description only ("16x D9", "support rib"). |
| CV-09 | Upper cover S5M-172 fixes | PASS | D74 idler pocket X 494.0..521.2 (`circ_x(494.0, 27.2, ..., 74.0)`, line 184); support pad X 522..537, Y -140..-78, Z 15..100 (181); boss D40 X 522..537 (182); pin bore D20.2 through 410..540 (183). |
| CV-10 | Rear cover S5M-174 width +/-72 | PASS | Line 231: poly_x X 522..534, Y -72..+72, Z -75..+75. |
| CV-11 | Reverse washer X = 522.3 (F) / 524.0 (R) | FAIL | Subassembly script `tmt_build_subs.py` line 152 places S5M-123 at X = 522.3 (PASS); `tmt_main_build.py` line 170 has REV_WASHER_R at 524.0 (PASS) but **line 169 still places REV_WASHER_F at X = 420.0** (and `tmt_main_build_bc.py` line 239 uses -420.0). The claimed master-constraint update (`POS_REV_WASHER_F`) exists only in the saved IAM (in-place edit, not verifiable live); a rebuild from the saved main-build script would regress the front washer. |
| CV-12 | Live CAD re-measurement (geometry/constraints) | NOT CHECKED | No Inventor/COM per audit rules. All CAD conclusions rest on JSONs + scripts + PDFs. |
| CV-13 | Kinematic re-run, 7 states | PASS | `kinematic_test_results.json`: Neutral, 1st, 2nd, 3rd, 4th, 5th, Reverse all `verdict PASS`, `health_final []`, engagement jump 0.0 for all 16 tracked occurrences; 6 gear states timestamped 18:58-19:03 with sleeve positions 268.8/251.2/118.8/101.2/361.8 (8.8 mm) and rails +/-8.8; reverse idler/rail -49.0. Neutral entry timestamp 15:03:09 (pre-closure, no sleeve positions) - see section 4 C-06. |
| CV-14 | Dedicated Neutral re-run | PASS | `work/logs/neutral_dedicated.log` 19:08:07: input +360.000, CS -222.857 (expected -222.857), output +0.000, free gears 99.574/175.940/265.991/436.025, unhealthy [] -> PASS; `neutral_test_logged.json` 19:08:49 verdict PASS. |
| CV-15 | Saved state configurations 7/7 | PASS | `state_config_verification.json` (19:39:42): each state 60 occ / 167 constraints / unhealthy [] / grounded [`LOWER_CASING`], correct active lock or reverse relations, positions 8.8 / -49, dog phase error 0.0 deg (mod 15), needle idler X 491 (neutral) / 442 (reverse), verdict PASS 7/7. `State_Config_Verification.md` updated 19:41 to 8.8 mm. |
| CV-16 | `configurations.json` engage values | PASS | 1st S12_Travel/Rail_12_Pos 8.8; 2nd -8.8; 3rd 8.8; 4th -8.8; 5th 8.8; Reverse X_Idler/Rail_R_Pos -49; `unhealthy: []` in all 7. |
| CV-17 | `Motion_Report.md` consistency | PASS | Travel +/-8.8, rail +/-8.8, reverse -49; ratios and per-state positions match the JSON; limitations section (NOT CHECKED whole-assembly interference, fine sweep, interlock, Dynamic Simulation, pin cantilever) present. Minor: line 33 contains literal `%.3f` formatting artefacts. |
| CV-18 | DOF audit | PASS | `dof_audit.json`: occurrences 60, constraints 167, unhealthy [], grounded [`LOWER_CASING`], group counts 42+5+2+5+37+37+14+8+4+12+1 = **167** (total_grouped 167), 7 suppressed, 60 occ names. Consistent with main assembly 60/167 and state configs. `DOF_Audit.md` matches (only stale "+/-9.5 mm" wording in two summary lines; evidence is constraint-based, no live solver DOF readout - see CV-12). |
| CV-19 | FEA report honesty + evidence | PASS | `FEA_Report.md`: verdict "NOT RUN / BLOCKED -> NOT CHECKED"; study `S5M_Output_Shaft_1stGear_LC1` created + 2 pin BCs only; **no loads, no torque-reaction fixed constraint, no mesh (no element/node count), no solver run, no reactions/stress/displacement results**. `work/fea/` evidence exists (working copy `FEA_Output_Shaft_1st.ipt`, 30+ screenshots, scripts, logs). Working-copy SHA-256 `09e9432d...` matches the report; delivered `S5M-103.ipt` is now `1bf98eb3...` because all IPTs were re-saved at 19:34 for designer iProperties (geometry identity not re-verifiable without Inventor). |
| CV-20 | FEA completed (study/mesh/convergence/reactions/stress) | NOT CHECKED | No solver result exists. The FEA gate remains open and is **not** counted as completed. |
| CV-21 | Rev B closure files exist and key numbers consistent | PASS | `RevB_Design_Closure_Report.md` (277 lines), `Analysis_Closure_Summary.md`, `Fastener_Stack_Check.md` (126 lines), `closure_calcs.json` (10 sections) present. Recomputed/checked: a = 4.0 x 68 / (2 cos 20 deg) = **144.7282 mm** (json 144.728177); validation of the gear routine reproduces all 7 audited Rev A pairs to 0.000 MPa (sigma-H 1128.4/1470.3/1253.7/1215.2/1227.7/2545.2/2160.6); Rev B mn 4.0 1st = **S_H 1.267 / S_F 1.883** (report 1.27/1.88, criterion 1.2/1.4 -> PASS); forward input/2nd/3rd/5th 1.561/2.657, 1.476/2.295, 1.490/2.340, 1.472/2.475 PASS; reverse cs-idler **0.780/1.196** and idler-out **0.919/1.227** -> **FAIL** (contact-limited T_cap ~222 N.m, option 3 of 11 in json); bulkhead deflections 1st output **0.0433 mm** / CS **0.0110 mm** (one bulkhead 0.1833 mm FAIL); 8-lug spline p 98.6 MPa SF **4.327**, tau max 73.9 MPa SF **4.162** (keyway 545.8 MPa SF 0.78 resolved by CAD A.1/A.2 spline); rail as-built D12 span 478 10.84 mm / 704 MPa FAIL -> D14 span 105 **0.0621 mm / 97.4 MPa** PASS. All match the summary documents. |
| CV-22 | Rev B not implemented in delivered CAD | PASS | `tmt_params.py` unchanged (mtime 12:59): `MN = 3.5`, `A_CS = 126.637 mm`, housing X -12..522; gear/part descriptions still mn 3.5; no bulkhead/paired-bearing/D55/D60 parts exist in the 59 IPT or BOM. File evidence only (no live CAD). |
| CV-23 | `Fastener_Stack_Check.md` Rev A.2 note and FAIL statuses | PASS | Top Rev A.2 note: flange bolts 28 -> **24** (S5M-409 in S5M-310 = 40, S5M-413 = 28); "F-01 findings remain valid for the 24 flange bolts ... no clamp (FAIL)". Summary table F-01..F-14 all FAIL / NOT PLACED. Note: body F-01 section and header still describe 28 bolts/positions and "change S5M-410 to 28" (see C-08). |
| CV-24 | Revision label / hardware count consistency across closure reports | FAIL | Addendum, Final Report addendum and manifest call the delivered CAD **Rev A.2**; RevB report and Analysis_Closure_Summary call it **Rev A.1** while listing Rev A.2 features (8.8 travel, washers 522.3/524.0, fork arms raised) and the Analysis summary still says "28 flange M8x30 ... need 28 x M8x40 + nuts"; Fastener header says "Rev A.1, flange 28x". |

### 2.2 BOM, documentation and deliverables

| ID | Check | Verdict | Evidence / finding |
|---|---|---|---|
| CV-25 | `BOM.csv` / `BOM.md` structure; `tmt_bom.py` state | PASS | BOM.csv 70 data rows, 11 columns (Item, PartNo, FileName, Description, Qty, Material_Spec, Category, Subassembly, Status, Placed_In, Main_Qty), Qty sum 209 (198 components), Main_Qty sum 60, 44 rows with Main_Qty>0, Placed_In never empty; status BUILT (65) / BUILT - IPT ONLY / NOT INSTALLED (5). `tmt_bom.py --strict --quiet` executed read-only: 70/70 present, exit 0. BOM.md header "BUILT / VERIFIED - 70/70 CAD files present on disk"; no "IN PROGRESS"/"PLANNED" in README or BOM.md. |
| CV-26 | Build-script occurrence counts vs docs | PASS | Counted directly in `tmt_build_subs.py` S5M-310 block (lines 199-243): 12 base + 24 flange bolts + 24 flange washers + 6 front retainer + 6 rear cover + 6 inspection + 4 lever bolts + 4 lever washers + 4 dowels + 4 rail plugs = **94 occurrences; S5M-409 = 40 (24+6+6+4); S5M-413 = 28 (24+4)**. Modules 3+3+40+9+9+9+5+36+14+94 = **222**. Matches Rev A.2 note in BOM_Reconciliation, BOM.md notes, README. |
| CV-27 | `BOM_Reconciliation.md` internally consistent for Rev A.2 | FAIL | Only header, section 1 and section 3 (S5M-310 row + breakdown bullets) were updated to 94/222/40/28/24. Still Rev A.1 values: section 4 total Module_Total **230** and rows S5M-409 "S5M-310 x44", S5M-413 "S5M-310 x32"; section 5 S5M-409 "x44", S5M-413 "x32"; section 6 "bolted with 28x S5M-409"; section 7 heading "230 occurrences", table 44/32 and "+60 / +32"; section 8 table 44/32 and "28 flange", bullet "S5M-310 contains 102 occurrences ... 44 ... 32 ... 28 flange"; section 9 "230 occurrences ... 102" and "44 vs 18, 32 vs 40". Correct Rev A.2 deltas: 222 - 170 = +52 over-instantiation; 222 - 198 = +24. |
| CV-28 | BOM row descriptions match Rev A.2 | FAIL | `BOM.csv`/`BOM.md` S5M-413 description: "actual CAD placement is 32 in S5M-310 (24 casing flange + 4 lever housing)" (self-contradictory; placed qty column = 28); S5M-410: "bolted with 28x S5M-409"; S5M-310: "16x bolt 410 + 8x bolt 409 + 6x bolt 411 with 30 washers 413" (old allocation, although Placed_In = 94 occ). |
| CV-29 | README status and stale claims | FAIL | Status header, BUILT/VERIFIED notes, links and 222/94 reconciliation are updated; **but** README line 122 still says "S5M-409 M8x30 x44 (vs 18) and S5M-413 M8 washer x32 (vs 40)"; line 76 "travel 9.5 mm"; `Drawing_Index.md` (15:56, not regenerated) D15 "travel +/-9.5"; `DOF_Audit.md` summary "+/-9.5 mm"; BOM sleeve/rail rows "travel 9.5 mm"; Final Report main body (superseded by its addendum) "+/-9.5". |
| CV-30 | `Documentation_Closure_Note.md` | FAIL | File exists and records D-01/D-02/D-04/D-05 dispositions; but section 3 says `Fastener_Stack_Check.md` "was not present on disk at closure time" (it exists, 19:30) and lists D-08 (`Select_Gear.txt` vs `.iLogic`) as open - `Motion_Report.md` now references `Select_Gear.iLogic` correctly (D-08 closed, rule execution still untested); it also states README_Exports hashes match QA_Report §1, which is no longer the state. |
| CV-31 | `README_Exports.md` + manifest values vs disk | FAIL | README_Exports was regenerated 19:51 and its STEP (52,305,473 / `9de4c3df2ddd86c7`), merged PDF (3,228,358 / `e2f0d4935cf3fd0d`) and 6 PNG values now match disk. **But** `Deliverable_Manifest.json` (19:43) and README_Exports still record `BOM.csv` as 17,653 B / `b147bf32f665e9c4`, while the current BOM.csv (edited 19:45) is 17,651 B / `83d3f54ad83e7ac7`; manifest highlight still says 70/70 interference pairs. |
| CV-32 | Deliverable inventory | PASS | Excluding `OldVersions`/`work`: 59 project IPT (folders 01-09), 10 module IAM, 1 main IAM, 7 state IAM; 19 IDW + 19 PDF + 19 dims.json in `12_Drawings`; 1 merged PDF; 6 PNG screenshots; 1 STEP (assembly). In `work/`: 2 extra IPT (`work/smoke`, `work/fea` copy) -> 61 IPT on disk; 1 probe IDW/PDF in `work/probe_draw`. No STL and no per-part STEP (existing layout; not required for this closure). |
| CV-33 | Assembly STEP | PASS | `16_Exports/5Speed_Manual_Transmission.step`: 52,305,473 B, starts `ISO-10303-21;` (ST-Developer header), ends `END-ISO-10303-21;`, exported 19:26 after the Rev A.2 part rebuilds (19:12-19:22). Not re-imported (no Inventor). |
| CV-34 | Merged drawing package | PASS | `S5M_Drawing_Package.pdf`: 19 pages (PyMuPDF), every page 1191 x 842 pt (A3 landscape), text on every page, "Taha Zare" present on all 19 pages. |
| CV-35 | Drawings / dims manifests existence | PASS | 19 IDW + 19 PDF present, non-empty (100-327 KB PDFs), one page each; 19 `.dims.json`; 11 sheets `dims_ok: true` with 36 dims (D01 4, D03 4, D04 4, D05 2, D07 2, D14 2, D15 2, D16 4, D17 4, D18 4, D19 4) = manifest `dims_total 36 / dims_ok 36 / sheets_with_auto_dims 11`. |
| CV-36 | Drawing completeness as manufacturing drawings | FAIL | Remains as QA D-06/D-07: 8/19 sheets have no auto dimensions (`dims_ok: null`): D02, D06, D08, D09, D10, D11, D12, D13; D05 `SIDE_H` model 103.836 vs expected 104.57 still recorded `ok: true`; no section/detail/balloon views or feature-level dimensioning (per Final Report and PDF text inspection). |
| CV-37 | Screenshots | PASS | `16_Exports/Screenshots`: 6 PNG, all decode (Pillow) as 1600 x 1000 RGB: 01 (786,126; 19:26; `46cf8422...`), 02 (990,300; `debc04b3...`), 03 (925,878; `32a2f196...`), State_1st (994,089; 19:50; `5151e1d6...`), State_4th (993,301; `6fe6cb51...`), State_Reverse (993,186; `5f402000...`). No 7th/8th (count correction to 6 accepted). |
| CV-38 | Designer identity in deliverables | PASS | `work/designer_update_state.json`: 96 done = 59 IPT + 18 IAM + 19 IDW, 0 missing (paths all exist). Binary scan: "Taha Zare" found in 59/59 project IPT, 18/18 IAM, 19/19 IDW; title-block text "Taha Zare" extracted from all 19 drawing PDFs and all 19 merged-package pages (D01 and D05 text inspected in full). |
| CV-39 | Designer iProperty fields Author / Designer / Engineer | ASSUMED | `tmt_set_designer.py` writes Author (Summary Information) + Designer + Engineer (Design Tracking) and saves; the string is present in every file, but field-level values were not read back through the Inventor API. |
| CV-40 | Drawing regeneration / mtimes after Rev A.2 | PASS | 12 dims.json regenerated 19:12-19:22 (D01-D04, D08-D11, D15, D16, D18, D19); 7 unchanged since 15:xx (D05-D07, D12-D14, D17) and still valid. **All 19 IDW + PDF were rewritten 19:36-19:37** (batch designer iProperty save + PDF re-export), not only the 12 changed sheets; merged package rebuilt 19:38. |
| CV-41 | `Deliverable_Manifest.json` main files vs disk | FAIL | 8 of 9 `main_files` entries match size and sha256-16 on disk (main IAM, STEP, merged PDF, xlsx, kinematic JSON, postfix summary, Addendum, ipj); `BOM.csv` entry is stale (17,653 / `b147bf32...` vs 17,651 / `83d3f54a...`). `counts.ipt` 61 not broken down in the manifest (README_Exports explains 59 + 2 work copies). |

## 3. Independent recomputation highlights

**3.1 Post-fix interference (raw JSON re-parsed).** 128 records -> 44 keys repeated -> last record per (assembly, unordered pair): 68 unique keys (Neutral 33, 1st 3, 2nd 2, 3rd 2, 4th 2, 5th 2, Reverse 24). All 68: `status OK`, `raw_count 0`, `volume_mm3 0.0`, `verdict PASS`. Superseded positives (all later 0.0): see CV-03. Summary JSON rows = 70 because `FORK_R,REV_IDLER` and `REV_IDLER,FORK_R` are both listed in Neutral and Reverse. The summary file agrees with the raw recomputation for every key (no value mismatch); only the unique-pair count label is wrong (68, not 70). The 12 pre-fix failing pair-structures in `Interference_Report.md` are all represented among the tested pairs.

**3.2 Kinematic ratios (teeth from `tmt_params.py`: input z26, CS z42 and z21/z30/z37/z45/z20, output z47/z38/z31/z23/z45, idler z18).** Independent formula vs measured output delta for 360 deg input:

| State | Formula (|i| = w_in/w_out) | Theoretical | Output delta [deg] | Measured | Error | Verdict |
|---|---|---:|---:|---:|---:|---|
| Neutral | output decoupled | - | 0.0 | - | - | PASS |
| 1st | (42/26)(47/21) | 3.615385 | 99.5745 | 3.615383 | -3e-5 % | PASS |
| 2nd | (42/26)(38/30) | 2.046154 | 175.9398 | 2.046154 | +3e-5 % | PASS |
| 3rd | (42/26)(31/37) | 1.353430 | 265.9908 | 1.353430 | -6e-6 % | PASS |
| 4th | direct lock 1:1 | 1.000000 | 360.0000 | 1.000000 | 0 | PASS |
| 5th | (42/26)(23/45) | 0.825641 | 436.0248 | 0.825641 | +1e-5 % | PASS |
| Reverse | -(26/42)(20/45) (in/out magnitude 3.6346) | 3.634615 | -99.0476 | 3.634616 | ~0 | PASS |

CS delta -222.8571 deg = -(26/42) x 360 in every state. Neutral dedicated log: output 0.000, CS -222.857 (expected -222.857), pass.

**3.3 DOF / constraints.** 167 = 42 stationary 3-flush locks + 5 gear meshes + 2 reverse meshes (suppressed except Reverse) + 5 selectable locks + 37 axis mates + 37 axial positions + 14 1:1 rotation couplings + 8 rail guides + 4 rail positions + 12 fork ties + 1 drive angle. 7 suppressed constraints; 0 unhealthy; only LOWER_CASING grounded; every one of the 7 saved state configs independently recorded 60/167/0.

**3.4 Rev B closure numbers.** See CV-21: all quoted figures (mn 4.0, a 144.728, 1st S_H/S_F 1.27/1.88, reverse FAIL, 0.043/0.011 mm, spline SF 4.16-4.33, rail D14 0.062 mm PASS) are present in `closure_calcs.json` and internally consistent; a was recomputed analytically. Rev B is a proposal only (CV-22).

**3.5 Build-script placement count.** S5M-310 = 94 (40 x S5M-409, 28 x S5M-413, 24 flange bolt positions); module total 222; design BOM 198 components, main IAM 60 occurrences / 44 part numbers, 138 pieces not in main, 28 pieces / 5 part numbers (S5M-410 x16, 412 x4, 414 x4, 418 x2, 419 x2) not placed anywhere - consistent with the reconciled numbers.

## 4. New / residual discrepancies found in this closure audit

| ID | Severity | Finding (all file-based; snapshot 19:53) |
|---|---|---|
| C-01 | Medium (doc) | `BOM_Reconciliation.md` partially updated: sections 4-9 still carry Rev A.1 numbers (230 module occurrences, S5M-310 102, S5M-409 44, S5M-413 32, 28 flange, +60/+32) that contradict its own Rev A.2 note, section 1 and section 3 (94/222/40/28/24; +52 / +24). |
| C-02 | Minor (doc) | BOM.csv/BOM.md row descriptions stale for S5M-413 ("32 ... 24 flange + 4 lever"), S5M-410 ("28x S5M-409"), S5M-310 ("16x bolt 410 + 8x bolt 409 + 6x bolt 411 with 30 washers 413"). |
| C-03 | Minor (doc) | README line 122 hardware counts x44/x32; README line 76 and BOM sleeve/rail rows "travel 9.5 mm"; Drawing_Index.md (15:56) D15 "travel +/-9.5"; DOF_Audit.md two "+/-9.5" summary lines; Final Report main body "+/-9.5" (superseded by its addendum). |
| C-04 | Minor (doc) | Closure note stale caveats: Fastener_Stack_Check "not present on disk", D-08 Select_Gear.txt "open" (Motion_Report now cites Select_Gear.iLogic), "README_Exports hashes match QA_Report". |
| C-05 | Minor (evidence) | `Deliverable_Manifest.json` (19:43) and README_Exports BOM.csv hash/size stale after BOM.csv edit at 19:45. |
| C-06 | Minor (evidence) | `kinematic_test_results.json` Neutral record is still the 15:03:09 pre-closure run (no sleeve positions); post-fix neutral evidence is only in `neutral_test_logged.json` + `work/logs/neutral_dedicated.log` (19:08). |
| C-07 | Medium (evidence) | Post-fix interference unique pair count is 68 (unordered assembly+pair), not 70 as stated in summary JSON, Addendum, Final Report addendum, manifest and README_Exports (2 ordered duplicates of FORK_R / REV_IDLER in Neutral and Reverse). No effect on the PASS result (all 0.0000 mm3). |
| C-08 | Medium (reproducibility) | `tmt_main_build.py` line 169 still places `REV_WASHER_F` at X = 420.0 (R = 524.0 correct) and `tmt_main_build_bc.py` at -420.0; only `tmt_build_subs.py` (S5M-307) has 522.3. The claimed master-constraint move to 522.3 is not reproducible from the saved main-build scripts (in-place IAM edit; not live-verifiable). |
| C-09 | Minor (reproducibility) | `tmt_params.py` `SYNC_TRAVEL = 9.5` not updated to 8.8; `tmt_parts_selector.py` user param/description still 9.5 (rail notches at +/-9.5 do not exist in geometry and are inconsistent with 8.8 travel - detent engagement at full travel is not modelled/verified); `tmt_build_subs.py` comment "16x" and `tmt_parts_housing.py` descriptions "16x D9 / idler support rib" stale. |
| C-10 | Minor (doc) | Revision labels inconsistent: Rev A.1 vs Rev A.2 (RevB report, Analysis summary, Fastener header); Analysis_Closure_Summary and Fastener body still use 28 flange bolts / M8x40 x28; see also CV-24/CV-23. |
| C-11 | Info (limitation) | FEA working-copy SHA equals the report value (`09e9432d...`) but the delivered S5M-103.ipt hash changed after the 19:34 designer re-save (`1bf98eb3...`); geometric identity of the FEA copy with the delivered part cannot be re-checked without Inventor. |
| C-12 | Info | Final Report main body still quotes "70 unique ... tests" and 9.5 mm; the appended addendum supersedes the corresponding items but repeats the 70 count. |

## 5. Remaining FAIL / NOT CHECKED / ASSUMED register (updated from QA_Report.md)

| ID | Item | Verdict | Basis at snapshot |
|---|---|---|---|
| O-01 | 1st gear and reverse gear train strength at 525 N.m on delivered Rev A.2 (gear geometry unchanged by Rev A.2) | FAIL | `Stress_Report.md` unchanged (13:50): 1st S_H 0.97 / S_F 0.89 ME; reverse CS-idler 0.56/0.52, idler-out 0.66/0.53; `closure_calcs.json` Rev A confirms 1.07/1.33 and 0.62/0.78, 0.73/0.80 under 1.2/1.4. Rev B proposal closes forward gears but reverse remains FAIL. |
| O-02 | Shaft deflection at 1st gear | FAIL | S-27 output 1.596 mm (exact 1.080 simply supported / 1.284 CAD profile) and CS 0.45 mm (exact 0.294/0.499) vs 0.10 mm limit; Rev A geometry unchanged. |
| O-03 | Rev B implemented in CAD (mn 4.0, a 144.728, D55/D60 shafts, bulkheads, paired bearings, rail supports, fastener fixes) | NOT CHECKED | Not implemented - proposal only (CV-22). |
| O-04 | Whole-assembly single-call interference on all 60 occurrences | NOT CHECKED | Deliberately not re-attempted (crash hazard); not covered by the 68 targeted pairs. |
| O-05 | Exhaustive all-pairs interference matrix; CS x G5 0.148 mm3 not re-measured; module hardware/bores/bearing envelopes/gasket not tested | NOT CHECKED | Stated in Interference Addendum section 4; raw JSON contains no CS x G5 record. |
| O-06 | Inventor Stress Analysis FEA (mesh, convergence, reactions, stress, displacement) | NOT CHECKED | Study + 2 pins only; solver never started (CV-19/CV-20). |
| O-07 | Fastener stack / thread engagement | FAIL | 24 flange M8x30 through D9 clearance holes in both halves, no nuts/taps, 3.6-3.9 mm protrusion (0 clamp; needs M8x40 + nuts, 24 off); front retainer 6 holes/taps absent in housing; rear cover 0/6 aligned (30 deg phase); inspection cover 10 mm wall / D9 not tapped; lever housing 82 mm short, washer inside head, 2 mm gap; drain 12 mm = 0.67 d; level/fill/breather 0 engagement as placed; dowels 4 mm proud, no lower holes; output flange has no axial retention; BOM grade 10.9 vs modelled 8.8; S5M-410/412/414/418/419 not placed. |
| O-08 | 5 IPT-only part numbers not installed (S5M-410 x16, 412 x4, 414 x4, 418 x2, 419 x2 = 28 pieces) | FAIL | Documented in BOM reconciliation and README; CAD unchanged (not placed). |
| O-09 | Main IAM is a flat 60-occurrence kinematic master; 138 design pieces not in main; 10 module IAMs not nested; hardware placement differs from design BOM | FAIL | Documented (BOM_Reconciliation), CAD content unchanged. |
| O-10 | Drawings not production-ready (no section/detail/balloon views; 8/19 sheets no auto dims; D05 SIDE_H mismatch; not every feature dimensioned) | FAIL | CV-36; QA D-06/D-07 unchanged. |
| O-11 | Reverse idler pin cantilever deflection with new upper-cover rear pad (70 mm arm; rib removed in Rev A.2) | NOT CHECKED | Declared NOT RE-VERIFIED in Motion Report and Interference Addendum. |
| O-12 | Force-based Dynamic Simulation | NOT CHECKED | Not run (no DS joints/forces). |
| O-13 | Physical interlock / reverse lockout motion and shift-lever linkage motion | NOT CHECKED | Parts/gate modelled; rails parameter-driven; not solver-coupled. |
| O-14 | Fine-step 360 deg 3D mesh sweep in assembly | NOT CHECKED | 3 poses/rev x 360 deg; 2D mesh check only. |
| O-15 | Synchronizer cone friction / shift dynamics | NOT CHECKED | Blocking rings rotate with hub in CAD; hand calc only. |
| O-16 | Fatigue / load spectrum; housing structural strength/stiffness and bulkhead flexibility; thermal/lubrication; catalogue C/C0 verification | NOT CHECKED | Declared in Stress/RevB reports. |
| O-17 | iLogic rule `Select_Gear.iLogic` execution | NOT CHECKED | File updated to 8.8 (reference corrected in Motion Report) but never executed/tested. |
| O-18 | Material allowables and duty assumptions (18CrNiMo7-6 ME 1650/500, MQ 1500/430; 42CrMo4 Re 750; bearing C/C0 and duty mix; bolt grade) | ASSUMED | No material certificates/catalogue verification; flagged ASSUMED in RevB report. |
| O-19 | Simplified envelopes for standard parts (bearings, seals, threads, springs, gear tooth geometry) | ASSUMED | Labelled in BOM/parts; functional interface dimensions only. |
| O-20 | Rail detent positions (+/-9.5 in param/descriptions) vs 8.8 mm travel; detent notches not modelled in rail geometry | ASSUMED | C-09; not solver-coupled. |

## 6. Check counts (this report) and final closure verdict

Tally of the verification tables (section 2.1: 24 rows, section 2.2: 17 rows, section 5: 20 rows): **61 checks - PASS 26, FAIL 17, NOT CHECKED 13, ASSUMED 4, N/A 1.** PASS counts only checks executed and observed in this snapshot; no PASS is recorded for live CAD geometry, FEA or engagement.

### (a) CAD / kinematic deliverable - PASS WITH CONDITIONS (improved from pre-closure "PASS with conditions")

- Rev A.2 is a real improvement: all 12 pre-fix 3D interference pair-structures were rebuilt and the targeted post-fix tests return **0.0000 mm3 for all 68 unique tested combinations** (70 listed rows due to 2 ordered duplicates); 7/7 kinematic states PASS with 8.8 mm travel (ratios recomputed to <1e-4 %); 7/7 saved configurations re-verified 60 occ / 167 constraints / 0 unhealthy / only LOWER_CASING grounded; dedicated Neutral PASS; DOF audit sums to 167 with no ungrouped constraint; assembly STEP, 19-page merged drawing package, 19 IDW/PDF/dims manifests, 6 screenshots and manifest are on disk; designer identity "Taha Zare" present in 59 IPT / 18 IAM / 19 IDW and all 19 PDFs.
- Conditions (not blocking the CAD/kinematic deliverable, but must be corrected before hand-over of the document set): C-01 (BOM_Reconciliation sections 4-9 stale), C-02/C-03 (BOM/README stale hardware counts and 9.5 text), C-04/C-05 (closure note and manifest/README_Exports BOM hash), C-07 (68 vs 70 count), C-08 (main build script washer F at 420.0 - reproducibility), C-09 (params/selector 9.5 residue), C-10 (Rev A.1/A.2 labels and 28 vs 24 in Analysis summary/Fastener body).
- Scope limits that remain NOT CHECKED for this deliverable: live CAD re-measurement (no Inventor), whole-assembly 60-occ interference, exhaustive pair matrix, CS x G5 0.148 mm3, module hardware interference, reverse pin cantilever re-check.

### (b) Design release / manufacturing - NO-GO (unchanged)

- Blocking: 1st gear and reverse gear train fail at the 525 N.m design torque on the delivered geometry (O-01); output/CS shaft deflection fails (O-02); fastener stack/engagement fails on 24 flange bolts and all other joints (O-07); FEA not run (O-06); 5 part numbers / 28 pieces unplaced (O-08); main assembly incomplete vs BOM (O-09); drawings not production-ready (O-10); Dynamic Simulation, physical interlock/lockout motion, fine 3D sweep, fatigue, housing structural check and pin cantilever deflection not checked (O-11..O-17).
- Rev B (mn 4.0, a 144.728 mm, D55/D60 shafts with two bulkheads, paired bearings, rail supports, fastener corrections) is an internally consistent **proposal only**; even if implemented it still fails the reverse train (S_H 0.78 / 0.92) and requires an architectural reverse-train change. Rev B must be implemented in CAD, FEA + fatigue performed and fastener/drawing findings closed before any release decision.

*End of QA closure report (independent, read-only, no Autodesk Inventor session used).*
