# Independent QA Report — S5M 5-Speed Manual Transmission

- **Date:** 2026-12-23
- **Project root:** `<WORKSPACE>\5Speed_Manual_Transmission`
- **Auditor:** independent QA agent (read-only audit; no CAD, script, data or Excel file was modified; this report is the only file written).
- **Method:** file/JSON/CSV/log inspection, PDF text/layout extraction (PyMuPDF), PNG validation (Pillow), XLSX inspection (openpyxl), and **independent Python recomputation** of gear ratios, speed deltas and configuration angles from the tooth counts in `14_Automation\Build_Scripts\tmt_params.py`.
- **Limitation:** per audit brief **no Autodesk Inventor/COM session was started or attached**; native `.ipt/.iam/.idw` files were not re-opened or re-measured in CAD. All CAD evidence below is the recorded evidence on disk (build-result JSONs, simulation JSON/logs, reports, PDFs). Items that require a live Inventor session are explicitly marked **NOT CHECKED**.

---

## 1. Spec validation, project setup and hashes

| Item | Result |
|---|---|
| `.opencode\inventor-project.json` | **Not present** (project uses a custom layout documented in `README.md`). |
| Input Excel design spec (`spec_tool validate <xlsx>`) | **NOT APPLICABLE** — no input Excel design specification exists. `00_Design_Basis\Engineering_Calculations.xlsx` (8 sheets: `Inputs_Ratios`, `Gear_Geometry`, `Gear_Strength_ISO6336`, `Shafts`, `Bearings`, `Synchronizer_Dogs`, `Selector_Bolts_Connections`, `Summary`) is an **analysis output** and was reviewed as a document. Design basis reviewed instead: `Design_Specification.md`, `tmt_params.py`, `Gear_Ratio_Calculations.csv`, `Parameter_Register.csv` (67 rows), `Assumption_Register.csv` (29 rows: A-01…A-28 incl. A-11b). |
| Project structure | Custom numbered layout `00_Design_Basis`, `01_Input_Shaft … 09_Housing`, `10_Subassemblies`, `11_Main_Assembly`, `12_Drawings`, `13_Simulation`, `14_Automation`, `15_Validation_Reports`, `16_Exports`, `work` — differs from the standard `01_Design…08_Reports` template but **matches the README directory map** and the brief's expectations. Folder name `5Speed_Manual_Transmission` (README project code `S5M`). |
| File naming | All **228** files (excluding `OldVersions`, `__pycache__`) have ASCII names without spaces. Part-number scheme consistent: `S5M-1xx` manufactured, `S5M-3xx` subassemblies, `S5M-4xx` purchased/hardware, `S5M-000` main assembly. |

**SHA-256 of key artefacts (recorded at audit time):**

| File | Bytes | SHA-256 |
|---|---:|---|
| `00_Design_Basis\BOM.csv` | 14,959 | `754500f97d13728baa22f1518edfad88ee1311b36560c9192984dbbde4ca9fc7` |
| `00_Design_Basis\Engineering_Calculations.xlsx` | 33,421 | `158d74fa8c9c2aa06ae567501731562ae51ca53de34ccd8e387dce7fcb56527b` |
| `11_Main_Assembly\5Speed_Manual_Transmission.iam` | 3,950,080 | `a933cdcb252faa22ba9f32bf6e5881780f52c99c19e6f99e822e3f0131774e25` |
| `13_Simulation\kinematic_test_results.json` | 21,887 | `17f4745db9df0eaa0f6e97344c66a8cd6290ba55dd1ce5b82c03d71bace23a08` |
| `13_Simulation\configurations.json` | 4,009 | `7c3276364f9c566535f83fa10b6e2b1c33f3be076ff1ee288cf9356655dcc8e0` |
| `16_Exports\5Speed_Manual_Transmission.step` | 47,641,761 | `cc563bd0014c864ad6b52563fbc799cfb4e85a5a3c7bc022f9e51977cd2b9a4a` |
| `16_Exports\S5M_Drawing_Package.pdf` | 3,182,389 | `39fa950a979361e0debcf1d643b72960aea125f42b760bf1a6d7ae389f973032` |

---

## 2. Deliverable inventory (on disk, excluding `OldVersions`)

| Deliverable | Expected | Found | Evidence / notes |
|---|---|
| BOM rows | 70 items (59 components + 10 subassemblies + main) | **70** (59 / 10 / 1) | 198 + 10 + 1 = **209 pcs** (`BOM.csv`, `BOM.md`). All 70 rows `Status = BUILT`. |
| Component `.ipt` | 59 | **59** (plus 1 smoke-test part `work\smoke\S5M_000_Smoke_Test.ipt`) | All 70 BOM CAD files exist and are non-empty (IPT 202 KB – 9.55 MB; subassembly IAM 365 KB – 1.97 MB; main IAM 3.95 MB). |
| Subassembly `.iam` | 10 | **10** | `10_Subassemblies\S5M-301…310`, mtime 15:15–15:16. Built after the main assembly; **not nested** in the main assembly (main is a flat master, 60 occurrences — see §5). |
| Main `.iam` | 1 | **1** | `11_Main_Assembly\5Speed_Manual_Transmission.iam`, 3,950,080 B, mtime 15:03:24. |
| State `.iam` | 7 | **7** | `13_Simulation\Configurations\State_{Neutral,1st,2nd,3rd,4th,5th,Reverse}.iam`, 3.94–3.96 MB, mtime 15:11–15:13. |
| Drawings `.idw` / `.pdf` | 19 / 19 | **19 / 19** | `12_Drawings\S5M-D01…D19`; IDW 280 KB – 1.35 MB. |
| Dimension manifests | 19 | **19** | See §6 — only 11 contain verified dimensions (`dims_ok=true`), 8 are empty/`null`. |
| Merged drawing package | 1 PDF, 19 pages | **19 pages**, 3,182,389 B | All pages 1191×842 pt (A3 landscape), text present on every page. |
| STEP export | 1 | **47,641,761 B (47.64 MB)** | Header `ISO-10303-21;` (ST-Developer). |
| Screenshots | 8 (per brief / Final Engineering Report §2) | **7** | 1600×1000 PNG, valid; `State_1st/4th/Reverse_Internal.png` + 4 views. **Discrepancy D-05.** |
| Analysis reports | present | **6 md + JSON + XLSX** | `15_Validation_Reports\Torque_Report.md`, `Stress_Report.md`, `Motion_Report.md`, `Selector_Synchronizer_Design.md`, `Final_Engineering_Report.md`, `Calculation_Data.json` (107,323 B); `Design_Specification.md`; `Assembly_and_Service_Manual.md`; 8-sheet workbook + 4 CSVs. |
| iLogic rule | 1 | **1** | `14_Automation\iLogic_Rules\Select_Gear.iLogic` (not executed/tested; `Motion_Report.md` calls it `Select_Gear.txt` — naming mismatch D-08). |

**Part build evidence:** all **59/59** component parts are covered by build-result JSONs with bodies/volume/mass/bbox/material readback: `shaft_parts_result.json` (3), `sync_parts_result.json` (5), `gear_parts_result.json` (6), `housing_parts_result.json` (7), `selector_parts_result.json` (19) = 40 entries, all `bodies = 1`, positive volume/mass; plus `work\hardware\hardware_manifest.json` (19 parts, **287/287 checks PASS**, `all_pass = true`, incl. interface dimensions e.g. bearing 7207 bore/OD/width 35/72/17, balls Ø8.8 on PCD 54 inside rings). Samples: input shaft 3.5215 kg / 455.6 cm³; 1st output gear 7.929 kg / 1025.7 cm³; lower casing 13.5478 kg / 5017.7 cm³ (bbox 582 × 377 × 193.86 mm, consistent with drawing D03). **Mass/volume values are recorded Inventor readbacks; no independent re-measurement was possible without Inventor (NOT CHECKED).** No input spec mass values exist to compare against.

---

## 3. Independent kinematic recomputation (tooth counts from `tmt_params.py`)

Input z26 → CS z42 (CS/input = 42/26 = 1.615385). Forward pairs: 1st 21/47, 2nd 30/38, 3rd 37/31, 5th 45/23; 4th = direct dog coupling; Reverse spur: CS z20 → idler z18 → output z45. One full input revolution (360°) was tested per state; 3 poses/rev.

| State | Theoretical ratio (recomputed) | Measured (CAD, JSON) | Error | Output delta / 360° in | Direction / sign | Recorded verdict | QA independent check |
|---|---:|---:|---:|---:|---|---|---|
| Neutral | 0 (output driven by nothing) | output 0.000°, CS −222.857° | — | 0.000 | free gears at −360/ratio: 99.5745 / 175.9398 / 265.9908 / 436.0248; hubs/sleeves 0 | PASS | **PASS** (numbers satisfy criteria; see traceability D-03) |
| 1st | (42/26)·(47/21) = **3.615385** | 3.61538 | < 0.0001 % | 99.5745° (= 360/3.615385) | forward | PASS | **PASS** |
| 2nd | (42/26)·(38/30) = **2.046154** | 2.04615 | < 0.0001 % | 175.9398° | forward | PASS | **PASS** |
| 3rd | (42/26)·(31/37) = **1.353430** | 1.35343 | < 0.0001 % | 265.9908° | forward | PASS | **PASS** |
| 4th | **1.000000** (direct) | 1.00000 | 0 | 360.000° | forward (1:1) | PASS | **PASS** |
| 5th | (42/26)·(23/45) = **0.825641** | 0.82564 | < 0.0001 % | 436.0248° (overdriven) | forward | PASS | **PASS** |
| Reverse | −(42/26)·(45/20) = **−3.634615** | −3.63462 | < 0.0001 % | −99.0476° | **negative (reverse)**; idler delta 247.619° = 99.0476·45/18 | PASS | **PASS** |

- In every state the recorded hub / sleeve / flange deltas equal the output delta (0 in Neutral), and the recorded `engagement_jump` is 0; `health_engaged` / `health_final` are empty lists (no unhealthy constraints).
- **`configurations.json`**: 7 states, all `unhealthy = []`, all referenced `State_*.iam` files exist and are non-empty; engage parameters `S12/S34/S5_Travel = ±9.5 mm`, `X_Idler = −49 mm`. Independent check of `angles_deg` against each state's own base pose: CS delta = Δinput·(−26/42) and each free-gear delta = Δinput/ratio within < 0.01° in all 7 states.
- **Traceability finding (D-03):** `work\logs\sim.log` contains **4 Neutral runs ending `verdict FAIL`** (elapsed 39.9 / 45.9 / 121.4 / 19.6 s; criterion returned `measured ratio None`) and **no PASS line for Neutral**; the PASS entries in the log are the 6 forward/Reverse states only. The Neutral record in `kinematic_test_results.json` (verdict PASS, elapsed 35.0 s, timestamp 15:03:09) has no matching log line; the JSON file mtime is 15:03:25, 1 s after the main IAM was saved (15:03:24). The final Neutral numbers themselves are internally consistent and satisfy the acceptance criteria, but the logged evidence of the passing run is missing.

---

## 4. Gear geometry report (`work\gear_math\gear_math_report.json`)

- Summary: **30/30 checks passed** (13 gear checks + 7 mesh checks + engine validation 8/8), `all_pass = true`, `undercut_risks = {}`, `gear_warnings = {}`; all 13 gears `ok = true`, `undercut_risk = false`.
- 7 meshes: **zero overlap** (`overlap_detected = false`, overlap area 0), minimum transverse clearance 0.0455–0.0505 mm vs expected half-backlash 0.04962 mm (helical) / 0.04532 mm (spur): input 0.04998, 1st 0.05007, 2nd 0.05035, 3rd 0.04987, 5th 0.05045, rev CS–idler 0.04610, rev idler–out 0.04549 mm. Contact ratio εα 1.40–1.54 (reverse) / 2.58–2.92 (helical per Final Report). Previews exist: 2 PNG + 1 DXF in `work\gear_math`.
- These are **analytic 2D transverse section** checks, not 3D CAD interference measurements (**NOT CHECKED** in 3D; declared in Final Engineering Report §9.6).

---

## 5. Assembly, BOM quantities, constraints, DOF, engagement, motion

| Check | Result | Evidence |
|---|---|---|
| Main assembly file | **PASS** | 3,950,080 B IAM; built by `tmt_main_build.py`; references the 59 component `.ipt`s directly. |
| Main assembly re-open, constraint health, interference (live) | **NOT CHECKED** | No Inventor session allowed. Recorded evidence: `work\logs` (`occ 60 constraints 167`), Final Report §2 line 40 (167 constraints, HealthStatus 11778/11784), all 7 kinematic runs with empty health lists and engagement jump 0. |
| **BOM quantities vs main-assembly occurrences** | **FAIL (D-04)** | Main assembly = **60 occurrences** (59 part numbers, S5M-402 ×2) vs BOM **198 component pieces** → **138 piece-instances not placed** in the main IAM: bolts S5M-409/410/411/412 (18+16+6+4), washers S5M-413/414 (40+4), dowels S5M-417 (4), snap rings S5M-418/419 (2+2), detent balls/springs S5M-143/144 (8+8), interlock pins S5M-145 (3), sync struts/springs S5M-164/165 (9+6), rail plugs S5M-178 (8). The Final Report §9.4 discloses the "flat master (all 60 occurrences directly)" and claims full breakdowns in the module IAMs (e.g. S5M-310 housing 102 occ), but BOM↔main-model occurrence consistency is not met. |
| DOF evidence (fixed 0/0, rotating 1 DOF, sliders 1 DOF) | **NOT CHECKED** | No per-occurrence DOF calculation/computation is recorded. Constraint scheme (167 constraints: axis mates, flush/position, 3-flush locks, Rotate-Rotate gear/coupling relations, one driving Angle constraint; lower casing only grounded) and the 7 successful single-input 360° drive tests are indirect evidence of the intended 1-DOF gear train + locked/1-DOF sliders, but no explicit DOF audit exists. |
| Full-assembly interference = 0 | **NOT CHECKED** | `AnalyzeInterference` crashed the session (`Motion_Report.md` §6, Final Report §7); only analytic 2D mesh/dog-phase/envelope checks exist. |
| Fastener stack / thread engagement in assembly | **NOT CHECKED** | No assembly stack/engagement check log or report exists; hardware parts were verified individually (287 checks) and bolt/washer allocations are BOM assumptions. |
| Travel / stop positions (encoded) | **PASS** (recorded) | Sleeves ±9.5 mm, idler −49 mm, rail positions encoded in `configurations.json` and verified positions in `kinematic_test_results.json` (`sleeve_positions_mm`, `REV_IDLER 0 → −49`); reverse idler axial clearance 2.0 mm to housing rear wall (tight) / 19 mm to 5th (Selector report). |
| Physical stops, interlock, reverse lockout motion | **NOT CHECKED** | Parts/gate modelled; not solver-coupled, not tested (`Motion_Report.md`, Final Report §9.5). |
| Motion / 360° sweep | **PASS with limit** | 7 states × 360° input, 3 poses/rev; fine-step continuous 3D sweep **NOT CHECKED**. |
| Dynamic Simulation (force-based) | **NOT CHECKED** | Not run (`Motion_Report.md` §6). |
| State configurations individually re-opened and re-driven | **NOT CHECKED** | Declared in Final Report §9.8; state IAMs were generated 15:11–15:13 after the kinematic tests (14:31–15:03). |

**Timeline note (traceability):** newest `.ipt` mtime 13:38:43 < main IAM 15:03:24 < state IAMs 15:11–15:13 < subassembly IAMs 15:15–15:16 — no assembly is older than a part it might reference, but subassembly IAMs and state IAMs were saved after the kinematic measurements were taken.

---

## 6. Drawings and exports

| Check | Result | Evidence |
|---|---|---|
| 19 IDW files | **PASS** | 19 files, 280–1,352 KB, `S5M-D01…D19`, names match `Drawing_Index.md` 19/19 topics. |
| 19 PDF files | **PASS** | All 1 page, 1191×842 pt (A3 landscape); extractable text 1,021–2,001 chars; each contains its part number(s) (`S5M-101`, `S5M-171`, `S5M-113`, `S5M-308`, `S5M-173/174/309` etc.) and drawing-specific content (8,866 / 11,525 / 6,428 vector curves on assembly/shaft sheets). |
| 19 `.dims.json` manifests — presence | **PASS** | 19 files; fields `drawing, views, dims, idw, pdf, dims_ok`. |
| 19 `.dims.json` — verified-dimension coverage | **FAIL (D-06)** | **11/19** have `dims_ok = true` (D01 4 dims 685/468/685/377; D03 4; D04 4; D05 2 — note `SIDE_H` 103.836 vs 104.57 expected yet marked ok; D07 2; D14 2; D15 2; D16 4; D17 4; D18 4; D19 4). **8/19 have `dims_ok = null` and zero dimension entries**: D02 (presentation), D06 Countershaft, D08–D11 gear pairs, D12 reverse gear train, D13 reverse idler. |
| Drawing completeness as manufacturing drawings | **FAIL (D-07)** | Overall-envelope dimensions only; no section/detail views, no balloons/BOM table beyond summary, no per-feature dimensions, no `.ipn` (declared in Final Report §9.7 and `Drawing_Index.md`). Sufficient as layout GA sheets, not as production drawings. |
| Merged package `S5M_Drawing_Package.pdf` | **PASS** | 19 pages, all 1191×842 pt, text on every page, 3,182,389 B. |
| STEP export | **PASS** | `ISO-10303-21;` header, 47.64 MB. Content not compared to CAD (no Inventor). |
| Screenshots | **FAIL (D-05)** | **7** valid 1600×1000 PNGs in `16_Exports\Screenshots` (4 views + State 1st/4th/Reverse), not 8 as claimed in Final Report §2 and the brief. |

---

## 7. Mandatory analysis gates

| Report / gate | Present with formulas, inputs, sources, criteria, verdicts? | Verdict / blocking items |
|---|---|---|
| `Torque_Report.md` (9,179 B) | **PASS** (document) | **CONDITIONAL PASS.** FAIL: 1st gear mesh 0.94× required at design torque; reverse train capacity 165 N·m = 0.31× of 525 N·m (fails even at 350 N·m); reverse gear key fixing p = 697 MPa vs 250 MPa (indicative, spline needed); dog clutch PASS only ≥ 6 effective lugs (FAIL at 4); split-flange gasket 9.8 MPa marginal. NOT CHECKED: T-13/T-14, fatigue. FEA not run. |
| `Stress_Report.md` (18,874 B) | **PASS** (document) | **CONDITIONAL — NOT READY FOR RELEASE** (4 blocking items): (1) 1st gear at 525 N·m — S_H 0.97, S_F 0.89 (ME) FAIL; (2) reverse gears — S_H 0.52–0.67 FAIL; (3) shaft deflection at mesh — output 1.596 mm (1st), CS 0.450 mm vs 0.10 mm limit FAIL; (4) reverse gear key fixing FAIL. Also: axial location by a single 7207 and single 30208 FAIL; rail deflection 0.34 mm FAIL if 150 mm boss span (ASSUMED); bearing life at continuous design torque low (30208 361–1,072 h; 30207 rear 96–628 h; pilot 29–36 h) while duty-cycle life PASS on an **ASSUMED** duty cycle; output shaft combined stress 491.6 MPa, SF 1.02 marginal; all other strength checks PASS (S-01, 2nd/3rd/5th gears, input/CS shafts, dogs, fork, pin, bolts). |
| `Motion_Report.md` (10,857 B) | **PASS** (document) | 7 states PASS (ratios, positions, health). NOT CHECKED: full CAD interference (tool crashed), fine-step sweep, physical interlock/lockout, shift-lever linkage, synchronizer cone friction dynamics; Dynamic Simulation NOT RUN. |
| `Selector_Synchronizer_Design.md` (9,769 B) | **PASS** (document) | Cone SF 1.22 PASS; dog clutch PASS (≥ 6 lugs); fork/pin/rail strength PASS; travel budget PASS; rail deflection FAIL at 150 mm assumed span; interlock / detent / reverse lockout / blocking-ring dynamics NOT CHECKED. |
| `Calculation_Data.json` + `Engineering_Calculations.xlsx` | **PASS** | 33 top-level keys; `overall_status` and `failed_or_critical_checks` / `not_checked` consistent with the reports; xlsx `Summary` sheet matches (same PASS/FAIL/NOT CHECKED rows; OVERALL CONDITIONAL — NOT READY FOR RELEASE). |
| **Inventor Stress Analysis FEA evidence** (study, mesh, convergence, reactions) | **FAIL / NOT RUN (A-05)** | No FEA study, mesh, convergence or reaction output exists; `Stress_Report.md` §5 and Final Report §7 honestly state FEA NOT RUN (hand ISO-6336-style + beam calculations only). **Mandatory analysis gate is therefore not satisfied → project cannot be closed as PASS.** |
| Fatigue, splines/hub-clutch, output-flange bolts, housing structural FEA, thermal, T-13/T-14 | **NOT CHECKED** | Declared in Stress/Torque reports and xlsx Summary. |

**Design verdict is consistent everywhere:** CAD/kinematic deliverable complete; **design validation CONDITIONAL — NOT READY FOR RELEASE** at 525 N·m design torque (acceptable at 350 N·m rated for most parts, except reverse). This QA audit does not override that verdict.

---

## 8. Discrepancy register (all findings)

| ID | Severity | Finding | Evidence |
|---|---|---|---|
| D-01 | Minor (doc) | `00_Design_Basis\BOM.md` header says `Status: IN PROGRESS / PLANNED` (and notes) while all 70 rows are `BUILT` and `BOM.csv` rows agree with the Markdown table. | `BOM.md` line 3 vs 70 × `BUILT` |
| D-02 | Minor (doc) | `README.md`: header says "CAD / KINEMATIC DELIVERABLE COMPLETE", but the "Operating / project status notes" section still says "**IN PROGRESS:** CAD files may be missing…" and lists deliverables as "still to come". | `README.md` lines 3 vs 120–124 |
| D-03 | **Major (traceability)** | Neutral state: 4 logged `verdict FAIL` runs in `work\logs\sim.log`, no logged PASS; JSON PASS record (15:03:09, 35.0 s) written 1 s after main IAM save and not represented in the log. Numbers in JSON satisfy criteria on independent recomputation. | `sim.log` lines 5, 32, 37, 44; JSON mtime 15:03:25 |
| D-04 | **Major (assembly completeness)** | Main assembly has 60 occurrences vs BOM 198 component pieces (138 hardware instances omitted: all bolts/washers/dowels/snap rings/detent balls & springs/interlock pins/sync struts & springs/rail plugs). Disclosed only as "flat master"; quantity mismatch with BOM not stated. | `main_A.log` 60 occurrence names; `BOM.csv` |
| D-05 | Minor | 7 screenshots on disk vs 8 claimed in Final Engineering Report §2 and the brief. | `16_Exports\Screenshots` listing |
| D-06 | **Major (drawings)** | 8/19 `.dims.json` manifests contain no dimensions (`dims_ok: null`): D02, D06, D08, D09, D10, D11, D12, D13; D05 `SIDE_H` recorded as `ok` despite 103.836 vs 104.57 expected. | dims manifests |
| D-07 | Major | Drawings are overall-envelope layouts only (no sections/details, no feature dimensions, no balloons, no `.ipn`); not production-ready. | Final Report §9.7, `Drawing_Index.md`, PDF text |
| D-08 | Minor | iLogic rule file is `Select_Gear.iLogic`; `Motion_Report.md` references `Select_Gear.txt`; rule execution never tested. | file names / Motion report line 56 |
| D-09 | Minor | `work\logs\main_D.log` shows earlier build warnings (`DRIVE ANGLE NOT ACCEPTED`, deviations for `PLUG_FILL`, `INPUT_SHAFT` etc.) during intermediate build phases; final state verified by later simulation (health lists empty). | `main_D.log` |
| D-10 | Info | No `.opencode/inventor-project.json`, no input Excel spec, custom folder layout (`00…16`), no `08_Reports\parts\<PartNo>.json` (evidence is in grouped `work\*_result.json` + `hardware_manifest.json`). | disk |

---

## 9. Explicitly NOT delivered / NOT checked / ASSUMED

**Not delivered**
- Inventor Stress Analysis FEA (no study/mesh/results) — mandatory gate unmet.
- `.ipn` presentation / exploded view; section, detail and ballooned views; per-feature dimensioned production drawings.
- 8th screenshot (only 7 PNG in `16_Exports\Screenshots`).
- Dimension evidence for 8 of 19 drawing sheets.

**NOT CHECKED (no evidence on disk or impossible without Inventor)**
- Live re-open of `.iam`/`.ipt`/`.idw`; independent re-measurement of mass, bbox, constraint health, occurrence count.
- Full-assembly interference = 0 (`AnalyzeInterference` crashed).
- Explicit DOF audit per occurrence; physical stops / interlock / reverse lockout motion; shift-lever linkage; synchronizer friction dynamics.
- 3D tooth interference / fine-step continuous 360° mesh sweep (only 3 poses/rev + 2D mesh checks).
- Dynamic Simulation; fatigue; spline/hub-clutch strength; output-flange bolts; housing structural analysis; thermal/sealing; T-13/T-14 torque checks; raceway hardness; misalignment.
- iLogic rule execution; individual re-open/re-drive of the 7 state IAMs; any independent verification of the 10 subassembly IAM internal contents (report claims 3/40/36/14/102 occurrences).
- `spec_tool validate` (no input Excel spec).

**ASSUMED (declared in reports, not verified)**
- Duty cycle for bearing life; boss span 150 mm for rail deflection; catalog bearing internal proportions and C/C0 values; material mappings (e.g. 18CrNiMo7-6 → `Steel, Alloy`, AlSi10Mg → `Aluminum 6061`); fastener allocations / hole patterns; contact/dog geometry simplifications (straight-sided dogs/splines, simplified threads/springs, 3-section lofted helical teeth).

---

## 10. QA check register and final verdict

**Counts: PASS 28 · FAIL 14 · NOT CHECKED 14 · ASSUMED 1 · N/A 2 (59 checks).**

| PASS (28) | FAIL (14) | NOT CHECKED (14) | ASSUMED (1) / N/A (2) |
|---|---|---|---|
| ASCII naming; README map ↔ disk; BOM 70 rows/qty; 70/70 CAD files; BOM.csv↔BOM.md rows; 59/59 build-evidence JSON (bodies=1, mass>0); hardware 287/287 checks; 7-state ratio recomputation; signs/direction/4th/neutral; free-gear & hub/sleeve delta consistency; engagement jump/health (recorded); configurations.json healthy + files + angles; gear_math 30/30; 7 mesh clearances/zero overlap; Torque report document; Stress report document; Motion report document; Selector/Calc JSON/xlsx/CSV; shaft combined stress; main IAM file exists; travel/stop positions encoded; 10 subassembly IAM files exist; 19 IDW; 19 PDF A3 single page with text/PN; 19 dims manifests exist; Drawing_Index 19/19; merged PDF 19 pages; STEP header/size | README status notes stale (D-02); BOM.md stale header (D-01); Neutral PASS run not logged (D-03); **FEA not run** (A-05); gear strength @525 N·m (A-06); shaft deflection (A-08); reverse key fixing (A-09); axial location single bearings (A-10); rail deflection @150 mm span (A-12); design release readiness (A-16); BOM qty vs main occurrences (D-04); dims manifest coverage 11/19 (D-06); screenshots 7 vs 8 (D-05); drawing completeness (D-07) | Independent part re-measure; state IAMs individually re-driven; fine-step 360° sweep; 3D tooth interference; fatigue; splines/hub/clutch/flange bolts/housing/thermal; T-13/T-14; main assembly live re-open/constraint health; DOF audit; full-assembly interference; assembly fastener stack/engagement; physical interlock/lockout motion; Dynamic Simulation; iLogic execution | ASSUMED: bearing life duty cycle. N/A: spec_tool validation (no Excel spec); standard `inventor-project.json`/01–08 layout (custom layout) |

### Overall verdict

- **CAD / kinematic deliverable package: PASS with conditions** — all 70 BOM CAD files, 10 subassembly IAMs, main IAM, 7 state configurations, 19 IDW+PDF drawings, 19-page merged PDF, 47.6 MB STEP and analysis reports are on disk. The 7-state kinematic ratios/signs/free-gear behaviour were **independently recomputed and match tooth-count theory to < 0.0001 %**; the gear geometry report passes 30/30.
- **Conditions on the kinematic package:** (1) re-run and log the Neutral state so the PASS has a matching `sim.log` record (D-03); (2) state clearly that the main assembly is a 60-occurrence flat kinematic skeleton and reconcile the BOM (138 hardware instances not placed, D-04); (3) correct the 7-vs-8 screenshot count and the stale BOM.md / README status text; (4) complete dimension manifests for the 8 empty sheets or mark them as presentation-only (D-06).
- **Design release / manufacturing: FAIL — NO-GO.** `Stress_Report` / `Torque_Report` show 4 blocking items at the 525 N·m design torque (1st gear contact/bending, reverse gear train, shaft deflection, reverse key fixing) plus single-bearing axial location, rail deflection and low continuous-duty bearing life; **FEA was not run** (mandatory gate unmet); fatigue, splines, housing, thermal and the physical interlock/lockout motion remain NOT CHECKED; drawings are not production-ready.

**Go / No-Go:** **GO** — accept the CAD + kinematic deliverable for the next design iteration. **NO-GO** — design freeze, prototype manufacture or any release claim until the blocking stress items are resolved by a qualified engineer and the missing verification (FEA, interference, DOF/travel-stop audit, draw-dimension completion) is executed.
