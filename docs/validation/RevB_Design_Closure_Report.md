# S5M 5-Speed Manual Transmission — Rev B Design Closure Report

- **Date:** 2026-12-23
- **Author / analyst:** design & analysis engineer (closure phase)
- **Status of delivered CAD:** **Rev A.2** (the report was drafted while the delivered CAD was labelled Rev A.1; the features it lists ? 8.8 mm travel, reverse washers 522.3/524.0, raised fork arms, housing reliefs ? are delivered as CAD Rev A.2) (main assembly and parts as delivered; 8-lug reverse-gear spline already modelled; sleeve/rail travel 8.8 mm; reverse washers at X = 522.3 / 524.0; fork arms raised; housing relief bores added). **Rev B in this report is a PROPOSAL only — no CAD, `tmt_params.py`, BOM or audited report was modified.**
- **Design torque:** T_des = 350 N·m × K_A 1.5 = **525 N·m** at n_max = 6500 rpm (from `tmt_params.py`). 4th gear is direct (T = 525 N·m); CS torque T_cs = 525 × 42/26 = **848.08 N·m**; output torque 1st = 1898.1 N·m, Reverse = 1908.2 N·m.
- **Sources (all read-only):** `14_Automation/Build_Scripts/tmt_params.py`, `tmt_parts_shafts.py`, `tmt_parts_gears.py`, `tmt_parts_housing.py`, `tmt_parts_selector.py`, `tmt_build_subs.py`; `15_Validation_Reports/{Stress_Report,Torque_Report,QA_Report,Calculation_Data.json}`; `00_Design_Basis/BOM.csv`, `BOM_Reconciliation.md`.
- **Calculation code:** `work/analysis/revb_closure.py`; full machine-readable results `15_Validation_Reports/closure_calcs.json`.

## 0. Method, validation and assumptions

The gear code is a direct re-implementation of the method used in the audited `Stress_Report.md` / `calc_s5m.py`: ISO 6336-style contact and bending stress with

- Z_H = sqrt(2·cosβ_b/(cos²α_t·tanα_wt)), Z_E = 189.81 √MPa, Z_ε = sqrt(1/ε_α) for ε_β ≥ 1 else sqrt((4−ε_α)/3·(1−ε_β)+ε_β/ε_α), Z_β = sqrt(cosβ);
- σ_H = Z_H·Z_E·Z_ε·Z_β·sqrt(F_t/(d_1·b)·(u+1)/u·K_A·K_V·K_Hβ·K_Hα);
- Y_F, Y_S from the numerical rack-generation routine (`test_yf.tooth_form`, 30° tangent), Y_β = 1 − min(ε_β,1)·β/120°, Y_ε = 0.25 + 0.75/ε_αn (helical) or 0.25 + 0.75/ε_α (spur);
- σ_F = F_t/(b·m_n)·Y_F·Y_S·Y_β·Y_ε·K_A·K_V·K_Fβ·K_Fα, K_Fβ = K_Hβ^N, N = (b/h)²/(1+b/h+(b/h)²), K_Fα = K_Hα^0.9, h = 2.25·m_n;
- K_V = AGMA 2001 Qv = 10: (A+√(200v))/A, B = 0.25(12−Qv)^(2/3), A = 50+56(1−B), v in m/s; K_Hβ = 1.15 helical / 1.20 reverse spur; K_Hα = 1.0 helical / 1.1 reverse spur.

**Safety-factor convention.** S = σ_Hlim·Z_NT·Z_LZVR·Z_W·Z_X / σ_H and S = σ_Flim·Y_ST·Y_NT·Y_δrelT·Y_RrelT·Y_X / σ_F with Z_NT = Y_NT = 1 (infinite life), Z_LZVR = 0.95, Z_W = 1, Y_ST = 2.0, Y_R = 0.95, Y_δ = Y_X = 1. The audited report divided the allowable by S_Hmin = 1.1 / S_Fmin = 1.5, so its quoted "S" values are S_true/1.1 and S_true/1.5. For a like-for-like comparison **this report quotes the true factor S**; the **Rev B acceptance criterion is S_H ≥ 1.2 and S_F ≥ 1.4** for every gear (all materials ME unless noted). Rev A numbers in the Stress_Report convention are quoted in brackets where needed.

**Material allowables (ASSUMED, ISO 6336-5 nominal values, no material certificates):** 18CrNiMo7-6 case-carburized **ME: σ_Hlim = 1650, σ_Flim = 500 MPa**; MQ: 1500 / 430 MPa. Shaft 42CrMo4 QT: R_e = 750, allowable 500 MPa (bending/combined), τ_allow 288.5 MPa (from `Stress_Report.md`).

**Validation (reproduction of the QA-audited Rev A results, `closure_calcs.json:validation`):** all 7 gear pairs reproduce `Calculation_Data.json` to **0.000 MPa** on both σ_H and σ_F (input 1128.4 / 453.2; 1st 1470.3 / 712.8; 2nd 1253.7 / 577.4; 3rd 1215.2 / 543.0; 5th 1227.7 / 512.3; rev CS–idler 2545.2 / 1224.7; rev idler–out 2160.6 / 1191.8 MPa). The shaft FE (Euler–Bernoulli beam FE with stepped EI, 2 DOF/node, 3-point exact within each element — verified against the closed-form mid-span deflection to 1e-9 mm) reproduces the exact stepped-beam deflection for the Stress_Report profile at **1.080 mm** (output, 1st) and **0.294 mm** (CS, 1st), whereas the report's virtual-work routine with |δy|+|δz| summation returns 1.547–1.596 mm and 0.450 mm. The report values are therefore ~1.3–1.5× conservative; this does not change any FAIL verdict (see §2).

**Assumptions specific to this closure study (all ASSUMED, to be verified):**

| ID | Assumption | Basis / impact |
|---|---|---|
| B-01 | Gear life factors Z_NT = Y_NT = 1 (infinite life), Z_LZVR = 0.95, Y_R = 0.95 | same as Rev A report; automotive duty is finite-life but no spectrum exists |
| B-02 | Quality Qv = 10, ground, dynamically balanced; K_Hβ = 1.15 / 1.20, K_Hα = 1.0 / 1.1 | same as Rev A; Rev B pitch speeds rise to 37–40 m/s (5th) → K_V 2.04–2.07 |
| B-03 | No profile shift (x = 0), standard addendum 1.0 m_n / dedendum 1.25 m_n | gears rebuilt from `tmt_params` conventions |
| B-04 | Housing interior limits: floor z = −102, roof z = +118, left wall y = −225, outer block y = −232, z = −110; stations as `tmt_params.py` | from `tmt_parts_housing.py` constants |
| B-05 | Bearing catalogue ratings C, C0 for **new** bearings (32010 X 65/72 kN, e 0.42, Y 1.4, Y0 0.77; K55x63x20 29/60 kN; K60x68x20 32/68 kN; NU1011 70/90 kN; NU1012 80/100 kN), 30208 75/80 kN, 7207-BECBP 43/31.5 kN, K20x26x17 18.5/27 kN, K25x33x20 27/40 kN | ASSUMED from typical catalogue magnitudes (no catalogue lookup possible — web search unavailable). Life ∝ (C/P)^p; verify before release |
| B-06 | Duty cycle shares 1st 1 %, 2nd 5 %, 3rd 14 %, 4th 45 %, 5th 34.5 %, Reverse 0.5 %; mean torque = 175 N·m = T_des/3; target L10h ≥ 2000 h; mixed life = 1/Σ(share_i/L_i,mean), L_mean = L_design·(T_des/T_mean)^p | duty cycle ASSUMED (same as Rev A report); 2000 h target from task brief |
| B-07 | Static checks at design torque; no fatigue spectrum (S–N) | FEA/fatigue NOT CHECKED |
| B-08 | Bulkhead bearings modelled as rigid radial supports; the continuous-beam reactions at the second bulkhead are therefore an **upper bound** (a flexible bulkhead sheds load toward 183/505) | FE model |
| B-09 | Reverse spline: 8 lugs share load equally (0.2 mm flank clearance), core R_p0.2 = 800 MPa (18CrNiMo7-6) / 700 MPa (16MnCr5 hub) | ASSUMED; p_allow = 0.8·R_p0.2/1.5, τ_allow = 0.577·R_p0.2/1.5 |
| B-10 | Selector rail load F = 1000 N at the fork/lug, E = 206 GPa, rail 42CrMo4 allowable 500 MPa, deflection limit 0.10 mm | same as Rev A report (S-43) |

---

## 1. Forward gear trains at 525 N·m

### 1.1 Rev A baseline (for reference)

| Pair | z | b mm | m_n | F_t,des N | σ_H MPa | S_H (ME) | σ_F MPa | S_F (ME) | Verdict at 525 N·m |
|---|---|---|---|---|---|---:|---:|---:|---:|---|
| input | 26/42 | 40 | 3.5 | 10,843 | 1128.4 | 1.39 | 453.2 | 2.10 | PASS |
| 1st | 21/47 | 45 | 3.5 | 21,685 | 1470.3 | **1.07** | 712.8 | **1.33** | **FAIL** (S_H, S_F < 1.2/1.4) |
| 2nd | 30/38 | 40 | 3.5 | 15,180 | 1253.7 | 1.25 | 577.4 | 1.65 | PASS |
| 3rd | 37/31 | 36 | 3.5 | 12,308 | 1215.2 | 1.29 | 543.0 | 1.75 | PASS |
| 5th | 45/23 | 34 | 3.5 | 10,120 | 1227.7 | 1.28 | 512.3 | 1.85 | PASS |
| Rev CS–idler | 20/18 | 40 | 3.5 | 24,231 | 2545.2 | **0.62** | 1224.7 | **0.78** | **FAIL** |
| Rev idler–out | 18/45 | 40 | 3.5 | 24,231 | 2160.6 | **0.73** | 1191.8 | **0.80** | **FAIL** |

(a = 126.637 mm, m_t = 3.7247, α_t = 21.173°, β = 20°, α_n = 20°.) Only **1st gear** and the **reverse train** fail among the forward gears under the 1.2/1.4 criterion (the report's own 1.1/1.5 criterion additionally fails 1st at 0.97/0.89, as recorded).

### 1.2 Rev B option 1 (recommended): m_n = 4.0 mm, same tooth sums 68, a = 144.728 mm

m_t = 4.0/cos20° = 4.2567; α_t = 21.173°; **a = m_n·Σz/(2·cosβ) = 4.0·68/(2·0.93969) = 144.728 mm** (Rev A 126.637 mm → CS axis moves 18.09 mm to y = −144.728). Ratios unchanged (3.6154 / 2.0462 / 1.3534 / 1.0 / 0.8256 / −3.6154). Face widths: input 40 (unchanged), 1st **50**, 2nd **44**, 3rd **38**, 5th **36** mm. Contact ratios ε_α ≈ 1.52–1.54, ε_β 0.98–1.36 (≥ 1 for all helical pairs).

| Pair | z | b mm | F_t,des N | σ_H MPa | **S_H (ME)** | σ_F MPa | **S_F (ME)** | Verdict | S_H / S_F with MQ |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| input | 26/42 | 40 | 9,487 | 1004.0 | **1.56** | 357.5 | **2.66** | **PASS** | 1.42 / 2.29 |
| 1st | 21/47 | 50 | 18,975 | 1237.5 | **1.27** | 504.6 | **1.88** | **PASS** | 1.15 / 1.62 |
| 2nd | 30/38 | 44 | 13,282 | 1062.0 | **1.48** | 414.0 | **2.29** | **PASS** | 1.34 / 1.97 |
| 3rd | 37/31 | 38 | 10,769 | 1051.8 | **1.49** | 405.9 | **2.34** | **PASS** | 1.35 / 2.01 |
| 5th | 45/23 | 36 | 8,855 | 1064.7 | **1.47** | 383.9 | **2.47** | **PASS** | 1.34 / 2.13 |
| Rev CS–idler | 21/19 | 46 | 20,192 | 2008.4 | **0.78** | 794.5 | **1.20** | **FAIL** | 0.71 / 1.03 |
| Rev idler–out | 19/47 | 46 | 20,192 | 1705.8 | **0.92** | 774.0 | **1.23** | **FAIL** | 0.84 / 1.06 |

Working: e.g. 1st gear, F_t = 2·848,077/89.39 = 18,975 N; v = π·0.08939·4023.8/60 = 18.8 m/s; K_V = 1.73; Z_H = 2.371, Z_ε = 0.811, Z_β = 0.969, Z_E = 189.81 → σ_H = 2.371·189.81·0.811·0.969·√(18,975/(89.39·50)·3.238/2.238·1.5·1.73·1.15·1.0) = **1237.5 MPa**; S_H = 1650·0.95/1237.5 = **1.27**. Bending: Y_F1 = 3.095, Y_S1 = 1.532, Y_β = 0.850, Y_ε = 0.720 → σ_F = 18,975/(50·4)·3.095·1.532·0.850·0.720·1.5·1.73·1.15^N·1.0 = **504.6 MPa**; S_F = 500·2·0.95/504.6 = **1.88**.

**Notes.** (a) The 1st gear contact margin is thin (1.27 vs 1.20): if the 1st face width were left at 45 mm it would be S_H ≈ 1.27·√(45/50) = 1.20 exactly on the criterion — the 50 mm width is required. A small increase to b = 54 gives S_H ≈ 1.32. (b) With **MQ** material the 1st gear contact (1.15) and 2nd–5th (1.34–1.35 contact) remain below 1.2 → **ME quality (certified σ_Hlim 1650 / σ_Flim 500, controlled shot-peening/grinding, Z_NT = 1) is a prerequisite of Rev B**. (c) Speeds rise to 37.7–40.4 m/s in the input/5th pairs; K_V 2.04–2.07 assumes ground, dynamically balanced gears (Qv 10) — if not dynamically balanced, K_V rises and the 5th/input margins erode.

### 1.3 Rev B option 2 (alternative): m_n = 4.5 mm, same tooth sums, a = 162.819 mm

| Pair | S_H (ME) | S_F (ME) | Verdict |
|---|---:|---:|---|
| input | 1.72 | 3.25 | PASS |
| 1st | 1.41 | 2.33 | PASS |
| 2nd | 1.64 | 2.83 | PASS |
| 3rd | 1.63 | 2.84 | PASS |
| 5th | 1.61 | 2.98 | PASS |
| Rev 18/18/41 | 0.77 | 1.29 | FAIL |
| Rev 18/41 out | 0.92 | 1.33 | FAIL |

Packaging: a = 162.82 mm, output 1st gear tip radius 117.0 mm (floor interference −15.0 mm), CS gear tip envelope y = −275.1 mm (left-wall interference −50.1 mm) → the housing would grow by ~30 mm in width and ~18 mm in depth beyond option 1. **Not recommended**: +0.14 on S_H at the cost of a much larger, heavier housing.

### 1.4 Constant-centre-distance variant (checked and rejected)

Keeping a = 126.637 with m_n = 4.0 requires Σz = 2a·cosβ/m_n ≈ 59.5 → 60 teeth per pair (and β = 18.63° if a is to stay exact). Pitch diameters are then fixed by a and the ratio (d_1 = 2a/(1+u)) — essentially unchanged from Rev A — so the contact stress only improves through face width: for a 19/41 first pair and b = 50, σ_H ≈ 1360 MPa → S_H ≈ 1.15, below 1.2; ratios would also shift by up to ±4 %. Rejected.

### 1.5 Reverse spur train (m_n 4.0–4.5, A = 132, idler triangle re-solved)

The reverse train carries the largest CS tangential force (T_cs/d_cs) and is a 25° spur stage, so the contact stress stays far above the allowable. The idler triangle is re-solved on the Rev B base **a = 144.728 mm**:

a₁ = m·(z_cs + z_id)/2, a₂ = m·(z_out + z_id)/2, RX = (a² + a₁² − a₂²)/(2a), RY = √(a₁² − RX²), IDLER_Y = −a + RX, IDLER_Z = RY (CS at (−a, 0), output at (0, 0)); triangle validity a₁+a₂ > a and |a₂−a₁| < a is satisfied for every candidate.

| Option | z_cs/id/out | b mm | ratio (dev) | a₁ / a₂ mm | idler (y, z) mm | r_a,out mm | σ_H¹ MPa | S_H¹ | S_F¹ | S_H² | S_F² | b_req,H mm | Verdict |
|---|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Rev A | 20/18/45 (m3.5) | 40 | −3.635 (0.00 %) | 66.50 / 110.25 | −99.08, 48.36 | 82.25 | 2545 | 0.62 | 0.78 | 0.73 | 0.80 | 152 | **FAIL** |
| m4.0 | 20/19/45 | 46 | −3.635 (0.00 %) | 78.00 / 128.00 | −107.95, 68.78 | 94.00 | 2074 | 0.76 | 1.15 | 0.90 | 1.18 | 116 | **FAIL** |
| m4.0 | **21/19/47** | **46** | −3.615 (−0.53 %) | 80.00 / 132.00 | −110.45, 72.28 | 98.00 | 2008 | **0.78** | **1.20** | 0.92 | 1.23 | 109 | **FAIL** |
| m4.0 | 21/20/47 | 50 | −3.615 (−0.53 %) | 82.00 / 134.00 | −111.17, 74.82 | 98.00 | 1899 | 0.83 | 1.31 | 0.98 | 1.35 | 106 | **FAIL** |
| m4.0 | 21/19/47 | 58 | −3.615 (−0.53 %) | 80.00 / 132.00 | −110.45, 72.28 | 98.00 | 1789 | 0.88 | 1.50 | 1.03 | 1.54 | 109 | **FAIL** |
| m4.5 | 19/18/43 | 46 | −3.656 (+0.58 %) | 83.25 / 137.25 | −113.50, 77.17 | 101.25 | 1958 | 0.80 | 1.35 | 0.95 | 1.39 | 103 | **FAIL** (r_a > 100) |
| m4.5 | 19/19/43 | 50 | −3.656 (+0.58 %) | 85.50 / 139.50 | −114.34, 79.92 | 101.25 | 1851 | 0.85 | 1.48 | 1.01 | 1.52 | 100 | **FAIL** (r_a > 100) |
| m5.0 | 17/17/38 | 46 | −3.611 (−0.65 %) | 85.00 / 137.50 | −112.72, 78.74 | 100.00 | 1947 | 0.80 | 1.47 | 0.96 | 1.51 | 102 | **FAIL** |
| m4.0 | 22/20/50 | 46 | −3.671 (+1.01 %) | 84.00 / 140.00 | −115.70, 78.83 | 104.00 | 1921 | 0.82 | 1.26 | 0.96 | 1.29 | 99 | **FAIL** (r_a > 100) |

¹ CS–idler mesh (driving mesh, governs); ² idler–output mesh. r_a,out ≤ 100 mm is the packaging limit (lower cavity floor z = −102, 2 mm oil clearance). Rev A geometry is evaluated on the Rev B base a.

**Recommended reverse parameters (best packaging-feasible):** spur m = 4.0 mm, α = 25°, z_cs / z_id / z_out = **21 / 19 / 47**, b = **46 mm**, a₁ = 80.00 mm, a₂ = 132.00 mm, idler centre (**y = −110.45, z = +72.28 mm**), r_a,out = 98.0 mm, ratio −3.615 (−0.53 %), idler tip clearance to roof 3.7 mm (tight — requires a roof relief or +1 mm cavity height). **Result: S_H = 0.78 / 0.92, S_F = 1.20 / 1.23 → FAIL.** Honest statement of what still fails and why:

- The reverse train is contact-limited. To reach S_H = 1.2 at 525 N·m the CS–idler mesh would need b ≈ **109 mm** (axial space does not exist) or a CS pinion pitch diameter d_cs ≈ 110–120 mm (z_out ≈ 62–67 at m 4 → r_a ≈ 128–138 mm, impossible in this housing).
- Contact-limited torque capacity of the recommended reverse set is **T_cap ≈ 222 N·m** (bending-limited 448 N·m). At the rated 350 N·m the contact safety is only S_H ≈ 0.78·√(525/350) = 0.96 (< 1.0) — the reverse train is under-designed even at rated torque, as the audited report already found (0.84/0.78 in its convention).
- Material/heat-treatment cannot close it: σ_Hlim = 1650 MPa (ME, case-carburized, shot-peened) is already the highest ISO 6336-5 class; nitriding/induction hardening would be lower. Helical reverse is not viable on a sliding idler (axial thrust). **The reverse train needs an architectural change** (e.g. a separate larger-centre-distance reverse stage, or a two-stage/relay reverse, or accepting a much lower reverse torque rating of ≈ 150 N·m for S_H = 1.2). Alternatively a limited-life justification (Z_NT > 1 for the 0.5 % reverse duty) can be made only with a measured reverse load spectrum — not available, **NOT CLAIMED**.

### 1.6 Packaging consequences of m_n = 4.0, a = 144.728 mm (housing rebuild required)

| Item | Rev A (a = 126.637) | Rev B option 1 (a = 144.728) | Required change |
|---|---|---|---|
| CS axis | y = −126.637 | y = **−144.728** | CS bearing bores (30207→30208, Ø80.6) relocated −18.09 mm in both walls; CS front/rear wall pockets enlarged |
| Output 1st gear tip radius | 91.03 mm | **104.03 mm** | floor clear 102−104.03 = **−2.03 mm** → sump floor to z ≤ −110 (recommend −112, outer bottom −120) |
| CS 5th gear tip radius (z45) | 87.30 mm | **99.78 mm** | CS gear y_min = −244.50 → interior left wall ≤ −250, outer block ≤ −260 (from −225 / −232) |
| CS input gear z42 tip radius | 81.70 | 93.39 | y_min −238.1 → covered by the left-wall widening |
| Reverse idler centre | (−93.85, +57.86) | (−110.45, +72.28) | idler pin bore, support rib, pin boss and neutral pocket relocated; idler tip 3.7 mm below roof |
| Gear stations | 45 / 153 / 215 / 307.5 / 353 / 395 / 451 | 45 / **154** / **217** / **310** / 353 / **396** / 451 | axial re-spacing (+1 / +2 / +2.5 / +1 mm) so the wider faces (50/44/38/36) clear the dog rings and blocking rings; hub 1/2 +3 mm if the 2nd dog ring is shifted |
| Output shaft | D40 seats / D46 spline seats | D55 seats / D58 hub seats / D70 reverse seat | see §2 (with the second bulkhead: 5th gear b = 30, reverse stage +4.5 mm to 455.5) |
| Mass / size | 685 × 468 × 377 mm envelope | + ~18 mm width, + ~10 mm depth, larger gears | housing, shafts, gears, idler, synchronizer hubs all need Rev B models |

---

## 2. Shaft deflection (limit 0.10 mm at the active gear mesh)

Model: stepped EI Euler–Bernoulli beam FE (`closure_calcs.json:shafts_validation`, `revB_shafts`). Rev A loads at 525 N·m, 1st gear: input pinion F_t 10,843 / F_r 4,200 / F_a 3,946 N, M_z = 191,000 N·mm at x = 45; output gear F_t 21,685 / F_r 8,399 / F_a 7,893 N, M_z = 690,900 N·mm at x = 307.5. Rev B loads: F_t 9,487 / 3,674 / 3,453 N at x = 45; output F_t 18,975 / F_r 7,350 / F_a 6,906 N, M_z = 690,800 N·mm at x = 310.

**Input / output coupling.** The pilot needle at x = 80 couples the input shaft (supported at the 7207, x = 0) to the output nose. Modelled as an internal link: the input shaft is a simply supported beam 0–80 carrying its gear load and delivering the pilot reaction (Rev A: R_0 = 4,776 N, pilot = **7,731 N**; Rev A report's continuous-beam model gave 2,071 N / 9,817 N — the continuous model transmits moment across the pilot and is optimistic for the 7207; Rev B: R_0 = **4,224 N**, pilot = **6,952 N** in every forward gear). The output shaft carries its gear load plus the pilot force at x = 80.

**Rev A claimed vs exact (1st gear):**

| | Stress_Report (virtual work, |dy|+|dz|) | exact FE, Stress_Report profile | exact FE, CAD-faithful profile |
|---|---:|---:|---:|
| Output @ 1st (x = 307.5) | 1.596 mm | 1.080 mm (wy −0.370, wz −1.015) | **1.2835 mm** |
| CS @ 1st (x = 307.5) | 0.450 mm | 0.294 mm | **0.4994 mm** (core D50, not the assumed D55/D60 necks) |
| Input @ gear (x = 45) | 0.0009 mm | — | < 0.01 mm (pilot bend, no effect on the input mesh) |

The report values are conservative by 1.3–1.5×; the CAD-faithful shafts are actually worse than the report model for the CS and slightly better for the output. **Conclusion unchanged: 5–13× over the 0.10 mm limit.**

**Rev B shaft changes (proposal).** Output shaft: free-gear needle seats D40 → **D55** (needle K55x63x20; gear bore D63 — limited by the dog-ring root D72, which leaves 4.5 mm radial wall; D65 seats are NOT admissible because the needle OD 73 exceeds the dog-ring root), sync-hub seats D46 8-lug → **D58** (wall at dog root 7 mm), reverse gear seat D46 → **D70**, rear bearing journal D40 → **D50** (32010 X, 50×80×20; C 65 kN ASSUMED), seal journal D38 → D45 (45×62×8), flange spline D35 → D42; between-seat sections D58–D70 limited by hub bore D58 (assembly over the shaft). CS: journals D35 → **D40** (2× 30208, 40×80×19.75), core D50 → **D60**, integral gears as m_n 4.0 (roots 168.8 / 147.5 / 117.7 / 79.4 / 181.6 / 74.0 mm). Bearing span: pilot x = 80 and rear bearing x = 505 unchanged (rear wall 495–522 with seal at 515–523 leaves only 20 mm for the bearing). **Two internal bulkhead supports** are introduced in the only two axial gaps of both shafts: **x = 183** (between 3rd gear at 134–172 and 2nd gear at 195–239: 173–195 = 22 mm) and **x = 421.5** (between 5th and reverse: with 5th gear b 36 → 30 mm (teeth 381–411) and reverse stage moved +4.5 mm to station 455.5 (teeth 432.5–478.5) the gap is 411–432.5 = 21.5 mm). Bearings: K55x63x20 / K60x68x20 needle cages at x = 183; NU1011 (55×90×18, C 70 kN) / NU1012 (60×95×18, C 80 kN) at x = 421.5, in a split bulkhead web cast into both casing halves with line-bored seats and matching dowels; journals induction-hardened 58–62 HRC (needle raceways) or ground (roller bearings).

**Before / after (design torque 525 N·m, total deflection at the active gear mesh):**

| Gear (x mm) | Rev A report | Rev A exact (CAD) | Rev B diameters only | Rev B + bulkhead x = 183 | **Rev B + bulkheads 183 & 421.5** | Limit | Verdict Rev B |
|---|---:|---:|---:|---:|---:|---:|---|
| Output — 1st (310) | 1.596 | 1.2835 (307.5) | 0.3278 | 0.1833 | **0.0433** | 0.10 | **PASS** |
| Output — 2nd (217) | 0.920 | — | 0.1921 | 0.0433 | **0.0220** | 0.10 | **PASS** |
| Output — 3rd (154) | 0.365 | — | 0.0758 | 0.0237 | **0.0154** | 0.10 | **PASS** |
| Output — 5th (396) | 0.464 | — | 0.0850 | 0.0857 | **0.0028** | 0.10 | **PASS** |
| Output — Reverse (451) | 0.334 | — | 0.0627 | 0.0598 | **0.0005** | 0.10 | **PASS** |
| CS — 1st (310) | 0.450 | 0.4994 (307.5) | 0.2034 | 0.0357 | **0.0110** | 0.10 | **PASS** |
| CS — 2nd (217) | 0.310 | — | 0.1300 | 0.0046 | **0.0029** | 0.10 | **PASS** |
| CS — 3rd (154) | 0.189 | — | 0.0745 | 0.0023 | **0.0020** | 0.10 | **PASS** |
| CS — 5th (396) | 0.115 | — | 0.0463 | 0.0158 | **0.0008** | 0.10 | **PASS** |
| CS — Reverse (451) | 0.070 | — | 0.0419 | 0.0150 | **0.0008** | 0.10 | **PASS** |

(For orientation: the earlier candidate of D65/D58 seats + one bulkhead would give 0.111 mm for the output in 1st — still above 0.10 — and is in any case inadmissible against the D72 dog-ring root; one bulkhead at 183 with admissible diameters gives 0.183 mm, still FAIL. **Two bulkheads are required.**)

**Output shaft stress, Rev B (1st gear design torque, T = 1.898×10⁶ N·mm; σ_eq = √(σ_b² + 3τ²) vs allowable 500 MPa):** 1st gear seat D55: M = 1.881×10⁶ N·mm → σ_b 115.2 MPa, τ 58.1 MPa, **σ_eq 152.9 MPa, SF 3.27** (Rev A D40: 491.6 MPa, SF 1.02); hub 5 seat 114.5 MPa (SF 4.37); 5th seat 124.9 (4.0); bulkhead-2 journal 122.4 (4.08); reverse seat D70 59.5 (8.4); rear bearing journal D50 175.0 MPa (SF 2.86); hub 1/2 seat 73.4 MPa (6.81).

**Bulkhead reaction loads (rigid-support upper bound, B-08):** output at x = 183: 5.5–11.4 kN (max Reverse 11.39); output at x = 421.5: **8.4 kN (1st) … 32.3 kN (1st)** — max **32.30 kN in 1st**, 22.7 kN Reverse, 18.4 kN 5th; CS at 183: 3.2–12.6 kN; CS at 421.5: max 19.26 kN (1st). These high second-bulkhead reactions (caused by the overhang pilot force plus the short 83.5 mm end span) are the reason a roller bearing rather than a needle cage is required at x = 421.5; with housing flexibility the load would shed toward x = 183/505.

---

## 3. Bearings: arrangement and life (target L10h ≥ 2000 h)

**Arrangement proposal.**
- **Input front: paired 7207-BECBP in back-to-back (DB)** (2 × 35×72×17; x = −7 and +10, front wall −30…+15 → pocket widened to 34 mm, second bearing 3 mm into the cavity, input gear starts at 23). Pair C = 2^0.7·43 = **69.9 kN**, C0 = 63 kN. This closes the Rev A design gap (single 7207 could react thrust in one direction only; overrun reverses F_a).
- **Output rear: single 32010 X** (50×80×20; C 65 kN, C0 72 kN ASSUMED) in the wall pocket 495–515 (seal 45×62×8 at 515–523), taking the forward-gear thrust (F_a = 3,223–6,906 N). The **overrun (engine-braking) thrust**, which reverses, is reacted at the **output nose end face against the input bore bottom** (D20/D26 annulus 217 mm²; 6.9 kN → 32 MPa; insert a hardened 1 mm thrust washer, e.g. 20–26 × 1, 60 HRC) and transferred to the paired 7207. (A bidirectional output location by a second TRB would need 40–43 mm of axial space, which the rear wall/seal layout does not provide without moving the seal into the cover.)
- **CS: 2 × 30208** (40×80×19.75; C 75 kN) in the conventional opposing (O) arrangement at x = 0 and 505 → bidirectional location; journals D40.
- **Bulkhead supports:** output K55x63x20 at x = 183 and NU1011 at x = 421.5; CS K60x68x20 at x = 183 and NU1012 at x = 421.5 (needle cages on induction-hardened journals; roller bearings on ground journals).
- Free gears: K55x63x20 (4 off) on D55 seats; reverse idler: K25x33x20 on D25 pin (unchanged); pilot: K20x26x17 (unchanged).

**Loads (design torque)** — from the FE: pilot 6,952 N (all gears); 7207 R_0 4,224 N (all gears), F_a = 3,453 N forward (+F_a,out overrun); output rear R_505 = 12.72 kN (1st), 6.91 (2nd), 3.16 (3rd), 4.97 (5th), 4.07 kN (Reverse); output bulkhead 183: 8.40 / 5.70 / 5.55 / 11.08 / 11.39 kN; output bulkhead 421.5: 32.30 / 15.34 / 6.95 / 18.36 / 22.73 kN; CS R_0: 8.37 / 7.90 / 6.01 / 6.77 / 7.73 kN; CS R_183: 12.60 / 9.42 / 9.47 / 4.85 / 3.18 kN; CS R_421.5: 19.26 / 6.13 / 2.48 / 11.49 / 15.28 kN; CS R_505: 7.54 / 2.76 / 1.13 / 2.30 / 7.09 kN. Axial net on CS = F_a,g − F_a,in: +3,453 (1st), +1,381 (2nd), +467 (3rd), −230 (5th), −3,453 N (Reverse).

**Life results (p = 3 ball, 10/3 roller; P from the standard X/Y factors; L10h = (C/P)^p·10⁶/(60n); duty-mixed as B-06):**

| Bearing | C/C0 kN (ASSUMED) | P at design (1st / 5th / Rev) N | L10h design (1st / 5th / Rev) h | **Mixed life h** | Verdict |
|---|---|---|---:|---:|---:|---|
| 7207 pair (input, DB) | 69.9 / 63 | 4,224 / 4,224 / 4,224 | 11,601 / 11,601 / 11,601 | **569,492** | **PASS** |
| 7207 pair, overrun (F_a,in+F_a,out) | 69.9 / 63 | 7,383 / 5,284 / 4,224 | 2,172 / 5,926 / 11,601 | **254,067** | **PASS** |
| Pilot K20x26x17 | 18.5 / 27 | 6,952 | 93 / 317 / 53 | **17,547** | **PASS** (static s0 = 3.88) |
| Output rear 32010 X | 65 / 72 | 14,759 / 6,501 / 4,073 | 1,298 / 4,558 / 95,390 | **323,056** | **PASS** (s0 1st = 5.7) |
| Output bulkhead 183 K55x63x20 | 29 / 60 | 8,399 / 11,084 / 11,390 | 577 / 52 / 210 | **5,686** | **PASS** |
| Output bulkhead 422 NU1011 | 70 / 90 | 32,297 / 18,359 / 22,726 | 122 / 183 / 396 | **18,948** | **PASS** |
| CS front 30208 | 75 / 80 | 8,371 / 6,766 / 7,733 | 6,188 / 12,582 / 8,057 | **888,737** | **PASS** |
| CS rear 30208 | 75 / 80 | 12,727 / 4,671 / 12,226 | 1,531 / 43,250 / 1,750 | **1,578,296** | **PASS** |
| CS bulkhead 183 K60x68x20 | 32 / 68 | 12,596 / 4,852 / 3,184 | 93 / 2,228 / 9,078 | **37,046** | **PASS** |
| CS bulkhead 422 NU1012 | 80 / 100 | 19,264 / 11,494 / 15,282 | 477 / 2,666 / 1,032 | **246,729** | **PASS** |
| Free-gear needles K55x63x20 (1st/2nd/3rd/5th) | 29 / 60 | 21,488 / 15,042 / 12,196 / 10,028 | 25 / 47 / 62 / 73 | **3,180** (hypothetical continuous rotation) | **PASS** duty-mixed; static s0 = 2.79 / 3.99 / 4.92 / 5.98 |
| Reverse idler K25x33x20 | 27 / 40 | F = 12,511 N at 3,641 rpm | 59 | 59 (0.5 % duty → negligible damage) | **PASS** static s0 = 3.20 |

**Notes.** (1) All values rest on **ASSUMED catalogue C/C0** (B-05): a −20 % C reduces life by (0.8)^3.33 = 0.48 → the tightest bearing (K55x63x20 at 183, 5,686 h; free-gear needles 3,180 h) still stays above 2000 h, but the 422 bulkhead bearings (18,948 h) and CS 183 (37,046 h) have ample margin. (2) The 422 reactions are rigid-support upper bounds (B-08); a flexible bulkhead lowers them. (3) The pilot needle at 29–36 h in the Rev A continuous-design check becomes 93 h (1st) at 525 N·m and 17,547 h mixed in Rev B because the pilot load drops from 9.8–13.1 kN to 6.95 kN — still the weakest bearing at continuous design torque, acceptable only on the assumed duty cycle. (4) Free-gear needles are effectively stationary relative to the shaft when the gear is engaged (s0 governs); the 3,180 h value is the conservative "always rotating at engaged speed" case. (5) Verify needle raceway hardness ≥ 58 HRC and roughness (hardware notes).

---

## 4. Reverse output gear fixing — 8-lug spline (Rev A CAD / A.1) vs keyway

Rev A.1 CAD (unchanged from Rev A): reverse output gear S5M-115 has bore D46 H7 with **8 internal lugs 5.6 mm wide × 2.8 mm radial height** (r 20.2…23.0), engaging 8 grooves 5.6 mm wide cut to r 19.8 in the D46 (Ø49 outside) output shaft seat over **L = 40 mm**, at 22.5° + 45°k; the same detail is used on the three synchronizer hubs (Rev A D46 seats).

Calculation at T = **1,908,173 N·mm** (reverse design torque):

| Check | Formula | Inputs | Result | Allowable (18CrNiMo7-6, R_p0.2 800 MPa ASSUMED) | SF | Verdict |
|---|---|---|---:|---:|---:|---|
| Lug bearing pressure | p = (T/r_m)/(8·L·h) | r_m = (20.2+23.0)/2 = 21.6 mm; F_t = 88,341 N; per lug 11,043 N; L 40; h = 2.8 mm | **98.6 MPa** | p_allow = 0.8·800/1.5 = 427 MPa | **4.33** | **PASS** |
| Lug shear at root | τ = (T/r_m)/(8·L·w); ×1.5 parabolic | w = 5.6 mm; A = 224 mm²/lug | 49.3 MPa avg, **73.9 MPa max** | τ_allow = 0.577·800/1.5 = 308 MPa | **4.16** | **PASS** |
| Shaft tooth shear at groove root | τ = (T/r_m)/(8·L·w_sh) | r 19.8; pitch 15.55 mm; w_sh 9.95 mm | **27.7 MPa** | 308 MPa (42CrMo4) | 11.1 | **PASS** |
| Static equivalent | — | — | — | — | — | no yielding |

**Keyway comparison (single DIN 6885 A key 14×9, d = 46, L = 40, t_2 = 3.8 mm):** F_t = T/23 = 82,964 N → bearing pressure **p = 545.8 MPa** (SF 0.78 vs 427 MPa) and shear τ = 148.2 MPa. The earlier report's **697 MPa** (S-46, 14×9×32 key at d45, T = 1.898×10⁶) is consistent with this (shorter key, smaller radius): **the keyway failure is confirmed and is resolved by the 8-lug spline, which lowers the bearing pressure by a factor 5.5 (545.8 → 98.6 MPa) and adds 8 shear planes.** Verdict: **spline PASS (SF 4.3 bearing / 4.2 shear)**; hub 1/2 spline carries 1.898×10⁶ N·mm (same capacity, p 98.1 MPa).

**Recommendation for Rev B.** Keep the 8-lug straight spline geometry on the D46 seats for Rev A/A.1 (already modelled); for Rev B with enlarged seats (hubs D58, reverse gear D70) the same 8-lug form scales to SF > 5, or adopt a **DIN 5480 involute spline** (e.g. N 58×2×30×26×9H for hubs and N 70×2×34×30×9H for the reverse gear per DIN 5480-2) if interchangeability/centring or a standard cutter is preferred; the involute spline removes the straight-sided flank-clearance assumption (B-09) and is the recommended production solution. Note the straight-sided lugs need a defined fit (currently 0.2 mm flank clearance assumed, dedicated lugs at 22.5°+45k).

---

## 5. Selector rail

Rev A CAD: 4 rails Ø12 (1_2, 3_4, 5: x = 15…515; Reverse: 55…555), rail axis z = 100 (inside the **upper cover**, z 0…128); **only two support bores exist**: front x = −31…+16 and rear x = 494…540 (`rail_bores` in `tmt_parts_housing.py`) → **free span 478 mm** between support bore ends. The 150 mm boss span assumed in the audited report does not exist in the CAD. Forks at x = 110 (3_4), 260 (1_2, plus shift lug), 353 (5) and 500 (Reverse) guide the rail only through the shift sleeves, which cannot be counted as supports.

F = 1000 N, E = 206,000 MPa, δ = F·a²b²/(3EIL) or FL³/(48EI), σ = M/W, M = F·a·b/L or FL/4:

| Case | I mm⁴ | Span / load position | δ mm | σ MPa | Verdict (0.10 mm / 500 MPa) |
|---|---:|---|---:|---:|---|
| Rev A as-built Ø12, free span 478 | 1017.9 | load mid-span (a = b = 239) | **10.84** | **704** | **FAIL** (deflection 108×, stress 1.4×) |
| Rev A as-built, load at fork 353 | 1017.9 | a 337 / b 141 | **7.51** | 442 | **FAIL** |
| Rev A as-built, load at fork 110 | 1017.9 | a 94 / b 384 | **4.33** | 281 | **FAIL** |
| Ø12, span 150 (report assumption) | 1017.9 | — | 0.335 | 221 | FAIL |
| Ø12, span 100 | 1017.9 | — | 0.0994 | 147 | borderline PASS |
| Ø12, span 90 | 1017.9 | — | 0.0724 | 133 | PASS |
| Ø14, span 150 | 1885.7 | — | 0.181 | 162 | FAIL |
| Ø14, span 105 | 1885.7 | — | **0.0621** | 116 | **PASS** |
| Ø14, span 100 | 1885.7 | — | 0.0536 | 111 | PASS |

**Rev B recommendation (two equivalent options):**
1. **Ø12 rails unchanged + 6 cast support bosses** in the upper cover at x ≈ 16, 90, 180, 270, 360, 450, 494 → maximum span 90 mm → δ = **0.072 mm**, σ = 133 MPa (SF 3.8). Bosses must avoid the detent ball/spring stations (x = 170, 350; z = 108/116) → shift to x = 16, 85, 150, 235, 320, 405, 494 (spans 69/65/85/85/85/89/… → max 89 mm → δ = 0.070 mm).
2. **Ø14 rails + 4 support bosses** at x = 105, 205, 310, 410 (boss D24, bores Ø14.3; spans 89 / 100 / 105 / 100 / 84) → **δ = 0.062 mm, σ = 97.4 MPa (M = 26,250 N·mm, W = 269.4 mm³, SF 5.1)**, and higher rail buckling/column stiffness for the reverse lockout. Boss positions clear the detent stations (170, 350) and the shift lug (247–273 at x = 260 → boss at 205 and 310 clear).

Either option gives **PASS**; option 2 is recommended (retains 0.10 mm at a 105 mm span with margin 38 %, and stiffens the reverse rail for the 49 mm travel). The bosses are webs from the top wall (z 118–128) down to D24 bosses around the rails at z = 100 — entirely within the upper cover, so no split-line complication; fork travel must be re-checked for the added bosses (forks at 110, 260, 353, 500 vs bosses 105, 205, 310, 410 → fork 3/4 at 110 is 5 mm from boss 105 — move the first boss to 95 or 125; check fork body clearance ±14 mm around fork_x → boss at 95 is 15 mm from fork 3/4 centre; acceptable, verify in CAD).

---

## 6. Bearing-life / other Rev A checks not repeated

The audited `Torque_Report.md`, `Stress_Report.md` (S-01…S-46: dogs, fork, idler pin, bolts, housing bolts, gasket) and `Selector_Synchronizer_Design.md` results remain valid for Rev A.1 because none of the items they cover changed (the Rev A.1 edits were clearances: sleeve/rail travel 8.8 mm, reverse thrust washers moved to X = 522.3/524.0, fork arms raised, housing relief bores). Their PASS verdicts are not repeated here.

---

## 7. Concluding table — blocking items

| # | Blocking item (QA / Stress_Report) | Rev A result (525 N·m) | Rev B recommendation | Rev B recalculated result | Verdict | CAD rebuild required |
|---|---|---|---|---|---|---|
| 1 | 1st gear contact & bending (S-02) | S_H 1.07, S_F 1.33 (report 0.97 / 0.89) **FAIL** | m_n 4.0, a 144.728, 1st b 50 mm, ME material | **S_H 1.27, S_F 1.88** (MQ 1.15 / 1.62) | **PASS** (ME only; margin 5.6 % on S_H) | Yes — gears, CS, shafts, housing |
| 2 | 2nd / 3rd / 5th / input gears | PASS (S_H 1.25–1.39) | m_n 4.0, b 44 / 38 / 36 / 40 | 2nd 1.48/2.29; 3rd 1.49/2.34; 5th 1.47/2.47; input 1.56/2.66 | **PASS** | Yes |
| 3 | Reverse gear train (S-06/S-07) | S_H 0.62 / 0.73, S_F 0.78 / 0.80 **FAIL** | spur m 4.0, z 21/19/47, b 46, a₁ 80 / a₂ 132, idler (−110.45, +72.28); still contact-limited | **S_H 0.78 / 0.92, S_F 1.20 / 1.23** (T_cap 222 N·m; b_req 109 mm) | **FAIL — architectural change required** (separate reverse stage or reduced rating) | Yes, if the recommended geometry is adopted |
| 4 | Output shaft deflection in 1st (and 2nd/3rd/5th/Rev) | 1.596 mm report (1.284 exact CAD) **FAIL** | D55 seats / D58 hubs / D70 reverse / D50 rear journal + bulkheads at 183 & 421.5 | **0.043 mm (1st)**, 0.022 / 0.015 / 0.003 / 0.0005 mm | **PASS** (0.10 mm) | Yes — shaft, gears, housing bulkheads, bearings |
| 5 | Countershaft deflection | 0.450 mm report (0.499 exact CAD) **FAIL** | D60 core, D40 journals, 30208 pair + bulkheads 183 & 421.5 | **0.011 mm (1st)**, 0.003–0.0008 mm | **PASS** | Yes |
| 6 | Reverse gear key fixing | Key 697 MPa FAIL (recomputed 546 MPa) | 8-lug spline already in CAD/A.1; Ø58/Ø70 seats in Rev B or DIN 5480 | **p 98.6 MPa SF 4.33; τ 73.9 MPa SF 4.16** | **PASS** (already resolved in Rev A.1 CAD) | No for Rev A.1; yes with Rev B seats |
| 7 | Axial location (single 7207, single 30208) | Only one direction each **FAIL (design gap)** | 7207-BECBP DB pair; output 32010 X + nose thrust washer to pair; CS 30208 O pair | 7207 pair mixed 569,492 h (overrun 254,067 h); thrust 6.9 kN → 32 MPa on nose washer | **PASS** | Yes — front wall pocket, nose washer |
| 8 | Bearing life at design / duty | 30207 rear 96–628 h; 30208 361–1072 h; pilot 29–36 h continuous; mixed PASS on ASSUMED duty | 30208 CS pair, 32010 X, paired 7207, bulkhead bearings; duty-mixed | Mixed 5,686–1.58×10⁶ h; pilot 17,547 h; **all ≥ 2000 h** on ASSUMED C/duty | **PASS (ASSUMED)** | Yes |
| 9 | Selector rail deflection | 0.34 mm at assumed 150 mm span FAIL; **CAD free span 478 mm → 10.84 mm, 704 MPa** | Ø14 rails + bosses at 105/205/310/410 (or Ø12 + bosses ≤ 90 mm) | **0.062 mm, 97.4 MPa** (SF 5.1) | **PASS** | Yes — upper cover bosses, rails |
| 10 | Output shaft combined stress (1st) | 491.6 MPa, SF 1.02 marginal | D55 seat / D50 journal | 152.9 MPa SF 3.27 (journal 175.0 MPa SF 2.86) | **PASS** | Yes |
| 11 | FEA (mandatory gate) | NOT RUN | Run Inventor Stress Analysis on Rev B copies: 1st-gear loaded output/CS shafts with bulkheads and gear-root fillets, reverse idler pin, bulkhead web; converge, check reactions | **NOT CHECKED** | **NOT CHECKED** | — (requires Rev B models) |
| 12 | Fatigue, housing strength/stiffness, thermal | NOT CHECKED | Load spectrum + fatigue (gear/shaft/bearing), housing FEA | **NOT CHECKED** | **NOT CHECKED** | — |

**Overall verdict of this closure study: CONDITIONAL — Rev B proposal closes the forward gear trains, shaft deflection, shaft stress, spline and rail items, but (i) the reverse gear train still fails at 525 N·m and needs an architectural change, (ii) all bearing lives rest on ASSUMED catalogue ratings and an ASSUMED duty cycle, (iii) FEA and fatigue are NOT CHECKED. The delivered CAD remains Rev A.1 and the design-release verdict therefore remains NO-GO until Rev B is implemented in CAD, re-analysed and FEA-verified.**
