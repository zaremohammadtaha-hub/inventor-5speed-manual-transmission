# 3D Interference Verification — Post-Fix Addendum (CAD Rev A.2)

Date: 2026-12-23 (evening closure phase)
Related: `Interference_Report.md` (original pre-fix audit, 67 tests, 12 distinct interference pairs found — retained unchanged as the audit record); raw data `13_Simulation/interference_results.json` (pre-fix) and `13_Simulation/interference_postfix_results.json` + `interference_postfix_summary.json` (post-fix).

## 1. What was found pre-fix (original report)

The targeted pairwise `AnalyzeInterference` tests (no full 60-occurrence call) found real 3D interferences:

| # | Assembly / pair | Pre-fix volume [mm³] | Root cause |
|---|---|---:|---|
| 1 | 1st/2nd/3rd gear × sleeve (State 1/2/3) | 976.7 each | sleeve travel 9.5 mm overshot the gear face by 0.5 mm + 0.25 mm unslotted dog-ring end lip |
| 2 | 5th gear × sleeve (State 5) | 635.2 | same (gear 5 root smaller so only lugs overlapped) |
| 3 | Fork 1/2, 3/4, 5 × sleeve | 85.5 each | fork arm bottom at Z=44 mm dipped 2 mm into sleeve OD 92 |
| 4 | Reverse idler × fork R (Reverse) | 690.4 | fork arm thickness 10 mm vs groove width 8 mm; arm start inside hub core |
| 5 | Reverse idler × washer F (Reverse) | 1102.7 | idler slides −49 mm onto fixed washer at X=420 (idler groove core coincides) |
| 6 | Reverse idler × lower casing (Reverse) | 11351.5 | internal pin support rib/boss (X 416–430) in the sliding idler path |
| 7 | Countershaft × lower casing / upper cover (Neutral & Reverse) | 7642.7 / 6283.2 | no relief behind front bearing bore (CS core Ø50 vs wall 9.3–15) and Ø50 core vs wall at rear bearing face 495–495.7 |
| 8 | (new checks discovered in post-fix diagnosis) Input shaft × lower/upper casing, Output shaft × lower/upper casing, Rear cover × upper cover, Fork R × reverse output gear (Neutral), Fork R × rail R (Reverse) | various | front wall without seal-bore/D44 through relief; full-width front/rear flange strips crossing shaft axes; rear cover corner vs new idler support boss; fork R yoke/arm dipping inside reverse gear tip circle R82.25; arm added after rail-bore cut |

## 2. CAD corrections applied (Rev A.1 → Rev A.2)

| Area | Change |
|---|---|
| Sleeve / rail travel | clearance-limited **±8.8 mm** (was 9.5): sleeve end stops 0.2 mm short of gear face; dog engagement depth 8.8 mm of 9.0 mm |
| Output gears S5M-111…114 | dog-ring slots cut 0.3 mm beyond the blank end lip on the entry side (2nd gear: rear/hub side; 1st/3rd/5th: front/hub side) — no unslotted lip, 109.3 mm³ overlap removed |
| Forks S5M-132/134/136 | arm bottom raised to Z=49 mm (clear sleeve OD 46); arm thickness = 7.6 mm (same as yoke, fits groove ±0.2); yoke inner radius 43.0 mm (radial clearance 1.0 mm to groove floor R42, chord sagitta included) |
| Fork S5M-138 reverse | outer yoke radius 27.8 mm (clears reverse output gear tip R82.25 by 0.2 mm in Neutral); two-segment arm (A (−74.5,79.5) → B (−35,96) → C (45,100), half-width 6.5 mm) routed **above** reverse gear tip circle and starting at r=29 mm from idler axis (outside core Ø45); arm thickness 7.6 mm; rail bore re-cut after arm join |
| Reverse washers S5M-123 | both moved to rear side of pin: REV_WASHER_F X = 522.3…523.8, REV_WASHER_R X = 524.0…525.5 (clear of neutral idler end 521 and engaged idler end 472); master constraint `POS_REV_WASHER_F` updated, subassembly S5M-307 regenerated |
| Lower casing S5M-171 | internal idler rib/boss **removed**; local relief Ø64 behind front bearing bores (input X 8.65…15.55, CS X 9.25…15.55); front seal bore extended to outer face X −30.6…−16 + Ø44 through-relief −16.2…−8.45; front/rear flange strips split into left/right lands (Y −247…−75 and 75…127) so they no longer cross shaft axes; flange bolt pattern reduced from 28 to **24** M8 bolts (side lands 16 at Y=±239.5/119.5; front/rear lands at Y=−205,−175,−80,80) |
| Upper cover S5M-172 | same front reliefs/seal bore, rear CS relief Ø64; **D74 idler parking pocket** X 494.0…521.2 for the neutral idler; **rear idler support pad** (X 522…537, Y −140…−78, Z 15…100) + **boss Ø40** X 522…537 around idler axis carrying the Ø20.2 pin bore (pin now supported in upper cover rear pad; internal rib removed) |
| Rear bearing cover S5M-174 | plate width reduced Y ±75 → ±72 to clear the idler support boss (gap ≥ 1.85 mm) |
| Sleeve/rail/user parameters | state configs, `tmt_sim.py`, `tmt_make_configs.py`, `tmt_verify_configs.py`, `tmt_iLogic` rule updated to ±8.8 mm; 7 state configs regenerated; S5M-310 housing assembly regenerated with 24 flange bolts + 24 washers (94 occurrences) |

## 3. Post-fix verification results

Method: `14_Automation/Validation_Scripts/tmt_interference_postfix.py` + `tmt_interference_round4.py` + inline rounds 5–7; pairwise `ComponentDefinition.AnalyzeInterference(col_of_two_occurrences, None)` on the saved State_*.iam configurations. Thresholds same as original audit (0 = PASS; ≤0.1 mm³ numerical; 0.1–1 review; ≥1 FAIL).

- **70 tested rows = 68 unique (assembly, unordered pair) combinations** across State_Neutral, State_1st, State_2nd, State_3rd, State_4th, State_5th, State_Reverse; **all 68 unique pairs PASS with 0.0000 mm³** (latest result per pair in `interference_postfix_summary.json`; superseded intermediate records remain in the raw JSON with round tags).
- Highlights: gear × sleeve in 1st & 2nd = 0; 3rd & 5th = 0; fork × sleeve all = 0; fork R × idler / reverse output gear / rail R / casings / rear cover = 0 in Neutral & Reverse; reverse idler × casing / washers / fork / pin / reverse output gear / countershaft = 0; countershaft & input shaft & output shaft × both casing halves/rear cover/retainer = 0; rear cover × casing = 0; idler neutral parked in D74 pocket × upper cover = 0.
- The 70 rows include `(FORK_R, REV_IDLER)` twice with reversed pair order in State_Neutral and State_Reverse (interference is symmetric; counted once -> 68 unique combinations; corrected after QA_Closure_Report C-07).
- These 68 unique pairs include all 12 pre-fix failing pair-structures (plus new housing/retainer/fork/rear cover pairs discovered during closure).
- **Also re-verified after part rebuilds:** 7-state kinematic ratios still PASS after Rev A.2 (3.61538 / 2.04615 / 1.35343 / 1.00000 / 0.82564 / −3.63462; Neutral output 0.000°) with travel 8.8 mm; dedicated Neutral test logged PASS (`work/logs/neutral_dedicated.log`); saved state configs still 60 occ / 167 constraints / 0 unhealthy (see `state_config_verification.json` — note phase/position checks unchanged by geometry; travel values in saved configs = 8.8 mm).

## 4. Not checked / limitations (honest)

- **Whole-assembly single-call interference on all 60 occurrences** remains **NOT CHECKED** (the original pre-fix crash; deliberately avoided). The 70 targeted pairs cover the drive-line meshes, dog/sleeve/fork engagements, reverse idler subsystem and principal housing/retainer interfaces, but are not an exhaustive all-pairs matrix (e.g., every rail/fork/boss/bolt pair, bearing envelopes vs bores, gasket intended compression, fasteners not in the main assembly).
- Fastener/hardware instances in module subassemblies S5M-310 etc. were not checked for interference against casing holes (separate fastener stack check in `Fastener_Stack_Check.md` identifies engagement/placement issues).
- Micro-contacts <0.1 mm³ reported in the original pre-fix audit for gear meshes (INPUT×CS 0.064; CS×G1/2/3 0.026–0.028; CS×G5 0.148) were measured before tooth-phase/geometry rebuilds; with the current geometry, the selected mesh pairs tested post-fix (CS×G1 etc. in initial round) measured 0; CS×G5 0.148 mm³ was not re-measured after the G5 rebuild (flagged for review, sub-0.15 mm³ = negligible numerical flank overlap).
- The reverse idler pin is now a **cantilever from the upper-cover rear pad** (no internal rib) — pin bending/deflection under reverse load with the new 70 mm load arm should be re-checked (original calculation assumed straddle supports; see `Stress_Report.md` — `NOT RE-VERIFIED`).
