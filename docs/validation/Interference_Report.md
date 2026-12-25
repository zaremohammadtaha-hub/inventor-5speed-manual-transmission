# 3D Interference / Clearance Verification Report — S5M 5-Speed Manual Transmission

**Status: FAIL — gross volumetric interferences found in every engaged gear state and in the housing.**
Tests were run on the saved native Inventor assemblies on 2026-12-23 in an isolated Inventor 2027 instance (`qa_interf`, PID 12000), using pairwise `AnalyzeInterference` only. No CAD file was modified. Raw data: `13_Simulation/interference_results.json` (67 test records).

---

## 1. Method

- **Tool / instance:** Autodesk Inventor Professional 2027, separate instance `qa_interf` (PID 12000) driven only through Inventor MCP `tools.inventor.execute_python` + COM (`win32com` early bind). No other Inventor instance (including `main`) was touched.
- **API call:** `ComponentDefinition.AnalyzeInterference(col, None)`, where `col` is an `ObjectCollection` containing **exactly the two named occurrences** of one test. One pair per call, results saved to JSON immediately after each call. `app.SilentOperation = True`; assemblies opened read-only with `app.Documents.Open(path, True)`.
- **Assemblies tested:**
  - Canonical Neutral: `11_Main_Assembly/5Speed_Manual_Transmission.iam` (60 occurrences, 167 constraints)
  - Configured states: `13_Simulation/Configurations/State_Neutral.iam`, `State_1st.iam`, `State_2nd.iam`, `State_3rd.iam`, `State_4th.iam`, `State_5th.iam`, `State_Reverse.iam` (60 occurrences, 167 constraints each)
- **Units:** Inventor returns `InterferenceResult.Volume` in **cm³**; `volume_mm3 = Volume × 1000`. Sanity check: `COUNTERSHAFT × UPPER_COVER = 6.283185307 cm³ = 6283.185307 mm³ = 2π cm³`, an exact analytic cylinder-type value; unit conversion is consistent.
- **Verdict thresholds (per task):**

| Overlap volume | Classification |
|---|---|
| 0 mm³ (0 results) | **PASS** — no volumetric interference |
| 0 < V < 0.1 mm³ | **ACCEPTED (numerical)** — small numerical contact, below 0.1 mm³ threshold; listed separately |
| 0.1 ≤ V < 1 mm³ | **FLAG / REVIEW** — small overlap above 0.1 mm³ threshold; listed separately |
| V ≥ 1 mm³ | **FAIL — INTERFERENCE** — gross volumetric overlap |

No pair was classified as an intended thread/fit contact: all flagged pairs are functional clearance interfaces (dog coupling, fork-in-groove, reverse idler/washer/casing, rotating cluster/casing) that should have backlash/clearance per design intent.

---

## 2. Results — required tests

### 2.1 Neutral — `11_Main_Assembly/5Speed_Manual_Transmission.iam`

| Pair | Volume [mm³] | Verdict |
|---|---:|---|
| INPUT_SHAFT × COUNTERSHAFT | 0.063799 | ACCEPTED — numerical contact < 0.1 mm³ |
| COUNTERSHAFT × GEAR_1 | 0.026011 | ACCEPTED — numerical contact < 0.1 mm³ |
| COUNTERSHAFT × GEAR_2 | 0.028167 | ACCEPTED — numerical contact < 0.1 mm³ |
| COUNTERSHAFT × GEAR_3 | 0.027361 | ACCEPTED — numerical contact < 0.1 mm³ |
| COUNTERSHAFT × GEAR_5 | 0.148148 | **FLAG / REVIEW** — overlap 0.1–1 mm³ (above 0.1 threshold) |
| COUNTERSHAFT × REV_OUT_GEAR | 0.000000 | PASS |
| REV_IDLER × REV_OUT_GEAR | 0.000000 | PASS |
| REV_IDLER × COUNTERSHAFT | 0.000000 | PASS |

### 2.2 First gear — `State_1st.iam`

| Pair | Volume [mm³] | Verdict |
|---|---:|---|
| GEAR_1 × SLEEVE_12 | 976.664589 | **FAIL — INTERFERENCE** |
| SLEEVE_12 × HUB_12 | 0.000000 | PASS |
| GEAR_1 × HUB_12 | 0.000000 | PASS |
| RING_12R × GEAR_1 | 0.000000 | PASS |
| RING_12R × SLEEVE_12 | 0.000000 | PASS |
| RING_12R × HUB_12 | 0.000000 | PASS |
| FORK_1_2 × SLEEVE_12 | 85.528467 | **FAIL — INTERFERENCE** |
| FORK_1_2 × GEAR_1 | 0.000000 | PASS |
| FORK_1_2 × HUB_12 | 0.000000 | PASS |
| GEAR_2 × OUTPUT_SHAFT | 0.000000 | PASS |
| GEAR_1 × OUTPUT_SHAFT | 0.000000 | PASS |

### 2.3 Second gear — `State_2nd.iam`

| Pair | Volume [mm³] | Verdict |
|---|---:|---|
| GEAR_2 × SLEEVE_12 | 976.664587 | **FAIL — INTERFERENCE** |
| SLEEVE_12 × HUB_12 | 0.000000 | PASS |
| GEAR_2 × HUB_12 | 0.000000 | PASS |
| FORK_1_2 × SLEEVE_12 | 85.528467 | **FAIL — INTERFERENCE** |

### 2.4 Third gear — `State_3rd.iam`

| Pair | Volume [mm³] | Verdict |
|---|---:|---|
| GEAR_3 × SLEEVE_34 | 976.664587 | **FAIL — INTERFERENCE** |
| SLEEVE_34 × HUB_34 | 0.000000 | PASS |
| RING_34R × GEAR_3 | 0.000000 | PASS |
| FORK_3_4 × SLEEVE_34 | 85.528467 | **FAIL — INTERFERENCE** |

### 2.5 Fourth gear — `State_4th.iam`

| Pair | Volume [mm³] | Verdict |
|---|---:|---|
| SLEEVE_34 × INPUT_SHAFT | 0.000000 | PASS |
| SLEEVE_34 × HUB_34 | 0.000000 | PASS |
| INPUT_SHAFT × HUB_34 | 0.000000 | PASS |
| INPUT_SHAFT × RING_34F | 0.000000 | PASS |
| INPUT_SHAFT × OUTPUT_SHAFT | 0.000000 | PASS |
| FORK_3_4 × SLEEVE_34 | 85.528467 | **FAIL — INTERFERENCE** |

### 2.6 Fifth gear — `State_5th.iam`

| Pair | Volume [mm³] | Verdict |
|---|---:|---|
| GEAR_5 × SLEEVE_5 | 635.225859 | **FAIL — INTERFERENCE** |
| SLEEVE_5 × HUB_5 | 0.000000 | PASS |
| RING_5R × GEAR_5 | 0.000000 | PASS |
| FORK_5 × SLEEVE_5 | 85.528467 | **FAIL — INTERFERENCE** |

### 2.7 Reverse — `State_Reverse.iam`

| Pair | Volume [mm³] | Verdict |
|---|---:|---|
| REV_IDLER × COUNTERSHAFT | 0.000000 | PASS |
| REV_IDLER × REV_OUT_GEAR | 0.000000 | PASS |
| COUNTERSHAFT × REV_OUT_GEAR | 0.000000 | PASS |
| REV_IDLER × FORK_R | 690.354184 | **FAIL — INTERFERENCE** |
| REV_IDLER × REV_PIN | 0.000000 | PASS |
| REV_IDLER × REV_WASHER_F | 1102.699021 | **FAIL — INTERFERENCE** |
| REV_IDLER × REV_WASHER_R | 0.000000 | PASS |
| FORK_R × REV_OUT_GEAR | 0.000000 | PASS |
| GEAR_5 × REV_IDLER | 0.000000 | PASS |

### 2.8 Required-test summary (items 1–7: 46 tests)

| Result | Count |
|---|---:|
| PASS (0 mm³) | 30 |
| ACCEPTED numerical contact (< 0.1 mm³) | 4 |
| FLAG / REVIEW (0.1–1 mm³) | 1 |
| **FAIL — INTERFERENCE (≥ 1 mm³)** | **11** |

---

## 3. Housing clearance tests (item 8: 5 tests)

| Assembly | Pair | Volume [mm³] | Verdict |
|---|---|---:|---|
| State_Reverse | REV_IDLER × LOWER_CASING | 11351.546056 | **FAIL — INTERFERENCE** |
| State_Reverse | COUNTERSHAFT × LOWER_CASING | 7642.666169 | **FAIL — INTERFERENCE** |
| State_Reverse | COUNTERSHAFT × UPPER_COVER | 6283.185307 | **FAIL — INTERFERENCE** |
| State_Neutral | GEAR_1 × LOWER_CASING | 0.000000 | PASS |
| State_Neutral | OUTPUT_SHAFT × REAR_COVER | 0.000000 | PASS |

All five housing checks completed (no crash/hang). 2 pass, 3 fail.

---

## 4. Confirmation and diagnostic tests (not part of required list)

- **Neutral configuration copy (`State_Neutral.iam`) — 8 tests:** every one of the 8 Neutral pairs was repeated and produced **exactly the same volumes** as the canonical main assembly (0.063799, 0.026011, 0.028167, 0.027361, 0.148148, 0, 0, 0 mm³). The Neutral findings are therefore consistent across both copies.
- **Neutral-state diagnostics — 8 tests (in `State_Neutral.iam`):**

| Pair | Volume [mm³] | Interpretation |
|---|---:|---|
| FORK_1_2 × SLEEVE_12 | 85.528467 | FAIL — overlap exists already in Neutral, not motion-induced |
| FORK_3_4 × SLEEVE_34 | 85.528467 | FAIL — overlap exists already in Neutral |
| FORK_5 × SLEEVE_5 | 85.528467 | FAIL — overlap exists already in Neutral |
| REV_IDLER × FORK_R | 690.354184 | FAIL — overlap exists already in Neutral, not motion-induced |
| COUNTERSHAFT × LOWER_CASING | 7642.666169 | FAIL — static overlap in Neutral too |
| COUNTERSHAFT × UPPER_COVER | 6283.185307 | FAIL — static overlap in Neutral too |
| REV_IDLER × REV_WASHER_F | 0.000000 | PASS in Neutral; becomes 1102.699021 mm³ in Reverse → motion-induced collision |
| REV_IDLER × LOWER_CASING | 0.000000 | PASS in Neutral; becomes 11351.546056 mm³ in Reverse → motion-induced collision |

**Interpretation of diagnostics:** the three fork/sleeve and reverse-idler/fork overlaps are present even in Neutral, so they are **static CAD geometry mismatches**, not shift-motion errors. The reverse-idler vs front washer and vs lower casing overlaps appear only in Reverse, i.e. they are **created by the 49 mm reverse-idler axial shift** into a region occupied by the fixed washer and casing wall.

---

## 5. Real interferences found (summary)

All values are solid overlap volumes from `AnalyzeInterference`; all are ≥ 1 mm³ and far above numerical noise.

| # | Assembly / state | Pair | Volume [mm³] |
|---:|---|---|---:|
| 1 | State_1st | GEAR_1 × SLEEVE_12 | 976.665 |
| 2 | State_1st, State_2nd (and Neutral diag.) | FORK_1_2 × SLEEVE_12 | 85.528 |
| 3 | State_2nd | GEAR_2 × SLEEVE_12 | 976.665 |
| 4 | State_3rd | GEAR_3 × SLEEVE_34 | 976.665 |
| 5 | State_3rd, State_4th (and Neutral diag.) | FORK_3_4 × SLEEVE_34 | 85.528 |
| 6 | State_5th | GEAR_5 × SLEEVE_5 | 635.226 |
| 7 | State_5th (and Neutral diag.) | FORK_5 × SLEEVE_5 | 85.528 |
| 8 | State_Reverse (and Neutral diag.) | REV_IDLER × FORK_R | 690.354 |
| 9 | State_Reverse | REV_IDLER × REV_WASHER_F | 1102.699 |
| 10 | State_Reverse | REV_IDLER × LOWER_CASING | 11351.546 |
| 11 | State_Reverse (and Neutral diag.) | COUNTERSHAFT × LOWER_CASING | 7642.666 |
| 12 | State_Reverse (and Neutral diag.) | COUNTERSHAFT × UPPER_COVER | 6283.185 |

**Groups:**
- **Engaged synchronizer dog couplings (4 pairs):** each engaged gear overlaps its sleeve by 635–977 mm³. The Motion_Report notes that the 24 dog slots are aligned before the 9.5 mm sleeve slide; the interference result shows the mated solids still overlap heavily after alignment, i.e. the dog/lug geometry or slot clearance is not physically open.
- **Fork tines vs sleeve groove (3 pairs, all states):** constant 85.528 mm³ overlap for every fork/sleeve pair, present even in Neutral — the fork pad does not fit the sleeve groove.
- **Reverse mechanism (2 pairs):** idler/fork overlap is static (690.354 mm³); idler/front washer overlap (1102.699 mm³) is produced when the idler shifts into Reverse.
- **Housing (3 pairs):** countershaft cluster overlaps the lower casing (7642.666 mm³) and upper cover (6283.185 mm³) even in Neutral; the reverse idler at its Reverse position overlaps the lower casing by 11351.546 mm³ (0 mm³ in Neutral).

**Small overlaps / numerical contacts:**
- **FLAG (0.1–1 mm³):** `COUNTERSHAFT × GEAR_5 = 0.148148 mm³` in Neutral (both the main assembly and `State_Neutral.iam`). This is the 5th-gear mesh pair; slightly above the 0.1 mm³ threshold and should be reviewed as a tight mesh/backlash modeling issue rather than ignored.
- **Accepted numerical contacts (< 0.1 mm³):** the permanent input/countershaft gear meshes — `INPUT_SHAFT × COUNTERSHAFT 0.063799`, `COUNTERSHAFT × GEAR_1 0.026011`, `× GEAR_2 0.028167`, `× GEAR_3 0.027361` mm³ (and `× GEAR_5 0.148148` flagged above). Gear-mesh contacts are not "intended interference"; volumes are reported as measured and the four < 0.1 mm³ values are treated as numerical tooth-contact artifacts only because they are below the task threshold.

---

## 6. Relation to analytic / kinematic checks in Motion_Report

`15_Validation_Reports/Motion_Report.md` reports **KINEMATIC STATES PASS** (all six ratios within 0.00 % except Reverse +0.96 % from the chosen tooth set), correct sleeve/rail shift positions per state, zero rotation jump at coupling activation, and zero constraint errors after engagement. Those are **1-DOF kinematic/constraint checks only** — they confirm the assembly moves between states with the correct ratios and that the dog slots were rotationally aligned (24 slots, 15° pitch) before the 9.5 mm sleeve slide. They do **not** test volumetric solid overlap. This 3D interference study is therefore complementary and reveals physical solid clashes (dog/sleeve, fork/sleeve, reverse hardware, housing) that the kinematic checks cannot detect.

---

## 7. NOT CHECKED / crashed / limitations

| Item | Status | Note |
|---|---|---|
| Optional item 9: whole-assembly `AnalyzeInterference` on all 60 occurrences | **NOT CHECKED** | Deliberately skipped (optional): documented prior-session crash hazard ("Encountered an improper argument"/"AIP Migration Errors") and only ~1.45 GB physical RAM free with 4 Inventor instances running. No risk taken after all required tests completed. |
| Crashes / hangs during this run | **NONE** | All 67 pairwise calls returned normally (0.05–21.1 s each); no error dialogs, no crash, no NOT CHECKED required pair. (One earlier print-only scripting error in an aborted attempt was fixed before any result was recorded; no measurement was lost or affected.) |
| Positive clearance distances | **NOT MEASURED** | A zero interference result proves no volumetric overlap but does not quantify the clearance gap. `MeasureTools.GetMinimumDistance` was not run; no minimum-gap values are claimed. |
| Root cause / design fix | **NOT IN SCOPE** | This report is verification only; no CAD was edited. Exact volumes (e.g. identical 85.528467 mm³ for all three forks, identical 976.664587 mm³ for GEAR_1/2/3 couplings, exact 6283.185307 mm³ = 2π cm³ for countershaft/upper cover) indicate repeated/parametric geometry overlaps that require design-owner correction and re-test. |
| Dynamic/contact FEA | **NOT RUN** | Outside scope of this interference test. |

---

## 8. Conclusion

- **Required tests (items 1–7): 46 run, 30 PASS (0 mm³), 4 accepted numerical contacts (< 0.1 mm³), 1 flagged small overlap (0.148 mm³), 11 FAIL with gross interference (≥ 1 mm³).**
- **Housing tests (item 8): 5 run, 2 PASS, 3 FAIL with gross interference.**
- **Overall verdict: FAIL — the saved assemblies are not clearance-clean.** The largest interferences are Reverse `REV_IDLER × LOWER_CASING` (11351.546 mm³), `COUNTERSHAFT × LOWER_CASING` (7642.666 mm³), `COUNTERSHAFT × UPPER_COVER` (6283.185 mm³), and `REV_IDLER × REV_WASHER_F` (1102.699 mm³); every engaged state also has a 635–977 mm³ sleeve/dog coupling overlap, and all three forks overlap their sleeves by 85.528 mm³ in every state including Neutral.
- The kinematic/ratio PASS result in `Motion_Report.md` remains valid as a kinematics check, but it does not override these 3D solid interference findings.
- Full per-test raw records (including individual interference items, raw result counts and elapsed times) are in `13_Simulation/interference_results.json`.
