# S5M 5-Speed Manual Transmission — Rev A.3 Analysis Closure

**Date:** 2026-12-23 (snapshot 21:09) · **Analyst:** design & analysis engineer (closure phase) · **Delivered CAD:** Rev A.2 package with the Rev A.3 hardware/housing edits in progress on disk (BOM.csv read at 20:53, build scripts at 20:41–21:07; pin/pad lines re-checked at 21:09 — unchanged).
**Scope (read-only):** `tmt_params.py`, `tmt_parts_selector.py`, `tmt_parts_gears.py`, `tmt_parts_housing.py`, `tmt_parts_shafts.py`, `tmt_main_build*.py`, `Stress_Report.md`, `RevB_Design_Closure_Report.md`, `Analysis_Closure_Summary.md`, `Fastener_Stack_Check.md`, `Interference_Report_Addendum.md`, `work/analysis/revb_closure.py`, `work/analysis/revb_results.json`, `00_Design_Basis/BOM.csv`, `Assumption_Register.csv`, `work/hardware/*`. **No Autodesk Inventor / COM, no CAD, Excel or BOM edits.**

> **Post-snapshot reconciliation note (added after QA_RevA3_Report A3-03):** this analysis was computed at snapshot 21:09, before the last Rev A.3 CAD conformance edits. Final CAD status: `S5M-122` pin = D25 X 415..522 + D20 X 522..535 (old D25-to-528 and front stub 408..415 removed); upper cover has D46.2 washer recess X 520.9..525.8; the two S5M-123 washers sit in that recess. Section 1.5 flags P-1, P-2, P-3 and P-4 were therefore fixed in CAD and re-tested to 0.0 mm3 (`interference_revA3_main_results.json`, 36/36 PASS); P-5 (axial retention feature) remains open. The pin strength/deflection results in sections 1.1-1.4 (F 17,359 N, sigma_eq 802 MPa, SF 0.63, delta 0.513 mm, ceiling ~102 N.m) are unchanged by those removals: the cantilever root remains X=522 with D25 section and load at X=451.5. BOM `Material_Spec` for S5M-409/410/411/412/420 and the S5M-412/415/416 descriptions were corrected to class 8.8 / modelled material at 21:56 (after BOM.csv was read at 20:53 for section 3).

**Recomputation:** `work/analysis/revA3/revA3_closure.py` -> `work/analysis/revA3/revA3_results.json` (all numbers below are in the JSON). Units: mm, N, N.mm, MPa, deg; torque reported in N.m.

**Criterion used throughout:** design torque T_des = 350 N.m x K_A 1.5 = **525 N.m** input (T_CS = 848.08 N.m, T_out = 1908.17 N.m reverse); rated 350 N.m shown for reference. Gear criterion S_H >= 1.2, S_F >= 1.4, 18CrNiMo7-6 ME (1650 / 500 MPa), Z_LZVR = Y_R = 0.95, Y_ST = 2.0. Pin: allowable 500 MPa (42CrMo4 Re 750 / 1.5, A-22) with deflection limit 0.10 mm and slope 0.001 rad (A-23). Housing bearing: p_allow = 0.8 Rp0.2 / 1.5 = 85.3 MPa with **Rp0.2 = 160 MPa (ASSUMED, new A-30)**; sensitivity 100 MPa (0.8 Rm 250 / 2).

---

## 1. Reverse idler pin S5M-122 — cantilever re-check (CAD Rev A.2/A.3)

### 1.1 Geometry taken from the build scripts (exact)

| Item | Value | Source |
|---|---|---|
| Pin S5M-122 | D25 body X 415..528 (113 mm); D20 front stub 408..415 (7 mm); D20 rear stub 528..535 (7 mm); overall 408..535 (127 mm); **solid** | `tmt_parts_selector.py` lines 93-95 |
| Pin root plane | Upper-cover pad front face **X = 522** | `tmt_parts_housing.py` lines 197-199 |
| Upper-cover support | `Idler_Support_Pad` X 522..537 (15 mm), Y -140..-78, Z 15..100; `Idler_Pin_RearBoss` D40 X 522..537; `Bore_IdlerPin_D20.2` X 410..540; `Idler_Park_Pocket_D74` X 494..521.2 | lines 197-200 |
| Idler S5M-121 | Neutral X 463..521 (teeth 481..521, hub 463..482); **engaged X 414..472** (teeth 432..472, hub discs 414..419 / 427..433, fork groove 419..427, bore D33 H7); travel 49 mm | `tmt_parts_gears.py` 90-106; `tmt_params.py`; `State_Reverse` (REV_IDLER = -49) |
| Needle K25x33x20 (25/33 x 20) | Neutral X 491..511; **engaged X 442..462** (mid-plane 452) | `tmt_main_build_bc.py` (`BRGPOS_NEEDLE_IDLER = -(491 + X_Idler)`) |
| Tooth mesh planes | CS rev z20 and output rev z45: station 451, b 40 -> **X 431..471**; idler teeth engaged 432..472 -> load resultant mid-plane **X_load = 451.5** | `tmt_params.py` ST_REVERSE = 451, REV_B = 40 |
| Cylinder (rear-wall) support | Bore D20.2 passes through the pad 522..537 only (the rear wall 495..522 is cleared by the D74 pocket; no lower-casing material at Z = +57.9) | lines 140, 197-200 |
| Thrust washers S5M-123 | X 522.3..523.8 and 524.0..525.5, OD45 / ID25.4 | `tmt_build_subs.py`, `tmt_main_build.py` |

**Load arm:** a = 522 - 451.5 = **70.5 mm** (sensitivity in 1.4: station 451 -> 71.0; idler tooth mid 452 -> 70.0; if the pad were relieved so that the root sits at the D25 end X = 528 -> 76.5).

### 1.2 Mesh forces on the idler (spur m 3.5, alpha 25 deg, 20/18/45)

Idler axis at (Y, Z) = (-93.85, +57.855); CS axis (-126.637, 0); output axis (0, 0); a1 = 66.5 mm, a2 = 110.25 mm. For a free idler the two tangential forces are equal (Ft1 = 2 T_CS / d_cs, Ft2 = 2 T_id / d_id = Ft1) and the radial components push away from each gear centre:

- F1 (CS -> idler) = -Ft1 t1 + Fr1 e1 ; F2 (idler driven by output reaction) = -Ft2 t2 - Fr2 e2 ; **F_pin = -(F1 + F2)** with e1 = (I - C)/a1, e2 = (O - I)/a2, t = (-e_z, e_y).

| Quantity | T_des = 525 N.m | T_rated = 350 N.m |
|---|---:|---:|
| T_CS / T_id (N.m) | 848.08 / 763.27 | 565.38 / 508.85 |
| Ft = 2 T_CS / d_cs (N), d_cs = 70 | 24,230.8 | 16,153.8 |
| Fr = Ft tan 25 deg (N) | 11,299.0 | 7,532.7 |
| Fn = Ft / cos 25 deg (N) | 26,735.7 | 17,823.8 |
| F1 vector (Y, Z) N | (26,652, -2,117) | scaling 2/3 |
| F2 vector (Y, Z) N | (-22,334, -14,697) | scaling 2/3 |
| **Resultant pin load F_pin (N)** | **17,359.2** (dir 0.249, -0.969) | **11,572.8** |
| Check vs audited S-38/S-41: 17,359 N | **match** | — |

### 1.3 Cantilever check (root at pad face X = 522, D25 solid section, arm 70.5 mm)

Section: I = pi d^4/64 = 19,174.8 mm^4; W = pi d^3/32 = 1,534.0 mm^3; A = 490.9 mm^2. M = F_pin a; sigma_b = M/W; tau_max = 4F/(3A); sigma_eq = sqrt(sigma_b^2 + 3 tau^2); delta = F a^3/(3 E I); theta = F a^2/(2 E I), E = 206 GPa.

| Quantity | T_des 525 N.m | T_rated 350 N.m | Criterion / allowable | Verdict |
|---|---:|---:|---|---|
| F_pin (N) | 17,359.2 | 11,572.8 | — | — |
| M_root (N.mm) | 1,223,826 | 815,884 | — | — |
| sigma_b (MPa) | **797.8** | **531.9** | 500 MPa (Re 750 / 1.5) | **FAIL** (SF 0.63 / 0.94) |
| tau_max (MPa) | 47.2 | 31.4 | 288.5 MPa | PASS (not governing) |
| sigma_eq (MPa) | **802.0** | **534.7** | 500 MPa | **FAIL** (SF 0.62 / 0.935) |
| SF vs Re 750 (first yield) | **0.94** | 1.41 | >= 1.0 static | **FAIL at design torque** |
| Deflection at load (mm) | **0.513** | **0.342** | 0.10 mm (A-23) | **FAIL (5.1x / 3.4x)** |
| Slope at load / idler mid-plane (rad) | **0.01092 (0.626 deg)** | 0.00728 (0.417 deg) | 0.001 rad (A-23) | **FAIL (10.9x)** |
| Deflection at 0.05 mm allowance | 10.3x over | 6.8x over | 0.05 mm | FAIL |
| Earlier straddle S-41 (L 100, a 31): M 371,309 N.mm, sigma 242.1 MPa, SF 2.07, delta 0.067 mm | — | — | — | now **3.30x the moment, SF 2.07 -> 0.63** |

FE cross-check (stepped-EI beam FE, fixed root at 522, D25 415..522 + D20 408..415, load at 451.5): delta = 0.51331 mm vs closed form 0.51331 mm (diff 1.5e-13 mm); tip 408: 0.988 mm agrees with the closed-form overhang.

**Deflection / slope along the pin** (s = 522 - X):

| Station | X | s | w (mm) | slope (rad) |
|---|---:|---:|---:|---:|
| Engaged idler rear tooth face | 472 | 50 | 0.296 | 0.0055 |
| Needle rear end | 462 | 60 | 0.400 | 0.0079 |
| Needle mid-plane / idler mid-plane | 452 | 70 | 0.508 | 0.01077 |
| Load mid-plane | 451.5 | 70.5 | 0.513 | 0.01092 |
| Needle front end | 442 | 80 | 0.617 | 0.01092 |
| Engaged idler front tooth face | 432 | 90 | 0.726 | 0.01092 |
| Pin D25 end / idler hub front | 415 / 414 | 107 / 108 | 0.912 / 0.923 | 0.01092 |
| Pin front tip | 408 | 114 | 0.988 | 0.01092 |

Idler tilt across the 40 mm tooth face = (0.726 - 0.296)/40 = **0.0108 rad (0.62 deg)** -> 0.43 mm misalignment across the face (needle cages accept ~0.001 rad; K_Hbeta = 1.20 assumed in the gear rating is already violated on top of the strength FAIL).

**Sensitivity of the root assumption:** arm 71.0 -> 803.5 MPa / 0.524 mm; arm 70.0 -> 792.2 MPa / 0.503 mm; root at the D25 end X = 528 (arm 76.5, if the pad were machined back) -> 865.7 MPa / 0.656 mm. The FAIL is insensitive to the exact root station.

### 1.4 Bearing pressure at the cantilever root in the AlSi10Mg boss

Bearing stress of a pin of diameter d in a bore of length L loaded at the bore mouth by shear F and moment M (linear distribution): p(x) = F/(dL) + 6M(x - L/2)/(dL^2) -> **p_max = F/(dL) + 6M/(dL^2)**.

| Case (d, L) | p_avg (MPa) | p_max linear (MPa) | p_allow 85.3 MPa | SF |
|---|---:|---:|---:|---:|
| C1 intended geometry: D25 ends at 522, D20 stub 522..535 in D20.2 x 15 bore -> L = 13, d = 20 | 66.8 | **2,239** | 85.3 | **0.04** |
| C2 hypothetical D25 bore through the full 15 mm pad | 46.3 | **1,352** | 85.3 | **0.06** |
| C3 as-modelled: only the D20 stub 528..535 (7 mm) in the bore, moment referred to X = 528 (M = 1,327,981 N.mm) | 124.0 | **8,254** | 85.3 | **0.01** |

- Even at 100 MPa (0.8 Rm 250 / 2) all cases fail by > 13x.
- Required bore length for p_max <= 85.3 MPa (same shear + moment, L = [F + sqrt(F^2 + 24 M p d)]/(2 p d)): **D20 stub 70.9 mm; D25 bore 62.9 mm** (65.1 mm at p = 100 MPa; 45.1 mm even at p = 200 MPa). The pad is 15 mm; behind it is air (the rear cover does not cover Y < -72). A 71 mm boss would be a 56 mm external protrusion and would still leave the pin bending stress FAIL.
- D20 stub shear: tau = 4F/(3A) = 73.7 MPa <= 288.5 MPa (not governing).

### 1.5 CAD conformance findings from the build-script coordinates (to verify in CAD)

None of these pairs is in the targeted interference matrix (`(REV_PIN, UPPER_COVER)` and `(REV_PIN, COUNTERSHAFT)` were never tested; `(REV_PIN, REV_WASHER_*)` only):

| ID | Predicted overlap | Volume | Consequence |
|---|---|---:|---|
| P-1 | Pin D25 body 522..528 (6 mm) inside the pad D20.2 bore 522..537: 2.4 mm radial interference | **~1,022 mm3** | pin cannot enter the bore as modelled; the D25 body must end at the pad face (X = 522) |
| P-2 | Pin front D20 stub 408..415 vs CS 5th gear z45 root cylinder (r 74.375, X 378..412): the idler axis is 66.5 mm from the CS axis, i.e. 7.9 mm inside the 5th-gear root circle; overlap 408..412 (lens 295 mm2 x 4 mm) | **~1,181 mm3** | the front stub has no support function and fouls the CS 5th gear |
| P-3 | Both S5M-123 washers (X 522.3..523.8, 524.0..525.5; r 12.7..22.5) inside the solid D40 boss / pad (r 10.1..20) | **~1,125 mm3 each (~2,250 total)** | washers are embedded in the new boss; relocate (e.g. into the D74 pocket floor) |
| P-4 | D74 park pocket 494..521.2 leaves a 0.8 mm web to the pad face 522 | — | thin wall; pocket should cut through to the bore counterbore |
| P-5 | No axial retention of the pin (shoulder face + press fit assumed only); the front D20 stub has no mating feature | — | add a threaded shoulder/nut, circlip or specified press fit |

Verdict for the pin: **FAIL** as a cantilever (stress, yield, deflection, slope and Al boss pressure all fail; even at 350 N.m rated sigma_b = 532 MPa > 500 MPa). The audited "PASS SF 2.07" is invalid after the internal rib was removed.

### 1.6 Recommended fix and minimum change that passes

| Option | Result | Verdict |
|---|---|---|
| Upsize solid pin at the same cantilever (arm 70.5) | d >= **29.2 mm** for sigma <= 500 MPa; d >= **37.6 mm** for delta <= 0.10 mm (44.8 mm for 0.05 mm); idler root 54.25 mm, bore 33 mm -> a 38 mm pin needs a >= 46 mm bore, 4.1 mm wall under the root | **NOT FEASIBLE** (deflection governs) |
| Longer engagement / threaded shoulder only | root stress and deflection independent of engagement; Al needs L = 63..71 mm | **NOT SUFFICIENT** (threaded shoulder needed only for axial retention) |
| Restrict reverse input torque | stress limit 329 N.m; delta <= 0.10 mm -> **102 N.m**; slope <= 0.001 rad -> **48 N.m** | **FAIL for service** (29 % / 14 % of rated) |
| **Restore front support (straddle)** | front support rear face must be at **X <= 412.8 mm** for delta <= 0.10 mm (and >= 337.3 mm for sigma_eq <= 500 MPa); with supports at x_f and 522, load 451.5: M = F a b/L, delta = F a^2 b^2/(3 E I L), R_front = F b/L | **PASS only after re-spacing** |
| As-built space check | 5th gear ends at X 412, engaged idler hub front at 414 -> 2 mm gap; plus the idler axis lies inside the 5th-gear root circle -> a rib cannot be placed at all | impossible in Rev A.2/A.3 positions |
| **Concrete minimum fix (recommended)** | Reverse stage **+6.5 mm** (station 451 -> 457.5, gears 437.5..477.5); **CS 5th gear b 34 -> 30** (380..410); **8 mm rib in the upper cover at X 411.5..419.5** with D25.2 H8 bore; **idler travel 49 -> 42.5 mm** (neutral idler unchanged 463..521, rear face 1 mm clear of the wall 522; engaged idler 420.5..478.5: hub front 420.5, teeth 438.5..478.5, needle 448.5..468.5; D74 pocket 494..521.2 still covers the parked teeth 495..521); pin S5M-122 becomes **D25 X 412..522 + D20 X 522..535** (delete the 408..415 stub) | **PASS** |

Result of the recommended fix (D25 pin, supports at 419.5 and 522, load at 457.5, L 102.5, a 38.0, b 64.5): M = 415,097 N.mm; sigma_b = 270.6 MPa; tau = 47.2 MPa; **sigma_eq = 282.7 MPa, SF 1.77 vs 500 MPa (2.65 vs Re)**; **delta = 0.0859 mm <= 0.10 mm** (FE 0.08586 mm); R_front = 10,924 N, R_rear = 6,436 N; rib bearing p_avg = 10,924/(25 x 8) = **54.6 MPa <= 85.3 MPa (SF 1.56)**; rear D20 stub p_avg = 6,436/(20 x 13) = 24.8 MPa.

Caveats of the fix: (i) the rib must carry 10.9 kN from the pin axis (Z 57.9) to the upper cover: as a plain 8 x 60 mm Al web cantilevered 60 mm from the roof it sees 6 M/(t h^2) = **136.5 MPa > 85.3 MPa** -> it must be a gusseted web tied to the roof and side wall, a full-depth cast web, or a steel bracket bolted to the cover (own check/FEA required); (ii) the stage shift moves the reverse plane into the current pad face (522) clearance: the pad/neutral pocket stay at 522..537 and remain valid because the travel is reduced to 42 mm; (iii) washers P-3 must be relocated; (iv) the rib web and the boss with AlSi10Mg need FEA / casting validation; (v) not covered: fatigue of the pin/rib (reverse is intermittent; no load spectrum).

---

## 2. Reverse gear train at 525 N.m — architectural closure options

### 2.1 Method and validation

Same ISO-6336-style spur routine as `work/analysis/revb_closure.py` (imported unchanged: `gear_g`, `pair_contact`, `forces`, `iso_strength`), base **a = 126.637 mm** (CS y = -126.637, output y = 0), forward gears and axis positions untouched. Idler position from the triangle: a1 = m(z_cs + z_i)/2, a2 = m(z_out + z_i)/2, RX = (a^2 + a1^2 - a2^2)/(2a), RY = sqrt(a1^2 - RX^2), idler = (-a + RX, RY). Ratio magnitude = 1.61538 (z_i1 z_out)/(z_cs z_i2); for a single idler (z_i1 = z_i2) = 1.61538 z_out/z_cs (target 3.6346 = 1.61538 x 2.25).

- **Validation:** Rev A baseline reproduced: sigma_H 2545.2 / 2160.6 MPa, sigma_F 1224.7 / 1191.8 MPa (audited 2545.2 / 2160.6 / 1224.7 / 1191.8). All 11 reverse candidates of `revb_results.json` (m 3.5–5.0, 18/18/41 … 22/20/50) reproduce to **0.000 MPa** on all four stresses and on T_cap (e.g. m4 21/19/47 b46: sigma_H 2008.4 MPa, S_H 0.780, T_cap 222.1 N.m). `revA3_results.json -> part2_reverse_train -> validation`.
- **Criterion:** S_H >= 1.2, S_F >= 1.4 at 525 N.m, ME, K_Hbeta 1.20, K_Halpha 1.1, Qv 10, KA 1.5; MQ reported for sensitivity. 20 deg pressure angle is worse than 25 deg (best single idler at b 60: S_H 0.786 / S_F 1.150 at 20 deg vs 0.832 / 1.243 at 25 deg, T_cap 225 vs 252 N.m) -> 25 deg retained.
- **T_cap** = 525 x min[(S_H/1.2)^2, S_F/1.4] (input torque at which the criterion is just met).

### 2.2 Packaging constraints (Rev A.2/A.3 housing: interior Y -225..105, Z -102..118, X 15..495; reverse pack as-built 414..472; rear wall 495..522)

1. Triangle: a1 + a2 > a and |a2 - a1| < a; idler in the upper cover (RY > 0).
2. Sump floor: r_a,out = m(z_out/2 + 1) <= 100 mm (floor -102, 2 mm clearance).
3. Left wall: a + r_a,cs <= 223 mm (r_a,cs <= 96.4).
4. Idler roof: RY + r_a,id <= 116 mm.
5. **Single-plane clash:** CS rev gear and output rev gear share the plane 431..471 -> r_a,cs + r_a,out <= a - 2 = 124.637 mm.
6. Axial: engaged idler = hub lead 18 mm + b + travel (49 mm) within 414..521 (107 mm); b <= ~40 mm as built (Rev B re-spacing b 46). Absolute cavity to the rear wall: 414..495 = 81 mm for a constant-mesh (non-sliding) pack.
7. Ratio within 1.5 % (headline options) / 3 % (sweep); CS gear clears output shaft (a - r_a,cs >= 25 mm); idler clears output shaft and CS core.

**The binding constraint is (5) plus (2):** with the ratio fixed at 2.25, d_cs is hard-capped near 72 mm whatever the module:

| m (mm) | 3.0 | 3.5 | 4.0 | 4.5 | 5.0 |
|---|---:|---:|---:|---:|---:|
| d_cs,max from clash (mm) | 73.0 | 72.4 | 71.8 | 71.2 | 70.5 |
| z_cs,max / z_out | 24 / 54 | 21 / 46 | 18 / 40 | 16 / 35 | 14 / 31 |
| r_a,out at the cap (mm) | 85.1 | 84.9 | 84.7 | 84.6 | 84.4 |

Since sigma_H^2 ~ (u+1)/u / (d_cs^2 b) (u = z_id/z_cs), growing the module only helps bending (sigma_F ~ 1/(m^2 z_cs b)); it cannot lower the contact stress because d_cs is capped. **Rev A d_cs = 70 mm is within 5 % of the geometric ceiling of this layout.**

### 2.3 Systematic search (no PASS found)

| Sweep | Evaluations | Result |
|---|---:|---|
| Single idler, m 2.5–6.0, alpha 20/25, z_cs 14–30, z_id 14–30, z_out 36–60, b 40/46/50/60, ratio within 3 %, radial + clash limits | 7,936 (1,984 geometries x 4 b) | **0 pass** at 525 N.m; best S_H 0.832 (b 60), best S_F 1.349 (b 60); minimum required b for S_H 1.2 = **124.8 mm** (vs 40 as built, 46 re-spaced, 60 absolute) |
| Stepped twin-rim idler (two planes, z_i1 != z_i2, same pin), m 3.5–6.0, z_cs 16–40, z_out 36–60, z_i1/z_i2 12–26, b 40/46/50/60, ratio within 1.5 %, radial limits | 7,256 | **0 pass**; best package-feasible S_H 0.857 / S_F 1.262 (b 50); minimum b for S_H 1.2 = **98.1 mm per plane** |
| Ideal dual idler (two idlers above + below, 50/50 load share, S_H x sqrt2, S_F x 2) | — | b 40: S_H 0.961, T_cap 336 N.m; b 46: 1.030, 387; b 50: 1.074, 421; **b 60: S_H 1.177 < 1.2, T_cap 505 N.m -> still FAIL**; plus lower idler submerged in the sump with no fork/actuator and unproven load sharing -> rejected |

### 2.4 Best 3 package-feasible options (a = 126.637, current radial envelope, ratio within 1.5 %)

| Option | m, alpha | z_cs / z_id / z_out | b (mm) | Ratio dev | d_cs (mm) | idler (Y, Z) mm | r_a,out / roof clr | S_H (mesh1 / mesh2) | S_F (mesh1 / mesh2) | **T_cap (N.m)** | b required for S_H 1.2 |
|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| **O1** single idler, max contact capacity | 3.5, 25 deg | 21 / 23 / 46 | 46 (re-spaced) | -2.65 % | 73.5 | -97.48, 71.27 | 84.0 / 1.0 mm | **0.729** (0.729 / 0.870) | 0.960 (0.960 / 0.997) | **193.5** | 124.8 mm |
| O1 at b 40 (as-built axial envelope) | 3.5 | 21 / 23 / 46 | 40 | -2.65 % | 73.5 | same | same | 0.679 (0.679 / 0.811) | 0.838 | **168.2** | 124.8 |
| O1 at b 50 (rear +23 mm) | 3.5 | 21 / 23 / 46 | 50 | -2.65 % | 73.5 | same | same | 0.759 (0.759 / 0.907) | 1.041 | **210.3** | 124.8 |
| **O2** single idler, best bending balance | 4.0, 25 deg | 18 / 20 / 40 | 46 | -1.23 % | 72.0 | -97.37, 70.14 | 84.0 / 1.9 mm | **0.714** (0.714 / 0.857) | **1.043** (1.043 / 1.093) | **185.9** | 129.9 mm |
| O2 at b 40 / b 60 | 4.0 | 18 / 20 / 40 | 40 / 60 | -1.23 % | 72.0 | same | same | 0.666 / 0.816 | 0.911 / 1.349 | **161.6 / 242.5** | 129.9 |
| **O3** single idler, exact ratio | 3.0, 25 deg | 24 / 27 / 54 | 46 | 0.00 % | 72.0 | -98.50, 71.14 | 84.0 / 1.4 mm | **0.723** (0.723 / 0.869) | 0.830 (0.830 / 0.862) | **190.5** | 126.8 mm |
| O3 at b 60 | 3.0 | 24 / 27 / 54 | 60 | 0.00 % | 72.0 | same | same | 0.826 | 1.076 | **248.5** | 126.8 |
| **T1** stepped twin-rim idler (constant mesh) | 3.5, 25 deg | 27 / 20 / 17 / 52 | 50 | +0.70 % | 94.5 | -94.18, 75.57 | 94.5 / 1.9 mm | **0.856** (0.860 / 0.856) | **1.094** (1.266 / 1.094) | **267.1** | 98.3 mm / plane |
| T1 at b 46 | 3.5 | 27 / 20 / 17 / 52 | 46 | +0.70 % | 94.5 | same | same | 0.821 (0.825 / 0.821) | 1.008 | **245.7** | 98.3 |
| **T2** stepped twin-rim idler, bending-strong | 4.5, 25 deg | 21 / 15 / 13 / 41 | 50 | +0.12 % | 94.5 | -95.70, 74.86 | 96.8 / 2.9 mm | **0.843** (0.843 / 0.852) | **1.322** (1.513 / 1.322) | **259.3** | 101.3 |
| T3 (reference, `revb` style) | 4.0 | 24 / 17 / 15 / 47 | 50 | -1.36 % | 96.0 | -97.48, 76.64 | 98.0 / 1.4 mm | 0.857 (0.857 / 0.877) | 1.262 (1.411 / 1.262) | **267.6** | 98.1 |

Notes: (1) All single-idler options (O1–O3) fit the existing housing radially; O1/O2/O3 at b 46 require the +6.5 mm reverse-stage re-space and 42 mm travel (same change as the pin fix), at b 50 a ~+23 mm rear-wall move, at b 60 a ~+43 mm constant-mesh extension. (2) T1–T3 need **two gear planes** (CS gear + idler rim 1 in plane A, output gear + idler rim 2 in plane B): the CS and output reverse gears are then not in the same plane and do not clash; the output/CS core clearances check out (32–36 mm and 76 mm). Axial pack 2b + 4 = 104 mm (b 50) > 81 mm available inside the cavity (414..495) -> the idler **cannot slide 50+ mm to engage**; it must be constant-mesh with an engagement clutch (dog clutch on the output reverse gear or equivalent), and the rear wall/bearing/seal/output flange must move back by ~23 mm for b 50. (3) At 350 N.m rated (x sqrt(525/350) = 1.225 on S_H): O1 0.893, O2 0.875, O3 0.886, T1 1.049 -> **even at rated torque the single-idler options stay below S_H 1.0**; Rev A gives 0.616 x 1.225 = 0.755 (matches the audited 0.84 in the report's /1.1 convention). (4) MQ material lowers S_H by 1650/1500 = 0.909 -> all S_H multiply by 0.91; no option is saved by material (ME is already the top ISO 6336-5 class; helical reverse is not viable on a sliding idler because of axial thrust; limited-life Z_NT > 1 would need a measured reverse spectrum — NOT CLAIMED).

**Verdict: no package-feasible PASS exists for the reverse train at 525 N.m in the existing 3-shaft layout.** Contact (S_H) is the blocker; bending (S_F) passes only for b >= ~50 with m >= 4 (or with the twin-rim option at b >= 50).

### 2.5 Minimum change required for a PASS (quantified)

**Route A — single-plane idler, enlarge the CS–output axis distance (forward gears change):**

| Case | a_min (mm) | Gears (m, alpha 25, exact ratio 2.25) | S_H / S_F | d_cs / d_out | Envelope needed | Forward mn (sum z 68) |
|---|---:|---|---|---:|---|---:|
| A1 | **213.8** | m3.5, 36 / 28 / 81, b 60 | 1.200 / 2.02 | 126 / 283.5 | roof +154, floor -154, left wall -282 | 5.91 |
| A2 | **218.0** | m4.0, 32 / 24 / 72, b 60 | 1.200 / 2.28 | 128 / 288 | roof +153, floor -153, left wall -288 | 6.03 |
| A3 | 226.2 | m6.5, 20 / 14 / 45, b 60 | 1.200 / 3.30 | 130 / 292.5 | roof/floor 155, left -300 | 6.25 |

CS axis moves 87–91 mm away from the output axis; the forward pairs must be re-designed for a >= 214 mm (mn ~ 5.9–6.0 at unchanged ratio) — the whole transmission grows ~1.5x. **Not reasonable.**

**Route B — stepped twin-rim idler, constant mesh, keeping the existing CS/output axes (a = 126.637) and the forward train (recommended architectural route):**

| b per plane (mm) | Example (m, alpha 25; z_cs / z_i1 / z_i2 / z_out) | d_cs / d_out (mm) | r_a,out | Floor / roof needed | 2b+4 pack (mm) | Rear extension needed | S_H / S_F |
|---:|---|---:|---:|---|---:|---:|---|
| 60 | m5.0, 26 / 17 / 17 / 58 | 130 / 290 | 150 | **-152 / +153** (now -102 / +118) | 124 | ~ +81 mm (output gear must be outboard of the CS rear end 514, plane B 516..576) | 1.200 / 2.69 |
| 80 | m5.0, 24 / 13 / 12 / 50 | 120 / 250 | 130 | **-132 / +132** | 164 | ~ +101 mm | 1.200 / 2.9 |
| 100 | m3.5, 28 / 18 / 16 / 56 | 98 / 196 | 101.5 | **-103.5 / +113** (fits the current envelope) | 204 | ~ +121 mm | 1.200 / 2.3 |
| 120 | m4.0, 24 / 14 / 12 / 46 | 96 / 184 | 96 | fits (-98 / +102.5) | 244 | ~ +163 mm | 1.200 / 2.7 |

In all Route B cases: constant-mesh idler + engagement clutch (no sliding travel space), reverse pack starts at X 414, CS reverse gear r_a = 52–72 fits the left wall (y_min -181..-199 >= -225), CS gear clears the output shaft, and the idler centre (y -94..-157, z 68–103) stays in the upper cover. The rear wall (495..522), CS rear bearing, output rear bearing 30208, seal and the output flange (545..585) all move rearward by the extension shown; the CS needs an extension/bearing at the new wall, and the output shaft/flange move with it. Sub-options: b 60 minimises the axial extension (+~80 mm) at the cost of a deeper sump (-152) and a higher roof (+153, i.e. a local tower) with a 290 mm output gear; b 100–120 keeps the current casing height/width and pays ~+120–165 mm in length.

**Route C — accept a reduced reverse rating (if no housing change is made):** best package-feasible reverse train T_cap = **194 N.m** (O1, b 46, S_H 1.2) / **168 N.m** (b 40 as-built envelope) / **138 N.m** for the current Rev A train; equivalently reverse must be restricted to ~40 % of rated input torque — and the idler pin cantilever caps it at ~102 N.m until the front support is restored (section 1). Not recommended for a production release.

Not proposed: changing forward ratios or the forward gear set; helical reverse; nitriding/induction hardening (lower sigma_Hlim than case-carburized ME); relying on reverse's 0.5 % duty without a measured spectrum.

---

## 3. Material allowables and bolt grade closure

### 3.1 Consolidated ASSUMED allowables (still no certificate data on file)

| Item / part | Grade | Values used | Allowable / basis | Status & verification needed |
|---|---|---|---|---|
| Gears, idler, reverse gears | 18CrNiMo7-6 case-carburized, **ME** | sigma_Hlim 1650, sigma_Flim 500 MPa (MQ 1500 / 430) | S_H = 1650 x 0.95 / sigma_H >= 1.2; S_F = 500 x 2.0 x 0.95 / sigma_F >= 1.4; Z_NT = Y_NT = 1, Z_LZVR = 0.95, Y_ST = 2.0, Y_R = 0.95 (A-05/A-06/A-07) | **ASSUMED** — EN 10204 3.1 cert (chemistry, Jominy, case depth, 58–62 HRC surface, core hardness) + ISO 6336-5 ME quality evidence (shot peening/grinding/cleanliness) or gear test; MQ if ME cannot be certified |
| Shafts (input, CS, output), forks, rails | 42CrMo4 QT | Re 750 / Rm 1000 MPa | 500 MPa bending/combined (Re/1.5), tau 288.5 MPa (0.577 Re/1.5) (A-22/A-08) | **ASSUMED** — mill cert Re/Rm |
| Reverse idler pin S5M-122 | 42CrMo4 hardened & ground | Re 750 MPa; E 206 GPa | 500 MPa bending (same as A-22) | **ASSUMED** — cert + induction-hardened raceway >= 58 HRC, Ra <= 0.2 um, or needle bearing with inner ring (K25x33x20 has none) |
| Synchroniser hubs / dogs | 16MnCr5 case-carburized | core Rp0.2 700 MPa | p 373 MPa, tau 269 MPa (A-25b) | **ASSUMED** |
| Housing, upper cover, retainers | AlSi10Mg cast | Rm 250 MPa (A-25); **Rp0.2 160 MPa (new A-30)** | p_allow = 0.8 Rp0.2/1.5 = **85.3 MPa** (alt 0.8 Rm/2 = 100 MPa) | **ASSUMED** — EN 1706 cert, T6 record, test-bar Rp0.2/Rm; bearing pressure at the idler pin boss (section 1) and the front rib need FEA/casting validation |
| Fasteners | ISO 898-1 **class 8.8** (modelled) | Rp0.2 640 / Rm 800 MPa; 10.9: 940 / 1040 MPa; As M8 36.6, M10 58.0 mm^2; K 0.20 dry | F_i = 0.75 Rp0.2 As; T = K d F_i; shear 0.5 Rm/1.5 (A-25) | **ASSUMED + grade conflict** — cert ISO 898-1 class 8.8 and torque-tension test for the actual zinc-flake K (0.16–0.24) |
| Synchroniser ring | CuSn6 | mu_c 0.09 | A-15 | **ASSUMED** |
| Bearings | 100Cr6 (simplified envelopes) | C/C0 (kN): 7207 43/31.5; 30207 60.5/63; 30208 75/80; K20x26x17 18.5/27; K25x33x20 27/40; K40x48x20 40/60; Rev B: 7207 DB pair 69.9/63, 32010X 65/72, K55x63x20 29/60, K60x68x20 32/68, NU1011 70/90, NU1012 80/100 | Life per Stress_Report / Rev B (A-11, B-05) | **ASSUMED** — manufacturer catalogue (SKF/FAG/Schaeffler) for the exact part numbers, clearance/lubrication, life rating; raceway hardness >= 58 HRC |

### 3.2 Hardware / BOM state (as read at 20:53–21:03; the Rev A.3 rebuild was still in progress)

- **Modelled hardware** (`work/hardware/build_hw.py` 20:41, IPTs 20:31–20:42, manifest 12:58): S5M-409/410/411/412 are **ISO 4762 socket head cap screws, class 8.8** (head D13 x 8, socket AF6 for M8; D16 x 10, AF8 for M10); S5M-411 is now **M8x25** (was M8x16); new **S5M-420 M8x140** class 8.8; plug S5M-415 30 mm thread, breather S5M-416 18 mm thread (both steel). Material library "Steel, Alloy" for all steel parts.
- **Hardware notes / manifest are stale** (12:58): still list S5M-411 M8x16, plug 14 mm, breather 7 mm, no S5M-420, 19 parts.
- **BOM.csv (20:53, 71 rows, S5M-401..420):** descriptions of S5M-409/410/411/420 were updated to "ISO 4762 socket head cap screw ... class 8.8" (Rev A.3 placement: S5M-409 36 = 24 casing-flange bolts in tapped bosses + 6 front retainer + 6 rear cover; S5M-410 NOT USED; S5M-411 6 into 19 mm tapped bosses; S5M-420 4 lever housing/gate plate). **But:**
  - `Material_Spec` of **S5M-409, 410, 411, 412 still reads "Grade 10.9 alloy steel, zinc-flake coated"** — directly contradicts the class 8.8 descriptions and the class 8.8 models.
  - **S5M-412** description still "Hex flange bolt M10x35 grade 10.9" (model is ISO 4762 M10x35 class 8.8, not placed; output flange driveline interface, F-06).
  - S5M-409 Qty 18 vs 36 placed; S5M-413 Qty 40 vs 28 placed; S5M-414 Qty 4 not placed; S5M-420 Material_Spec "Steel, Alloy" (no grade); S5M-416 Material_Spec "PA66 body / steel thread" vs steel model; S5M-415 "with NBR seal ring" not modelled.
  - S5M-409/411/420 descriptions say class 8.8 but `Stress_Report.md` S-44 used **10.9** allowables (tau_allow 313 MPa, SF 1.83); with the modelled 8.8 bolt tau_allow = 0.5 x 800/1.5 = 266.7 MPa -> **SF 1.56** (stress 171 MPa unchanged, still PASS).

### 3.3 Preload / tightening torque — class 8.8 vs 10.9 (F_i = 0.75 Rp0.2 As, T = K d F_i, K = 0.20 dry)

| Bolt | As (mm^2) | Rp0.2 (MPa) | F_i (kN) | **T (N.m), K 0.20** | T range K 0.16–0.24 (N.m) | Shear allowable 0.5 Rm/1.5 (MPa) |
|---|---:|---:|---:|---:|---|---:|
| M8 8.8 | 36.6 | 640 | **17.57** | **28.1** | 22.5–33.7 | 266.7 |
| M8 10.9 | 36.6 | 940 | 25.80 | 41.3 | 33.0–49.5 | 346.7 |
| M10 8.8 | 58.0 | 640 | 27.84 | 55.7 | 44.5–66.8 | 266.7 |
| M10 10.9 | 58.0 | 940 | 40.89 | 81.8 | 65.4–98.1 | 346.7 |

Grade 10.9 gives **+46.9 % preload and torque** for the same size (10.9 M8 = 25.8 kN / 41.3 N.m vs 8.8 = 17.6 kN / 28.1 N.m; M10 = 40.9 kN / 81.8 N.m vs 27.8 kN / 55.7 N.m). The audited joints were verified with 10.9 numbers only partially consistent (S-44 10.9, flange 15 kN "limited by Al thread stripping").

**Thread stripping in AlSi10Mg** (A-25 formula F_strip = 0.5 pi d Le 0.6 Rm, Rm 250 MPa):

| Engagement Le (mm) | 6 | 8 | 10 | 12 (1.5 d) | 14 | 16 | 16.4 | 18 (2.25 d) | 19 | 25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M8 F_strip (kN) | 11.3 | 15.1 | 18.8 | 22.6 | 26.4 | 30.2 | **30.9** | 33.9 | 35.8 | 47.1 |
| M10 F_strip (kN) | 14.1 | 18.8 | 23.6 | 28.3 | 33.0 | 37.7 | — | 42.4 | 44.8 | 58.9 |

- Engagement needed to reach the 0.75 Rp0.2 preload without stripping: **8.8 M8 9.3 mm; 10.9 M8 13.7 mm; 8.8 M10 11.8 mm; 10.9 M10 17.4 mm**.
- **Rev A.3 casing flange (24 x M8x30 8.8 into tapped bosses, Le = 16.4 mm = 2.05 d):** F_strip = 30.9 kN -> SF **1.76** with 8.8 (17.57 kN); with 10.9 (25.8 kN) SF would be only **1.20**. 8.8 is the correct match for tapped Al bosses. Clamp 24 x 17.57 = 421.6 kN; friction (mu 0.15) 63.2 kN >> max bearing reaction 25.04 kN -> PASS (once placed/tightened at 28 N.m).
- Inspection cover (M8x25 into 19 mm boss): F_strip 35.8 kN -> SF 2.04 (8.8) / 1.39 (10.9). Lever housing (M8x140, engagement 18.4 mm): F_strip 34.7 kN -> SF 1.97 (8.8). Front retainer/rear cover (M8x30, 18 mm): 33.9 kN -> SF 1.93 (8.8).
- If the flange had stayed as 28 x M8x40 through-bolts with steel nuts (Fastener_Stack_Check proposal): clamp 491.9 kN (8.8) / 722.5 kN (10.9), friction 73.8 / 108.4 kN — capacity is not a function of the grade; the Al tapped-boss design of Rev A.3 is lighter and is matched to 8.8.

### 3.4 Proposed BOM / description corrections (BOM not edited by this study)

| PartNo | Field | Current (on disk) | Proposed correction | Why |
|---|---|---|---|---|
| S5M-409 | Material_Spec | "Grade 10.9 alloy steel, zinc-flake coated" | "ISO 898-1 class 8.8 alloy steel, zinc-flake coated" | description says class 8.8, model is class 8.8 |
| S5M-409 | Qty | 18 | 36 (24 flange in tapped bosses + 6 retainer + 6 cover) | qty stale vs Rev A.3 placement |
| S5M-410 | Material_Spec / Status | 10.9, qty 16, IPT only | class 8.8 if retained; mark OBSOLETE / not used in Rev A.3, qty 0 | flange = 24 x S5M-409 in Al bosses |
| S5M-411 | Material_Spec | 10.9 | class 8.8 | description/model class 8.8 |
| S5M-412 | Description / Material_Spec | "Hex flange bolt M10x35 grade 10.9" | "ISO 4762 socket head cap screw M10x35 class 8.8; external driveline interface (not placed)" | model is ISO 4762 class 8.8; head style wrong |
| S5M-413 | Qty | 40 | 28 as placed (or 40 if washers are added under the 12 retainer/cover bolts) | qty vs placement |
| S5M-414 | Qty / Status | 4, not placed | 0 / external with S5M-412 or delete | not placed |
| S5M-415 | Material_Spec | "... with NBR seal ring" | steel + bonded/copper sealing washer, add the washer to the model if required | seal ring not in S5M-415 model |
| S5M-416 | Material_Spec | "PA66 body / steel thread" | "Steel body (as modelled)" or remodel in PA66 | BOM vs steel model |
| S5M-420 | Material_Spec | "Steel, Alloy" | "ISO 898-1 class 8.8 alloy steel, zinc-flake coated" | consistency, torque table |
| all bolts | Torque instruction | 24 N.m (10.9, 15 kN) in Stress_Report S-44 / Fastener_Stack_Check | class 8.8: **M8 28 N.m (17.6 kN), M10 56 N.m (27.8 kN)** at K 0.20 dry (22.5–33.7 N.m for M8 at K 0.16–0.24); 10.9 only if cert + Al engagement >= 2 d: M8 41 N.m, M10 82 N.m | one grade everywhere |
| Stress_Report S-44 | allowable | tau_allow 313 MPa (10.9) -> SF 1.83 | 266.7 MPa (8.8) -> SF 1.56 (PASS) | grade consistency |
| work/hardware/notes + manifest | regenerate | stale 12:58 | re-run verify_hw for Rev A.3 hardware | documentation lag |
| FAIR NOTE | S5M-404/405/406 needles | K20x26x17, K25x33x20, K40x48x20 | check the K25x33x20 idler embodiment: the pin raceway (S5M-122) must be 58 HRC / ground or fitted with an inner ring | not in BOM |

### 3.5 Assumptions that remain ASSUMED (register rows to add / keep)

| ID | Assumption | Verification required |
|---|---|---|
| A-05/A-06 | 18CrNiMo7-6 ME 1650/500 MPa (MQ 1500/430) | 3.1 cert + ISO 6336-5 ME quality evidence or gear test |
| A-22 | 42CrMo4 Re 750 / Rm 1000 MPa; pin hard & ground | cert + hardness profile; needle raceway >= 58 HRC |
| A-25 | AlSi10Mg Rm 250 MPa; ISO 898-1 8.8/10.9 values; K 0.20 | casting cert + T6 record; bolt cert + torque-tension test |
| **A-30 (new)** | **AlSi10Mg Rp0.2 160 MPa -> p_allow 85.3 MPa** | test-bar Rp0.2; FEA/casting validation of the pin boss |
| **A-31 (new)** | pin root fixed at the pad face X 522; bore pressure linear over the engagement | CAD correction (pin D25 to end at 522; washers relocated; front stub deleted) + FEA |
| **A-32 (new)** | idler axis lies 66.5 mm from CS axis (inside the 5th gear root circle 74.375) | confirms the front-rib re-space requirement (stage +6.5, 5th gear b 30) |
| A-11 / B-05 | all bearing C/C0 ratings | manufacturer catalogue for the exact part numbers |
| A-02..A-04 | Qv 10, K_Hbeta 1.15 / 1.20, K_Halpha 1.0 / 1.1 | ISO 6336-1 Method B with final geometry/misalignment |
| A-07/A-08 | Z_NT = Y_NT = 1, Y_ST 2.0, Y_R 0.95, Z_LZVR 0.95; S_H 1.2 / S_F 1.4 | agreed design standard / measured reverse spectrum |
| A-13/A-14 | duty cycle, 175 N.m mean, 2000 h target | vehicle duty cycle |
| B-06/B-09 | reverse spline load sharing; duty shares | spline fit definition / drivetrain duty |

---

## 4. Summary of verdicts

| Item | Verdict | Key numbers |
|---|---|---|
| 1. Reverse idler pin S5M-122 cantilever (rear pad only) | **FAIL** | F_pin 17,359 N, arm 70.5 mm, M 1,223,826 N.mm; sigma_b 797.8 MPa, sigma_eq 802.0 MPa (SF 0.63 vs 500, 0.94 vs Re 750); delta 0.513 mm (0.10 limit); slope 0.0109 rad (0.001 limit); Al boss p_max 2,239 MPa (85.3 allowable); even 350 N.m fails (532 MPa) |
| 1a. Recommended fix: straddle rib + stage +6.5 mm, 5th gear b 30, travel 42, pin D25 412..522 | **PASS** (pin/deflection), rib web needs gusset/steel | sigma_eq 282.7 MPa (SF 1.77), delta 0.0859 mm, R_front 10.9 kN, rib p 54.6 MPa, rib web 136.5 MPa (Al) -> brace |
| 1b. CAD conformance P-1..P-5 (pin vs bore, pin vs 5th gear, washers vs boss) | **FAIL (to fix in CAD)** | ~1.0 / ~1.2 / ~2.25 cm3 predicted overlaps in untested pairs; no pin axial retention |
| 2. Reverse train at 525 N.m, existing axes (a = 126.637) | **FAIL — no package-feasible PASS** | ceiling d_cs ~72–73 mm (clash) vs ~125 mm needed; 7,936 + 7,256 evaluations, 0 pass; best single idler O1 b 46: S_H 0.729 / S_F 0.960, T_cap 194 N.m; best twin-rim T1 b 50: S_H 0.856 / S_F 1.094, T_cap 267 N.m (needs rear extension + clutch); dual-idler ideal even at b 60: S_H 1.18 FAIL |
| 2a. Minimum change (single-plane, bigger base) | Not reasonable | a >= 213.8–218 mm, forward mn 5.9–6.0, roof/floor +-153..154, left wall -282..-288 |
| 2b. Minimum change (twin-rim constant mesh, same axes) | Feasible with housing change | b 60/plane: d_cs 130, d_out 290, floor -152, roof +153, pack 124 mm (+~81 mm rear extension); b 100–120: keeps casing height, +121..163 mm length; all need engagement clutch |
| 2c. Reduced rating alternative | **FAIL for service** | T_rev <= 194 N.m (S_H 1.2) with O1 b 46, 168 N.m as-built envelope, 138 N.m current train; pin caps at ~102 N.m |
| 3. Materials / bolt grade | **Documentation conflict — closure arithmetic done** | BOM Material_Spec S5M-409..412 still 10.9 vs class 8.8 descriptions/models; S5M-412 still "hex flange 10.9"; hardware notes/manifest stale; 8.8 M8 17.57 kN / 28.1 N.m vs 10.9 25.8 kN / 41.3 N.m (+46.9 %); Al thread SF 1.76 (8.8) vs 1.20 (10.9) at the Rev A.3 16.4 mm flange bosses -> keep class 8.8 and correct Material_Spec |
| FEA / fatigue / housing strength | **NOT CHECKED** | no FEA in this phase (read-only hand calculations); fatigue of pin, rib and gears not checked; housing boss/rib load path needs FEA |

**Overall:** the Rev A.2/A.3 reverse subsystem is **NO-GO at 525 N.m**: the pin is overstressed 1.6x (yield) and 5–11x on deflection/misalignment as a cantilever, the reverse gear train cannot reach S_H 1.2 in the existing layout with any single idler (or a twin-rim idler without a housing change), and three coordinate-based CAD clashes in the new support region were not in the interference matrix. Concrete closures are quantified above: (1) pin straddle rib with reverse stage +6.5 mm / 5th gear b 30 / travel 42 mm / pin D25 412..522 + relocate washers; (2) twin-rim constant-mesh reverse with a rear extension (or accept a ~194 N.m reverse rating); (3) BOM Material_Spec / S5M-412 / hardware notes corrections to class 8.8.

---

## 5. Files

| File | Content |
|---|---|
| `work/analysis/revA3/revA3_closure.py` | calculation script (part 1 pin, part 2 reverse train search + options + min-change studies, part 3 materials/bolts); reuses `work/analysis/revb_closure.py` |
| `work/analysis/revA3/revA3_results.json` | machine-readable results: geometry inputs, force vectors, cantilever profile/FE, bearing cases, CAD conformance, sweep summaries, 12 options + b_req, dual-idler, min-change studies, material/bearing tables, BOM snapshot, bolt arithmetic, corrections, remaining assumptions, verdicts |
| `15_Validation_Reports/RevA3_Analysis_Closure.md` | this report |
