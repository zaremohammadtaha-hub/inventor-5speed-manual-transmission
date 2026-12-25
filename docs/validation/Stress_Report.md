# S5M 5-Speed Manual Transmission — Stress Report

Project: S5M · Rev A · 2026-12-23 · Prepared by: design & analysis engineer agent · Reviewed: NOT REVIEWED (independent QA pending)
Evidence: `Calculation_Data.json`, `00_Design_Basis\Engineering_Calculations.xlsx`, `Torque_Report.md`, `Selector_Synchronizer_Design.md`.
Inputs from `tmt_params.py` (SPECIFIED) + assumptions A-01…A-29 (`Assumption_Register.csv`). Units N, mm, MPa, N·mm.
**Inventor FEA: NOT RUN — see §5.**

## 1. Scope, load cases and material data

### 1.1 Load cases analysed
| Case | Description | Load |
|---|---|---|
| LC-1 | Design torque (rated × service factor) — governing static case | T_in = 525 N·m (K_A 1.5 on 350 N·m) |
| LC-2 | Rated torque continuous (K_A = 1.0) — reference for nominal operation | T_in = 350 N·m; design stresses × 2/3, safety factors × 1.5 |
| LC-3 | Bearing duty cycle (ASSUMED A-13) | shares 1st 1 %, 2nd 5 %, 3rd 14 %, 4th 45 %, 5th 34.5 %, R 0.5 %; mean torque 175 N·m = 1/3 design |
| LC-4 | Static at rest / self-weight | not analysed (handled qualitatively: no overhung mass > 5 kg; gravity load small vs 20 kN gear forces) — **NOT CHECKED numerically** |
| LC-5 | Overrun (engine braking) | forces reversed; covered for CS bending by ± moment envelope; reverses axial thrust on input (7207 design gap §4) |

Operating forces at LC-1 (from `Calculation_Data.json → forces_design_N`): input mesh Ft 10,843 / Fr 4,200 / Fa 3,946 N; 1st 21,685 / 8,399 / 7,893; 2nd 15,180 / 5,880 / 5,525; 3rd 12,308 / 4,767 / 4,480; 5th 10,120 / 3,920 / 3,683; reverse spur 24,231 / 11,299 (Fn 26,736).

### 1.2 Material properties (source: `tmt_params MATERIALS` = material grade; property values ASSUMED)
| Part | Material | Property | Value | Source |
|---|---|---|---|---|
| Gears | 18CrNiMo7-6 case-carburized | σ_Hlim / σ_Flim (MQ) | 1500 / 430 MPa | A-05 (ISO 6336-5 magnitude) |
| Gears | 18CrNiMo7-6 case-carburized ("ME quality assumed") | σ_Hlim / σ_Flim (ME) | 1650 / 500 MPa | A-06 **primary**, MQ reported conservative |
| Shafts | 42CrMo4 QT | Re / Rm | 750 / 1000 MPa | A-22 (no cert data) |
| Sync hub / dogs | 16MnCr5 carburized | core Rp0.2 | 700 MPa | A-25b (assumed) → τ_allow 269, p_allow 373 MPa |
| Housing | AlSi10Mg | Rm | ~250 MPa | A-25 |
| Fasteners | 10.9 | Rp0.2 940 MPa; As 36.6 mm² (M8) | — | A-25 |
| Synchroniser ring | CuSn6 | μ_c 0.09 on steel cone | — | A-15 |
| Allowable basis | — | shafts Re/1.5 = 500 MPa; bolts 0.5 Rp0.2/1.5 = 313 MPa; gears S_Hmin 1.1, S_Fmin 1.5 inside σ_HP/σ_FP | — | A-08 |

Allowables: σ_HP = σ_Hlim·Z_NT·Z_LZVR·Z_W·Z_X / S_Hmin → **MQ 1295.5 MPa, ME 1425 MPa**; σ_FP = σ_Flim·Y_ST·Y_NT·Y_δrelT·Y_RrelT·Y_X / S_Fmin → **MQ 544.7 MPa, ME 633.3 MPa** (Z_NT = Y_NT = Y_δ = 1, Z_LZVR = 0.95, Y_ST = 2.0, Y_R = 0.95; A-07).

## 2. Gear tooth strength (ISO 6336 approximation, design torque 525 N·m)

Formulas: σ_H = Z_H·Z_E·Z_ε·Z_β·√(Ft·K_A·K_V·K_Hβ·K_Hα/(d_1·b))·√((u+1)/u); σ_F = Ft·K_A·K_V·K_Fβ·K_Fα/(b·m_n)·Y_F·Y_S·Y_β·Y_ε.
Z_E = 189.81 (steel/steel); Z_H = 2.371 helical (2.285 spur 25°); K_V from AGMA 2001 Qv=10 (1.58–2.00); K_Hβ 1.15 helical / 1.20 reverse; K_Hα 1.0 helical / 1.1 reverse; K_Fβ = K_Hβ^N; K_Fα = K_Hα^0.9 (A-02…A-04); Y_F, Y_S from virtual tooth form (z_n = z/cos³β → input pinion z_n 30.0: Y_F 2.96, Y_S 1.56; 1st pinion z_n 24.3: Y_F 3.10, Y_S 1.53); Y_ε = 0.25 + 0.75/ε_αn; Y_β = 1 − min(ε_β,1)·β/120°.

| ID | Mesh | z1/z2 | b | Ft des (N) | σ_H (MPa) | S_H MQ | S_H ME | σ_F gov (MPa) | S_F MQ | S_F ME | Verdict LC-1 (ME) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S-01 | input z26/42 | 26/42 | 40 | 10,843 | 1128 | 1.15 | 1.26 | 453 | 1.20 | 1.40 | **PASS** |
| S-02 | 1st z21/47 | 21/47 | 45 | 21,685 | 1470 | 0.88 | **0.97** | 713 | 0.76 | **0.89** | **FAIL** |
| S-03 | 2nd z30/38 | 30/38 | 40 | 15,180 | 1254 | 1.03 | 1.14 | 577 | 0.94 | 1.10 | **PASS (ME)**; MQ bending 0.94 FAIL |
| S-04 | 3rd z37/31 | 37/31 | 36 | 12,308 | 1215 | 1.07 | 1.17 | 543 | 1.00 | 1.18 | **PASS** |
| S-05 | 5th z45/23 | 45/23 | 34 | 10,120 | 1228 | 1.06 | 1.16 | 512 | 1.06 | 1.24 | **PASS** |
| S-06 | Rev CS/idler | 20/18 | 40 | 24,231 | 2545 | 0.51 | 0.56 | 1225 | 0.44 | 0.52 | **FAIL** |
| S-07 | Rev idler/out | 18/45 | 40 | 24,231 | 2118 | 0.61 | 0.67 | 1145 | 0.48 | 0.55 | **FAIL** |

Criterion: S_H = σ_HP/σ_H ≥ 1.0, S_F = σ_FP/σ_F ≥ 1.0 at LC-1 (S_Hmin 1.1 / S_Fmin 1.5 already inside σ_HP/σ_FP).
**LC-2 (rated 350 N·m, ×2/3 stress / ×1.5 safety):** input 1.89/2.10; 1st S_H 1.45, S_F 1.34 (MQ 1.32/1.14) PASS; 2nd 1.71/1.65 PASS; 3rd 1.76/1.77 PASS; 5th 1.74/1.86 PASS; **reverse CS/idler 0.84/0.78 FAIL, idler/out 1.01/0.83 FAIL** → reverse gears are under-designed even at rated torque.

**Face-width sensitivity** (σ_H ∝ 1/√b, σ_F ∝ 1/b; `face_width_sensitivity`): 1st b 45 → 58.5: σ_H 1470 → 1290, σ_F 713 → 548 (still S_F(ME) 1.16, needs b ≥ 51 for S_F ≥ 1.0 and b ≥ 48 for S_H ≥ 1.0); reverse b 60 (max physical) still σ_H 2078 / σ_F 816 → cannot be solved by face width; needs larger module / lower ratio / different tooth numbers.

## 3. Shafts (LC-1; 42CrMo4 QT, allow 500 MPa, τ_allow 288.5 MPa)

Method: simply supported beam models with the actual bearing stations. **Combined input+output shaft line** (coaxial, joined by the pilot needle bearing at x = 80): statically determinate beam on supports x = 0 (7207) and x = 505 (30208); loads = input mesh at x = 45 (+Fy, +Fz, +Mz = Fa·r = 191,084 N·mm) and active output gear at x = 307.5/215/153/395/451 (−Fy, −Fz, −Mz = −Fa·r). Separating the two shafts at x = 80 (each pinned separately) gives pilot reactions that are not equal and opposite (7,731 vs 11,494 N in 1st) → not physical; not used. Countershaft: supports x = 0/505, loads at x = 45 and active CS pinion; forces at the two meshes are opposite tangentially, both radial toward −y; bending enveloped over the ± axial offset moments (Mz = ±Fa·r: ±308,675 N·mm input mesh; ±Fa_act·r_CS).

| ID | Element / section | Case | M (N·mm) | T (N·mm) | σ_b | τ | σ_eq = √(σ_b²+3τ²) | SF vs 500 | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| S-08 | Input d35 journal x=0 | all | 0 | 525,000 | 0 | 62.4 | **108.0** | 4.63 | **PASS** |
| S-09 | Input gear root x=45 (df 88.1) | all | 285,884 (envelope max) | 525,000 | 4.3 | 3.9 | 8.0 | 62 | **PASS** |
| S-10 | Input hollow neck x=75 (OD48/ID26, A-29) | 4th (torque) | 38,655 | 525,000 | 3.9 | 26.5 | 46.0 | 10.9 | **PASS** |
| S-11 | Countershaft, 1st, x=260 neck d60 (assumed) | 1st | 2,334,059 | 848,077 | 110.1 | 20.0 | **115.4** | 4.33 | **PASS** |
| S-12 | Countershaft, 1st, x=183 neck d55 (assumed) | 1st | 1,612,867 | 848,077 | 98.7 | 26.0 | 108.5 | 4.61 | **PASS** |
| S-13 | Countershaft max moment x=307.5 (root df 69.5) | 1st | 2,789,564 | 848,077 | 84.8 | 12.9 | 87.7 | — | PASS |
| S-14 | Output shaft, 1st, x=307.5 free seat d40 | 1st | 2,614,941 | 1,898,077 | 416.2 | 151.0 | **491.6** | **1.02** | **PASS (marginal)** |
| S-15 | Output shaft, 2nd, x=215 free seat d40 (bending only; torque enters at hub 260) | 2nd | 1,615,175 | 0 | 257.1 | 0 | **257.1** (at x=307.5 with T: 229.3) | 1.94 | **PASS** |
| S-16 | Output shaft, 3rd, x=153 d40 | 3rd | 897,878 | 710,551 | 142.9 | 56.5 | 173.2 | 2.89 | **PASS** |
| S-17 | Output shaft, 5th, x=395 d40 | 5th | 933,411 | 433,462 | 148.6 | 34.5 | 160.1 | 3.12 | **PASS** |
| S-18 | Output shaft, Reverse, x=451 d40 | Rev | 1,260,289 | 1,908,173 | 200.6 | 151.8 | **330.8** | 1.51 | **PASS** |
| S-19 | Output seal journal x=530 d38 (A-29) | 1st | 0 | 1,898,077 | 0 | 176.2 | 305.1 | 1.64 | **PASS** |
| S-20 | Output shaft, 4th direct (hub 3/4 d45) | 4th | 0 | 525,000 | 0 | 29.3 | 50.8 | 9.8 | **PASS** |

Max moment (LC-1): countershaft 1st 2.79×10⁶ N·mm; output shaft 1st 2.61×10⁶ N·mm; input 2.86×10⁵ N·mm. Torque enters the output shaft at the engaged synchroniser hub (x = 260 in 1st/2nd, 110 in 3rd, 353 in 5th/4th) so sections forward of the hub carry bending only. **All shaft strength checks pass; output shaft in 1st has only 1.7 % margin (491.6 / 500 MPa).**

### 3.1 Shaft deflection at the active gear mesh (virtual work, stepped EI)
Stepped profiles: input (0–8.5 d35, 8.5–25 d40, 25–65 gear root d88.1, 65–80 OD48/ID26); CS cluster gear bodies at root diameters (149.7 / 129.1 / 103.0 / 69.5 / 158.9 / 61.3) with necks d55/d60 (A-29); output (nose 20 → hub seats d45 → free seats d40 → hubs d45 → reverse hub d50 → 30208 d40). Uniform-section bounds (CS d42, output d40) also reported. Allow δ = 0.10 mm (A-23).

| ID | Shaft / gear | δ design (mm) | δ nominal (mm) | Uniform bound (mm) | Verdict |
|---|---|---|---|---|---|
| S-21 | Input / z26 x=45 | 0.0009 | 0.0006 | — | **PASS** |
| S-22 | Countershaft / 1st x=307.5 | **0.450** | **0.300** | 2.734 | **FAIL** |
| S-23 | Countershaft / 2nd x=215 | **0.310** | **0.207** | 1.951 | **FAIL** |
| S-24 | Countershaft / 3rd x=153 | **0.189** | **0.126** | 1.126 | **FAIL** |
| S-25 | Countershaft / 5th x=395 | 0.115 | 0.077 | 0.728 | FAIL (design) / PASS (nominal) |
| S-26 | Countershaft / Reverse x=451 | 0.070 | 0.047 | 0.408 | **PASS** |
| S-27 | Output / 1st x=307.5 | **1.596** | **1.064** | 2.177 | **FAIL** |
| S-28 | Output / 2nd x=215 | **0.920** | **0.613** | 1.219 | **FAIL** |
| S-29 | Output / 3rd x=153 | **0.365** | **0.243** | 0.459 | **FAIL** |
| S-30 | Output / 5th x=395 | **0.464** | **0.309** | 0.633 | **FAIL** |
| S-31 | Output / Reverse x=451 | **0.334** | **0.223** | 0.504 | **FAIL** |

Findings: the 425 mm span between pilot (x=80) and 30208 (x=505) on d40–45 is far too flexible (1.06 mm even at rated torque in 1st, ~10× the 0.10 mm limit); the CS cluster is 2–4.5× over the limit in 1st–3rd (even the most favourable stepped model). Root cause is layout (span/diameter), not a single arithmetic margin: an intermediate support or larger diameters (output d ≥ 60–65 mm, CS necks ≥ 70 mm) or shorter span is required. These deflections also invalidate the K_Hβ = 1.15 assumption (mesh misalignment) → gear stresses would be underestimated on top of the S-02/S-06/S-07 failures.

## 4. Bearings, dogs, pins, forks, bolts (LC-1 / LC-3)

### 4.1 Bearing loads — combined input+output shaft line
| Case | 7207 Fr (N) | 30208 Fr (N) | Pilot Fr (N) |
|---|---|---|---|
| 1st | 2,071 | 13,513 | 9,817 |
| 2nd | 1,435 | 6,049 | 10,248 |
| 3rd | 1,445 | 3,014 | 10,189 |
| 5th | 8,204 | 7,429 | 3,424 |
| Reverse | 12,849 | 25,040 | 1,744 |

### 4.2 Bearing life (C, C0 from A-11; p = 3 ball/needle, 10/3 roller; L10h = (C/P)^p·10⁶/(60n))
| ID | Bearing | Worst gear | Fr (N) | Fa (N) | P (N) | n (rpm) | L10h design (h) | s0 | Duty-cycle mixed L10h (A-13) | Verdict (duty) |
|---|---|---|---|---|---|---|---|---|---|---|
| S-32 | 7207-BECBP input front | 5th / Rev | 8,204 / 12,849 | 3,946 | 8,204 / 12,849 | 6500 | 369 / 96 | 2.45 | **26,806 h** | **PASS** (design-continuous 96–369 h FAIL category) |
| S-33 | K20x26x17 pilot | 1st / 2nd | 9,817 / 10,248 | 0 | 9,817 / 10,248 | 4702 / 3323 rel | 29.3 / 35.9 | 2.63 | **10,278 h** | **PASS** |
| S-34 | 30208 output rear | 1st / Rev | 13,513 / 25,040 | 7,893 / 0 | 18,034 / 25,040 | 1798 / 1788 | 1,072 / 361 | 5.77 / 3.19 | **195,286 h** | **PASS** |
| S-35 | 30207 CS front | 1st / Rev | 7,246 / 12,092 | 8,138 / 3,779 | 15,919 / 12,092 | 4024 | 355 / 887 | 5.75 | **178,866 h** | **PASS** |
| S-36 | 30207 CS rear | 1st / Rev | 13,413 / 23,583 | 4,191 / 7,725 | 13,413 / 23,583 | 4024 | 628 / 96 | 4.70 / 2.67 | **195,592 h** | **PASS** |
| S-37 | K40x48x20 free gears | 1st | 24,558 | 0 | 24,558 | 1798 (hypothetical) | 47.1 (hypothetical) | **2.44** | n/a (relative speed 0 when engaged; static s0 governs) | **PASS static** s0 ≥ 2.44 |
| S-38 | K25x33x20 idler | Rev | 17,359 | 0 | 17,359 | 4471 | 16.3 | 2.30 | **126,570 h** (0.5 % share) | **PASS** (static s0 2.30) |

Notes: (a) free-gear needle bearings rotate only when the gear freewheels (relative speed = 0 while engaged) → static safety s0 = C0/Fr = 2.44 (1st) is the governing check; the hypothetical continuous-speed L10h 47 h is shown only because a freewheeling duty share was not specified. (b) Duty-cycle mixed life 1/Σ(share/L_gear) assumes mean torque 175 N·m (1/3 of design) — ASSUMED; at continuous design torque the 30208 (361–1072 h), 30207 rear (96–628 h), pilot (29–36 h) and 30207 front (355 h) would not reach the 2,000 h target. (c) 30207 pair calculation includes TRB induced axial loads (Fa_ind = 0.5Fr/Y) and takes the worse thrust direction; the CS net axial thrust per gear (1st +3,946; 2nd +1,579; 3rd +533; 5th −263; Rev −3,946 N) is carried by the located bearing.

### 4.3 Other load-bearing elements
| ID | Element | Formula | Inputs | Result | Allowable | Verdict |
|---|---|---|---|---|---|---|
| S-39 | Dog teeth (sync) | τ = Ft/(N·A_sh); p = Ft/(N·A_br); A_sh 45.9, A_br 36 mm², 9.0 mm engagement, r_m 38 | 1st Ft 49,949 N; 24 lugs → 6 effective lugs | 24: 45.3/57.8; **6: 181/231**; 4: 272/347 MPa | 269 / 373 MPa | **PASS** at ≥6 lugs (SF 1.48/1.62); FAIL at 4 lugs |
| S-40 | Dog teeth 2nd–5th, 4th | same | Ft 28,269 / 18,699 / 11,407 / 13,816 | 6 lugs ≤ 103/131 MPa | 269 / 373 | **PASS** |
| S-41 | Reverse idler pin d25 | M = F·a·b/L; σ = 32M/πd³; τ = 4F/(3A) | F 17,359 N; L 100, a 31 (A-21) | M 371,309 N·mm; σ **242.1 MPa**; τ 47.1; δ 0.067 mm | 500 MPa (A-22); δ 0.1 mm | **PASS** (SF 2.07) |
| S-42 | Shift fork prongs 10×14, arm 100 (A-18) | M = (F/2)·L; σ = M/W; p = F/64 mm² | F 1000 N (A-17) | σ **153.1 MPa**; p 15.6 MPa | 500 MPa; 30 MPa | **PASS** (SF 3.3) |
| S-43 | Shift rails d12, span 150 (A-19) | M = FL/4; σ = 32M/πd³; δ = FL³/(48EI) | F 1000 N; I = 1,017.9 mm⁴ | σ **221.0 MPa**; δ 0.34 mm | 500 MPa; 0.1 mm | **PASS** stress (SF 2.3); δ 0.34 mm **FAIL** if span 150 → span ≤ ~100 mm gives δ ≤ 0.10 mm |
| S-44 | Bearing cap bolts M8 10.9 (assumed 4/cap) | τ = F/(n·As); T = K·d·F_i | F 25,040 N; F_i 15 kN | τ 171.0 MPa; T 24.0 N·m; strip SF 2.01 | 313 MPa | **PASS** (SF 1.83) |
| S-45 | Split flange friction / gasket | μΣF_i; p = ΣF_i/A | 16 bolts; A 24,584 mm² | 36.0 kN vs 25.0 kN (SF 1.44); p 9.8 MPa | SF ≥ 1; p ≥ 10 MPa | **PASS / MARGINAL** |
| S-46 | Reverse output gear key | p = Ft/(h·L) | 84,808 N; 14×9×32 | 697 MPa; L_req 89 mm | 250 MPa | **FAIL (indicative)** |

## 5. FEA (Inventor Stress Analysis)

| Item | Value |
|---|---|
| Part/assembly file, study type | **NOT RUN** — no CAD part/assembly models exist for this task and Autodesk Inventor/COM was excluded from the assignment |
| Material(s) and source | n/a (hand calculations used A-05/A-06/A-22) |
| Loads & BCs, contacts, mesh, convergence | n/a — convergence not performed |
| Expected use if run | confirm output-shaft deflection (S-27: 1.60 mm) and stress (S-14: 491.6 MPa) with real stepped geometry/fillets; CS cluster stiffness; housing bearing-bore alignment under bearing reactions; gear root fillet stress (ISO Y_S approximation); dog-tooth contact sharing (S-39) |
| Verdict | **NOT CHECKED (FEA)** — hand calculations only; no study file/screenshot produced |

Consequence: the hand calculations are conservative beam/ISO models; no model-shape factor or stress-concentration factor from FEA is available. The deflection failure (16× the assumed limit) is far outside any modelling uncertainty, so the conclusion is robust; the 1st gear contact/bending margins (0.97/0.89) and output shaft margin (1.02) are within model uncertainty and must be confirmed once FEA/refined analysis is available.

## 6. Limitations / NOT CHECKED
- **Fatigue** (gear tooth root, shaft shoulders/fillets, dog teeth, bearings under variable amplitude): NOT CHECKED — no load spectrum; static checks at design torque and the assumed duty cycle only. z26/21 tooth counts with case-carburized gears are endurance-limited by contact/bending; life factors Z_NT/Y_NT taken as 1.
- **Gear misalignment** from shaft deflection (S-22…S-31) makes K_Hβ 1.15 optimistic → S-02, S-06, S-07 are upper-bound estimates of capacity; tooth contact pattern not verified.
- **Housing** strength/stiffness, bearing-bore alignment, bolt pattern (assumed A-24), flange/gasket compression: NOT CHECKED by FEA; bolt/gasket results are indicative.
- **Synchroniser hub splines**, clutch spline, output flange: no geometry → NOT CHECKED.
- **Axial arrangement** (7207 single at qty 1, single 30208): cannot take reversed thrust (overrun; push-off) — design gap, not a stress verdict.
- **Raceway hardness**: output free-gear seats (d40), CS and input journals (d35), reverse idler pin (d25) run directly on needle bearings → must be hardened/ground ≥ 58 HRC (or inner rings) — NOT CHECKED (no heat-treatment spec in `tmt_params`).
- Thermal, lubrication film, seals, impact/abuse loads (dump-clutch), NVH: NOT CHECKED.
- Self-weight / gravity load case: qualitatively negligible vs 10–25 kN gear forces; not computed numerically.

## 7. Overall verdict

| Area | Verdict | Evidence |
|---|---|---|
| Gear tooth strength at design torque 525 N·m | **FAIL** (1st contact 0.97, 1st bending 0.89; reverse 0.52–0.67) / PASS for input, 3rd, 5th and 2nd (ME) | S-01…S-07 |
| At rated torque 350 N·m (K_A 1) | PASS for all helical gears (1st marginal 1.45/1.34 ME); **FAIL** reverse (0.84/0.78) | §2 |
| Shaft strength | **PASS** (max 491.6 MPa output 1st, SF 1.02; CS 115 MPa; input 108 MPa) | S-08…S-20 |
| Shaft deflection at mesh | **FAIL** (output 0.33–1.60 mm; CS 0.07–0.45 mm vs 0.10 mm limit; input PASS) | S-21…S-31 |
| Bearings — duty cycle (ASSUMED) / static | **PASS** (10,278–195,592 h vs 2,000 h; static s0 ≥ 2.30); design-torque continuous life 29–1,072 h low by nature of K_A = 1.5 | S-32…S-38 |
| Dogs, pins, fork, rails, bolts | **PASS** (dogs at ≥6 lugs; pin SF 2.07; fork 3.3; rail stress 2.3; bolts 1.83) with rail span note | S-39…S-45 |
| Reverse gear fixing | **FAIL (indicative)** — spline required | S-46 |
| FEA | **NOT RUN** | §5 |

**Overall: CONDITIONAL — NOT READY FOR RELEASE.** The layout is sound in torque capacity for the helical gear train at rated torque, but four items block release: (1) output and countershaft torsional/bending stiffness (deflection 3–16× limit), (2) reverse gear train strength even at rated torque, (3) 1st gear margin at design torque (0.89–0.97), (4) axial thrust arrangement + reverse gear fixing + undefined splines. Recommended actions: re-layout support span or increase diameters, redesign reverse gears (module/teeth/face width), verify ME material certificate or increase 1st gear face width to ≥ 51 mm, define 2-bearing axial location, replace reverse key with spline.
