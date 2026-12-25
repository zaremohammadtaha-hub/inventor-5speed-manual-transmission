# S5M 5-Speed Manual Transmission - Exports Manifest (`16_Exports/`)

- **Generated:** 2026-12-23 22:28 (Rev A.3 closure incl. post-QA corrections; files read directly from disk, no Inventor session used for this manifest)
- **Project:** `<WORKSPACE>\5Speed_Manual_Transmission`
- **Hashes:** SHA-256 (first 16 hex chars shown here) and sizes measured after the last export/drawing/identity pass.

## 1. Export files

| File | Type | Size (bytes) | SHA-256 (16) | Notes |
|---|---|---:|---|---|
| `5Speed_Manual_Transmission.step` | STEP AP (ISO-10303-21) | 52,305,473 (52.31 MB) | `9de4c3df2ddd86c7` | Header `ISO-10303-21;
`; **Rev A.2 re-export** (not re-exported after the local Rev A.3 changes; assembly differs only by small housing/fastener additions). Not re-imported in CAD. |
| `S5M_Drawing_Package.pdf` | PDF | 3,264,533 (3.26 MB) | `08bb963c45a83706` | **19 pages** (S5M-D01...D19) merged from the 19 re-exported per-sheet PDFs (22:24-22:26); A3 landscape: all; text on 19 pages; title block 'Taha Zare' found on 19 pages. |
| `Deliverable_Manifest.json` | JSON | 5,962 | `59d3c610de63a6db` | Final Rev A.3 manifest: counts, main file hashes, drawings summary, validation highlights, iProperty read-back summary. |

## 2. Screenshots (`16_Exports/Screenshots/`)

Six PNG screenshots; all 1600 x 1000 px RGB (Pillow check). Views 01-03 regenerated in the Rev A.3 pass from the updated main assembly; State_1st / State_4th / State_Reverse are from the saved Rev A.2 state configurations (8.8 mm travel) and were not re-rendered in Rev A.3.

| # | File | Size (bytes) | Dimensions | SHA-256 (16) | Content |
|---:|---|---:|---|---|---|
| 1 | `01_Transmission_Assembled_Iso.png` | 790,258 | 1600 x 1000 | `ed8be60bcdf1c127` | Assembled transmission, isometric exterior (Rev A.3) |
| 2 | `02_Transmission_Internal_Iso.png` | 994,440 | 1600 x 1000 | `ce507120604f7829` | Internal gear train, isometric view 1 (Rev A.3) |
| 3 | `03_Transmission_Internal_Iso2.png` | 934,046 | 1600 x 1000 | `888ae4b8084f3ce3` | Internal gear train, isometric view 2 (Rev A.3) |
| 4 | `State_1st_Internal.png` | 994,089 | 1600 x 1000 | `5151e1d6a9f7d2ac` | 1st gear state, internal view (Rev A.2 config) |
| 5 | `State_4th_Internal.png` | 993,301 | 1600 x 1000 | `6fe6cb5169a6643b` | 4th (direct) gear state, internal view (Rev A.2 config) |
| 6 | `State_Reverse_Internal.png` | 993,186 | 1600 x 1000 | `5f402000f69b049d` | Reverse state, internal view, idler shifted (Rev A.2 config) |

**Count:** 6 valid PNGs (3 general + 3 state views); no 7th/8th screenshot exists.

## 3. `Deliverable_Manifest.json` (final Rev A.3)

- Counts: `{"ipt": 60, "iam": 18, "idw": 19, "draw_pdf": 19, "screenshots": 6, "state_configs": 7, "bom_rows": 71}` (project files only; work/ copies excluded).
- Drawings summary: `{"manifests": 19, "dims_total": 36, "dims_ok": 36, "sheets_with_auto_dims": 11, "regenerated_revA3": ["D01", "D02", "D03", "D04", "D17", "D18", "D19"], "unchanged_revA3": ["D05", "D06", "D07", "D08", "D09", "D10", "D11", "D12", "D13", "D14", "D15", "D16"]}`.
- Validation highlights: `{"kinematic_states_pass_revA2": 7, "state_configs_verified_pass": 7, "kinematic_rerun_revA3": "not re-driven (local material changes only)", "dof_constraints_grouped": 167, "interference_revA2_main": "68 unique pairs (70 rows) PASS 0.0 mm3", "interference_revA3_S5M310": "193/193 PASS 0.0 mm3 (batch re-run 22:14 on final geometry)", "interference_revA3_S5M308": "80/80 PASS 0.0 mm3", "interference_revA3_main_pin_washer": "36/36 PASS 0.0 mm3", "targeted_pair_test_rows": 379, "targeted_distinct_pair_tests_pass": 362, "targeted_pair_tests_note": "379 rows; 362 distinct (assembly, unordered pair) tests (15 main-state pairs repeat Rev A.2 pairs; Rev A.2 rows include 2 ordered duplicates); all 0.0000 mm3", "iproperty_live_readback": "97/97 docs (60 IPT, 18 IAM, 19 IDW) Author=Designer=Engineer=Taha Zare, 0 bad (IDW re-check 19/19 at 22:26)", "ilogic": "semantic COM replication 7/7 PASS; native iLogic engine execution NOT tested", "bom": "71 rows / 60 component partnos / 202 pieces; S5M-420 added (4x), S5M-411 M8x25 (6x), S5M-409 36x, S5M-410 superseded", "drawings": "19 IDW/PDF; D01-D04, D17-D19 regenerated Rev A.3; D03/D04 have verified auto dims; 36 dims ok on 11 sheets; 8 sheets no auto dims", "FEA": "NOT RUN / BLOCKED", "dynamic_simulation": "NOT RUN", "design_release": "NO-GO (strength @525 N.m, shaft deflection, reverse pin cantilever FAIL; FEA not run)"}`.
- iProperty read-back: `{"IPT": {"total": 60, "ok": 60}, "IAM": {"total": 18, "ok": 18}, "IDW": {"total": 19, "ok": 19}}`; IDW re-check `{"timestamp": "2026-12-23 22:26:55", "idw_total": 19, "idw_ok": 19, "bad": []}`.
- Main file records (size / SHA-256 prefix):
  - `11_Main_Assembly/5Speed_Manual_Transmission.iam`: 4,375,552 B, `d1883f18ab70a6a0`
  - `16_Exports/5Speed_Manual_Transmission.step`: 52,305,473 B, `9de4c3df2ddd86c7`
  - `16_Exports/S5M_Drawing_Package.pdf`: 3,264,533 B, `08bb963c45a83706`
  - `00_Design_Basis/Engineering_Calculations.xlsx`: 33,421 B, `158d74fa8c9c2aa0`
  - `00_Design_Basis/BOM.csv`: 20,285 B, `293d167d6d695386`
  - `00_Design_Basis/BOM.md`: 27,293 B, `b88f76a08e8741b4`
  - `00_Design_Basis/BOM_Reconciliation.md`: 24,745 B, `f9424229d37be46d`
  - `13_Simulation/kinematic_test_results.json`: 21,731 B, `fc61e0dfac07a0a4`
  - `13_Simulation/interference_postfix_summary.json`: 10,978 B, `794d1a5d234f3772`
  - `13_Simulation/interference_revA3_results.json`: 81,991 B, `37b15d0d52ddd697`
  - `13_Simulation/interference_revA3_main_results.json`: 8,669 B, `24678e660cf7c841`
  - `13_Simulation/ilogic_semantic_test.json`: 3,210 B, `37084dd1a2adc456`
  - `13_Simulation/state_config_verification.json`: 7,074 B, `06117358c16836ae`
  - `13_Simulation/dof_audit.json`: 6,133 B, `8b88b768d228d1e8`
  - `13_Simulation/neutral_test_logged.json`: 1,088 B, `f36b9ea332dff2b1`
  - `15_Validation_Reports/RevA3_CAD_Closure_Report.md`: 16,639 B, `a8d0e4581459001e`
  - `15_Validation_Reports/RevA3_Analysis_Closure.md`: 39,913 B, `583d244b9bf5b0e7`
  - `15_Validation_Reports/QA_RevA3_Report.md`: 34,011 B, `46deb13fd32ac63d`
  - `15_Validation_Reports/QA_Closure_Report.md`: 33,054 B, `364c777a352d8f38`
  - `15_Validation_Reports/Final_Engineering_Report.md`: 37,828 B, `016a607e19c1dc1b`
  - `15_Validation_Reports/Fastener_Stack_Check.md`: 28,110 B, `75ad82589c29b684`
  - `15_Validation_Reports/RevB_Design_Closure_Report.md`: 37,978 B, `c0a6aa1b860ae721`
  - `15_Validation_Reports/FEA_Report.md`: 19,194 B, `14e643b4d3623d61`
  - `15_Validation_Reports/Documentation_Closure_Note.md`: 13,249 B, `c93fc7a6b3a12cc0`
  - `README.md`: 13,399 B, `6d8c8f12dd0eb950`
  - `work/iproperty_readback.json`: 22,952 B, `8abe3a0d9d23623e`
  - `work/designer_update_state.json`: 11,296 B, `da165e5cfe372b87`
  - `work/hardware/hardware_manifest.json`: 73,611 B, `594ebdaf5216cd29`
  - `work/hardware/hardware_notes.md`: 8,870 B, `332c816495ba580a`
  - `5Speed_Manual_Transmission.ipj`: 10,032 B, `7f3cf57aac4cea9d`

## 4. Related deliverables outside `16_Exports/`

- CAD: 60 component `.ipt` in `01_Input_Shaft` ... `09_Housing` (59 + new S5M-420; S5M-411 redefined M8x25), 10 module `.iam` in `10_Subassemblies/` (222 occurrences; S5M-310 = 94, S5M-308 = 36), main `.iam` in `11_Main_Assembly/` (60 occ / 167 constraints), 7 state `.iam` in `13_Simulation/Configurations/`.
- Drawings: 19 `.idw` + 19 `.pdf` + 19 `.dims.json` in `12_Drawings/`, index in `12_Drawings/Drawing_Index.md`. Rev A.3 regenerated D03, D04, D17, D18, D19 then D01-D04 again after post-QA text corrections (22:16-22:22); D05-D16 unchanged; all PDFs re-exported 22:24-22:26 after designer iProperties update (Author/Designer/Engineer = Taha Zare on 60 IPT, 18 IAM, 19 IDW; live read-back `work/iproperty_readback.json` 97/97 OK at 21:51, IDW re-check 19/19 at 22:26).
- Reports in `15_Validation_Reports/`: `RevA3_CAD_Closure_Report.md` (incl. post-QA corrections), `RevA3_Analysis_Closure.md` (with post-snapshot reconciliation note), `QA_RevA3_Report.md` (independent Rev A.3 audit, snapshot), `QA_Closure_Report.md` (Rev A.2 snapshot), `QA_Report.md` (pre-closure), `Final_Engineering_Report.md` (+ Rev A.3 addendum), `Interference_Report.md` + `Interference_Report_Addendum.md`, `Fastener_Stack_Check.md` (+ Rev A.3 closure section), `FEA_Report.md`, `RevB_Design_Closure_Report.md`, `Analysis_Closure_Summary.md`, `State_Config_Verification.md`, `DOF_Audit.md`, `Documentation_Closure_Note.md`, `Motion_Report.md`, `Stress_Report.md`, `Torque_Report.md`, `closure_calcs.json`, `Calculation_Data.json`.
- BOM: `00_Design_Basis/BOM.csv` (71 rows, 11 cols), `BOM.md` (regenerated), `BOM_Reconciliation.md` (Rev A.2 + Rev A.3 top note).
- Simulation data in `13_Simulation/`: `kinematic_test_results.json` (Rev A.2 re-run, 7 states PASS; Neutral entry is the 15:03 pre-closure PASS record), `neutral_test_logged.json`, `configurations.json`, `Configurations/State_*.iam`, `state_config_verification.json`, `dof_audit.json`, `interference_results.json` (pre-fix), `interference_postfix_results.json` + `interference_postfix_summary.json` (Rev A.2: 70 rows = 68 unique pairs PASS), `interference_revA3_results.json` (Rev A.3: S5M-310 193 PASS batch re-run 22:14 on final geometry; S5M-308 80 PASS), `interference_revA3_main_results.json` (36 PASS), `ilogic_semantic_test.json` (7/7 PASS semantic, native iLogic NOT tested).
- Dashboard: `08_Reports/progress.json` + `progress.html` (regenerated at Rev A.3 post-QA closure).
- Known open items: design release **NO-GO** at 525 N.m; reverse idler pin cantilever **FAIL** (SF 0.63, 0.513 mm, ceiling ~102 N.m; front-support redesign not implemented; no dedicated axial retention feature); reverse train **no package-feasible PASS** on existing axes; Inventor FEA **NOT RUN/BLOCKED**; Dynamic Simulation **NOT RUN**; snap rings S5M-418/419 and output flange bolts S5M-412/414 **not placed**; S5M-410 superseded; drawings not production-ready (8/19 without auto dims, no section/detail/balloons); whole-assembly single-call interference and exhaustive all-pairs **NOT CHECKED**; iLogic native engine **NOT TESTED**; physical interlock/lockout motion **NOT TESTED**; material allowables **ASSUMED**; hardware manifest full re-verify **NOT DONE**; STEP and state screenshots remain Rev A.2.


## Rev A.4 update (functional selector, 2026-12-24)

- `13_Simulation/Selector_Rig/Selector_Rig.iam` + `selector_motion_results.json`: 12 poses, 840 interference checks, 0 unintended failures (5 finger/lug contact-face micro-contacts <=1.52 mm3; reverse lockout blocked 508.16 mm3 protruded vs 0.0 mm3 retracted 15.5 mm).
- `15_Validation_Reports/RevA4_Selector_Functional_Report.md`: selector redesign details, kinematics, rig evidence, remaining reverse-relay limitation.
- `13_Simulation/kinematic_test_results.json`: all 7 states re-run PASS after Rev A.4 (Neutral PASS; ratios unchanged); `state_config_verification.json` 7/7 PASS; `interference_revA3_results.json` S5M-310 193/193 and S5M-308 80/80 PASS after rebuild; `interference_revA4_main_selector.json` 16/16 PASS.
- Not regenerated for Rev A.4: drawings D04/D16/D17/D18/D01/D02, STEP export, screenshots (remain Rev A.3/A.2 visuals). Manifest regenerated at end of Rev A.4.

## Selector positions demo video (2026-12-24)

- `16_Exports/Selector_Positions_RevA4.mp4` ? 1280 x 800, 24 fps, 454 frames (18.9 s), H.264 (~0.88 MB): title card + selector rig sequence (neutral, lane selection 1/2, 3/4, 5; 1st-5th gear engagements with rail/fork +/-8.8 mm; reverse gate blocked by lockout plunger, plunger retract 15.5 mm, reverse gate selected, reverse relay input -12.2 mm, return to neutral). Captions in English. The blocked pose is shown stopped at plunger contact (finger ytip +38 mm) for visual clarity; the rig JSON test uses the full +45 mm blocked pose (508.16 mm3 interference).
- `16_Exports/Selector_Positions_RevA4_poster.png` ? poster frame (reverse gate blocked).
- Generator scripts: `14_Automation/Validation_Scripts/tmt_selector_video_render.py` (Inventor frame render) and `tmt_selector_video_encode.py` (captions + ffmpeg encode).
- Raw frames and temporary check images were removed after encoding.


## Far-view gear train demo video (2026-12-24)

- `16_Exports/Transmission_FarView_Gears_RevA4.mp4` ? 1280 x 800, 24 fps, 800 frames (33.3 s), H.264 (~8.4 MB): far-view cutaway of the lower casing showing the helical gear train, shafts, synchronizer hubs/sleeves, output flange, rails/forks, H-gate plate and selector lever. Sequence: title (2.25 s), neutral (3.0 s), gears 1st-5th with **3.25 s hold each** (input rotates 390 deg per gear hold; gear train rotates at the kinematic ratios; sleeves/rails shift +/-8.8 mm; lever moves through the H-gate), reverse (3.25 s hold, idler and rail/fork R shifted -49 mm, output opposite rotation), return to neutral and end caption. Captions in English.
- `16_Exports/Transmission_FarView_Gears_RevA4_poster.png` ? poster frame (1st gear hold).
- `13_Simulation/Selector_Rig/Selector_Demo_Full.iam` ? pose-driven demo assembly (46 occurrences: lower casing + gear train + selector parts; no assembly constraints; transforms are set by the script; not saved during rendering).
- Generator scripts: `14_Automation/Validation_Scripts/tmt_selector_farview_render.py`, `tmt_selector_farview_resume.py` (resume support; raw frames and temporary check images removed after encoding) and `tmt_selector_farview_encode.py` (titles/captions + ffmpeg encode).
- Notes: gear angles in the demo are computed from the Rev A.4 kinematic ratios (INPUT 1 rev -> CS -26/42 rev; output 1/ratio; free gears input/ratio); the reverse 4:1 relay lever is NOT modelled (lever uses the 12.2 mm relay input stroke; rail R/idler are shifted -49 mm in the reverse hold to show the gear train); interlock-pin motion is not shown.
