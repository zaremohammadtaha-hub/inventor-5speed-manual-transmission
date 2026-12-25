# S5M 5-Speed Transmission — Analysis Closure Summary (one page)

**Date:** 2026-12-23 · **Analyst:** design & analysis engineer (closure phase) · **Delivered CAD:** **Rev A.2** (drafted when the working label was Rev A.1; features listed ? 8.8 mm travel, washers 522.3/524.0, raised fork arms ? are delivered as CAD Rev A.2) (unchanged; 8-lug reverse-gear spline already in CAD, 8.8 mm sleeve/rail travel, reverse washers at X 522.3/524.0, fork arms raised, housing relief bores). **Rev B is a proposal only — no CAD, `tmt_params.py`, BOM or audited report was edited.**

**Method & validation.** All numbers come from `work/analysis/revb_closure.py` (ISO 6336-style contact/bending re-implementation of the audited `Stress_Report.md`, stepped-EI beam FE for shafts, SKF-style bearing life). The gear code reproduces the audited Rev A stress values for all 7 pairs to **0.000 MPa**; the beam FE matches the closed-form deflection to 1e-9 mm and shows the report's 1.596 mm (output, 1st) is 1.3–1.5× conservative (exact: 1.080 mm for the report profile, 1.284 mm for the CAD profile, CS 0.294 / 0.499 mm) — the FAIL conclusions are unchanged. Full data: `closure_calcs.json`.

**Criterion for Rev B:** true safety factors S = σ_Hlim·Z/σ_H ≥ 1.2 and S = σ_Flim·Y_ST·Y_R/σ_F ≥ 1.4 for every gear at 525 N·m, 18CrNiMo7-6 case-carburized **ME** (1650/500 MPa).

**Recommended Rev B parameter set (proposal):**

| Item | Rev A / A.1 | Rev B recommendation |
|---|---|---|
| Forward gears | m_n 3.5, β 20°, a 126.637 mm; b 40/45/40/36/34 | **m_n 4.0, β 20°, same teeth (ratios unchanged), a = 144.728 mm; b input 40, 1st 50, 2nd 44, 3rd 38, 5th 36 mm; ME material** (stations 45/154/217/310/353/396) |
| Reverse | spur m 3.5, α 25°, 20/18/45, b 40, a₁ 66.5, a₂ 110.25 | spur **m 4.0, 21/19/47, b 46, a₁ 80.0, a₂ 132.0**, idler (−110.45, +72.28) — best packaging-feasible, **still FAIL** |
| Shafts | output D40 seats/D46 spline; CS core D50, journals D35; span 80–505 | output **D55 seats / D58 hub seats / D70 reverse / D50 rear journal (32010 X) / D45 seal / D42 flange**; CS **core D60, journals D40 (30208)**; **bulkhead supports at x = 183 and x = 421.5** (needles K55x63x20 / K60x68x20 at 183; NU1011 / NU1012 at 421.5; 5th gear b 30 and reverse stage +4.5 mm to open the 421.5 gap) |
| Bearings | 1× 7207, 2× 30207, 1× 30208, K20/25/40 needles | **2× 7207-BECBP DB pair** (input), **32010 X** output rear + nose thrust washer for overrun into the 7207 pair, **2× 30208** CS (O-arrangement), bulkhead bearings as above, free gears K55x63x20 |
| Housing | a 126.637; floor −102, left wall −225 | CS axis y −144.73 (bores −18.1 mm); **floor ≤ −110 (recommend −112), left wall ≤ −250 (recommend −255)**; idler pin/rib and neutral pocket relocated |

**Safety-factor summary (525 N·m, ME, criterion S_H ≥ 1.2 / S_F ≥ 1.4):**

| | 1st | 2nd | 3rd | 5th | input | Rev CS–id | Rev id–out |
|---|---|---|---|---|---|---|---|
| Rev A S_H / S_F | 1.07 / 1.33 | 1.25 / 1.65 | 1.29 / 1.75 | 1.28 / 1.85 | 1.39 / 2.10 | 0.62 / 0.78 | 0.73 / 0.80 |
| **Rev B S_H / S_F** | **1.27 / 1.88** | **1.48 / 2.29** | **1.49 / 2.34** | **1.47 / 2.47** | **1.56 / 2.66** | **0.78 / 1.20** | **0.92 / 1.23** |
| Verdict | PASS (MQ 1.15) | PASS | PASS | PASS | PASS | **FAIL** | **FAIL** |

Rev B alt m_n 4.5: 1st 1.41/2.33, others 1.61–1.72 contact — PASS but housing ~30 mm wider / ~18 mm deeper → not recommended. Reverse capacity is contact-limited to **T ≈ 222 N·m** (needs b ≈ 109 mm or d_cs ≈ 110–120 mm — not packageable): **architectural change required**.

**Other Rev B results:** output 1st-gear deflection **0.043 mm** (Rev A 1.596 report / 1.284 exact), CS **0.011 mm** (0.450 / 0.499) — PASS vs 0.10 mm with two bulkheads (one bulkhead only: 0.183 mm FAIL); output shaft stress **152.9 MPa, SF 3.27** (Rev A 491.6 MPa, SF 1.02; journal 175.0 MPa SF 2.86); reverse 8-lug spline **p 98.6 MPa SF 4.33, τ 73.9 MPa SF 4.16** (keyway 546 MPa SF 0.78 → resolved, CAD A.1 already has the spline; recommend DIN 5480 for production seats); selector rail as-built free span **478 mm → 10.84 mm, 704 MPa FAIL** → Ø14 rail + bosses at 105/205/310/410 (max span 105) → **0.062 mm, 97.4 MPa PASS**; bearings duty-mixed **5,686 h … 1.58×10⁶ h, pilot 17,547 h, all ≥ 2000 h** on ASSUMED C/C0 and ASSUMED duty (rigid-bulkhead upper bound: 422 support reaction 32.3 kN in 1st).

**Fastener findings (`Fastener_Stack_Check.md`, Rev A.1 placement; CAD Rev A.2 reduced the casing flange to 24 bolts, findings unchanged):** 24 flange M8×30 have **no nuts and no threads** (protrusion 3.6–3.9 mm → 0 clamp; need 24× M8×40 + M8 nuts, L_req 35.4 mm); front retainer 6× M8×30 (18 mm = 2.25 d engagement is available but **no holes/taps exist in the front wall**); rear cover 6× M8×30 **30° out of phase** with the 3 usable upper-cover taps and no lower-casing taps (0/6 engaged); inspection cover 6× M8×16: Ø9 clearance, 10 mm wall < 12 mm rule (0 engagement); lever housing 4× M8×30 end at z = 212, **82 mm short** of the cover, tower floats 2 mm above it and the washer sits inside the head (need +14 bosses, M8×130, 16.4 mm engagement); output flange 4× M10×35 + washers are an external PCD 75 driveline interface (not a gearbox joint), **no axial retention modelled**; drain plug seat 2 mm sunk, engagement 12 mm (0.67 d); level plug floats 16 mm off the wall (0); fill and breather shanks point upward (0; corrected 10 mm = 0.56 d and 7 mm = 0.58 d); dowels protrude 4 mm above the cover and the lower flange has no dowel holes; **S5M-410/412/414/418/419 are not placed anywhere**; rail plugs duplicated between S5M-308/310; BOM says grade 10.9 while hardware is modelled class 8.8 (M8 28 N·m, M10 56 N·m). Corrected allocation table is in the fastener report (flange 28× M8×40 + 28 nuts + 56 washers; 12× M8×30 for retainer/cover; 4× M8×130; 6× M8×20; inserts for M18/M12; etc.).

**Remaining NOT CHECKED:** FEA (Inventor Stress Analysis) on any Rev A.2 / Rev B model — **not run** (no CAD work permitted in this phase); fatigue/load spectrum (gear, shaft, bearing, spline); housing structural strength/stiffness and bulkhead flexibility; thermal/lubrication; synchronizer/interlock dynamics; bearing C/C0 catalogue verification (ASSUMED); live CAD re-measure of the fastener stacks (script-based).

**Release statement.** The delivered CAD is **Rev A (A.1)** and does not incorporate any Rev B change. **Production release requires Rev B (m_n 4.0+, a 144.73 mm, enlarged shaft diameters with two bulkhead supports, paired bearings, rail supports, fastener corrections) to be implemented in CAD, plus a reverse-train architectural fix, plus FEA and fatigue verification.** Until then the design-release verdict remains **NO-GO** (CAD/kinematic deliverable accepted for the next iteration only).
