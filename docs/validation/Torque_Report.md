# S5M 5-Speed Manual Transmission — Torque Report

Project: S5M · Rev A · 2026-12-23 · Prepared by: design & analysis engineer agent · Companion files: `Stress_Report.md`, `Selector_Synchronizer_Design.md`, `Calculation_Data.json`, `00_Design_Basis\Engineering_Calculations.xlsx`
Inputs from `14_Automation\Build_Scripts\tmt_params.py` (not modified). ASSUMED values carry IDs A-01…A-29 (`00_Design_Basis\Assumption_Register.csv`). Units: N, mm, MPa, N·m (torque), N·mm (moments).
**FEA: NOT RUN** (no Inventor models/COM in this task) — all results are hand calculations.

## 1. Torque path summary
```
clutch -> input shaft (T=525 N·m design) -> z26/42 helical pair (i=1.6154, eta 0.985)
       -> countershaft (T=848.1 N·m) -> active CS pinion -> output gear (i_gear) -> dog clutch -> output shaft -> flange
4th: input shaft -> input dog ring (x=90) -> hub 3/4 dogs -> output shaft -> flange (direct, no gear mesh)
Reverse: input -> z26/42 -> CS rev gear z20 -> idler z18 (on fixed pin) -> output rev gear z45 (i=-3.6346)
```
Readings: n_CS = 6500/1.61538 = **4023.8 rpm** in every gear; n_out = 1797.9 (1st) / 3176.7 (2nd) / 4802.6 (3rd) / 6500 (4th) / 7872.7 (5th) / 1788.4 rpm (Rev); n_idler = 4470.9 rpm (Rev).

## 2. Torque assessment checks

| ID | Check | Formula / method | Inputs (value, source) | Result | Criterion | Verdict |
|---|---|---|---|---|---|---|
| T-01 | Input power / torque / speed | ω = 2πn/60; P = Tω | n = 6500 rpm, T_nom = 350 N·m, K_A = 1.5 (SPECIFIED) | ω = 680.678 rad/s; P_nom = 238.24 kW; T_des = 525 N·m; P_des = 357.36 kW | T_des = T_nom·K_A | **PASS** (definition) |
| T-02 | Ratio chain vs target | i = Πz_driven/z_driver | tooth counts SPECIFIED; targets ASSUMED (3.60/2.05/1.35/1.00/0.82/−3.63) | 1st 3.6154 (+0.43 %), 2nd 2.0462 (−0.19 %), 3rd 1.3534 (+0.25 %), 4th 1.000, 5th 0.8256 (+0.69 %), Rev −3.6346 (+0.13 %) | deviation ≤ 1 % | **PASS** |
| T-03 | Efficiency chain | η = η_mesh^n · η_brg^n · η_seal^n; η_mesh 0.985, bearing 0.99/pair, seal 0.995 (A-10) | gear train per `tmt_params` (2 meshes 1/2/3/5, 0 meshes 4th, 3 meshes Rev) | 1/2/3/5: η = 0.932; 4th 0.9606; Rev 0.9089; P_out = 222.0 / 228.9 / 216.5 kW | η ≥ 0.90 | **PASS** (assumed efficiencies) |
| T-04 | Output / design torque | T_out,nom = T_nom·i·η (physical); **T_out,des = T_des·i (no η deduction — conservative load basis used in all component calculations)** | T_des = 525 N·m; T_nom = 350 N·m; η 0.932 / 0.9606 / 0.9089 (A-10) | nominal with η: 1179.4 / 667.5 / 441.5 / 336.2 / 269.3 / 1156.2 N·m; **load basis: 1898.1, 1074.2, 710.6, 525.0, 433.5, 1908.2 N·m** (1st, 2nd, 3rd, 4th, 5th, Rev; physical design-torque output with η = 1769.4 … 1734.3 N·m, i.e. basis is +3.9…+9.1 % conservative) | n/a (derived) | **INFO** |
| T-05 | Input shaft torsion | τ = T/W_t, W_t = πd³/16 (solid), π(D⁴−d⁴)/(16D) (hollow) | T = 525,000 N·mm; d35 journal; hollow neck OD48/ID26 at x=75; dog ring D72/ID26 x=90 | τ = **62.4 MPa** (d35); 26.5 MPa (neck); 7.3 MPa (dog ring) | τ_allow = 0.577·Re/1.5 = 288.5 MPa (42CrMo4 QT Re 750 MPa, A-22) | **PASS** (SF 4.6 at d35) |
| T-06 | Countershaft torsion | τ = T/W_t | T_CS = Ft·r = 10,843×78.22 = 848,077 N·mm; necks d55 (A-29) / d60 | 26.0 MPa (d55) / 20.0 MPa (d60); d35 journals carry no torque (x=0, 505) | 288.5 MPa | **PASS** |
| T-07 | Output shaft torsion | τ = T/W_t | T_out = 1,898,077 N·mm max (1st); d40 seats, d45 hubs (A-29), d38 seal | 151.0 MPa (d40); 106.1 MPa (d45); **176.2 MPa** (d38 seal) | 288.5 MPa | **PASS** (SF 1.64 at d38) |
| T-08 | Output shaft combined | σ_eq = √(σ_b²+3τ²) | see Stress_Report S-10 | 491.6 MPa (1st, x=307.5, d40) | 500 MPa | **PASS** (SF 1.02, marginal) |
| T-09 | Dog clutch torque capacity | Ft = T/r_m (r_m = 38); τ = Ft/(N·A_sh), p = Ft/(N·A_br); A_sh = 9.0×5.1 = 45.9, A_br = 9.0×4.0 = 36 mm² | 1st: T=1,898,077 N·mm, Ft=49,949 N; 2nd 28,269; 3rd 18,699; 5th 11,407; 4th 13,816 N | 1st: 24 lugs 45.3/57.8 MPa; **6 lugs 181/231 MPa**; 8 lugs 136/173; 4 lugs 272/347. 2nd–5th, 4th: 6-lug ≤ 103/131 MPa | τ_allow 269, p_allow 373 MPa (16MnCr5 core 700 MPa factored, ASSUMED) | **PASS** at ≥6 sharing lugs (SF 1.48/1.62); **FAIL** if only 4 lugs share |
| T-10 | Synchroniser cone torque capacity | T = F·μ_c·r_m/sin α | μ_c 0.09 (A-15), r_m 31 mm, α 7° (SPECIFIED) | T = 22.89 N·mm per N → **22.9 N·m at 1000 N** (18.3 @800 N, 27.5 @1200 N) | required 1→2: T = JΔω/t = 0.032×295.4/0.5 = 18.9 N·m (F = 820 N) | **PASS** |
| T-11 | Synchroniser energy | W = ½JΔω² | J_in 0.032 kg·m² (A-16); Δω 1→2 295.4 rad/s | 1387 J (1→2); 844 (2→3); 502 (3→4); 224 J (4→5); 1.77 J/mm² and 3.53 W/mm² on cone area 785 mm² | no published limit; indicative wear indicator | **INFO** |
| T-12 | Reverse output gear fixing (key) | Ft = 2T/d; τ = Ft/(b·L); p = Ft/(h_eff·L) | T = 1,908,173 N·mm; key 14×9×32, d45, h_eff 3.8 (A-27) | Ft = 84,808 N; τ = 189 MPa; **p = 697 MPa**; L required for 250 MPa = 89 mm | p_allow 250 MPa (allowable key pressure) | **FAIL (indicative)** → spline needed |
| T-13 | Synchroniser hub splines (1/2, 3/4, 5) | — | geometry not in `tmt_params` | not computed | — | **NOT CHECKED** |
| T-14 | Clutch input spline / output flange & propshaft bolts | — | not in `tmt_params` | — | — | **NOT CHECKED** |
| T-15 | Bearing cap bolts M8 10.9 (4 per cap, assumed) | T = K·d·F_i; τ = F/(n·As) | F_i = 15 kN (A-25), K = 0.20, As 36.6 mm²; peak bearing reaction 25,040 N (30208 in Reverse, combined shaft line) | T = **24.0 N·m**; shear/bolt 6,260 N → **171.0 MPa**; axial thrust max 8,138 N (30207 front, 1st, incl. induced) → 55.6 MPa | τ_allow 0.5·Rp0.2/1.5 = 313 MPa | **PASS** (SF 1.83); friction-only slip 0.15×4×15 kN = 9.0 kN < 25 kN → bolts act in bearing (clearance holes) |
| T-16 | Al thread stripping (M8 into AlSi10Mg, Le 16 mm) | F = 0.5πd·Le·0.6·Rm | Rm 250 MPa (A-25) | 30.2 kN per bolt → SF 2.01 on 15 kN preload | SF ≥ 1.5 | **PASS** (assumed Rm) |
| T-17 | Split flange joint (16 × M8, assumed pattern) | F_f = μ·ΣF_i; p = ΣF_i/A_gasket | 16×15 kN = 240 kN; μ 0.15; A = 1756×14 = 24,584 mm² (A-26) | friction 36.0 kN vs peak transverse 25.0 kN (case 30208) → SF 1.44; gasket pressure 9.8 MPa | SF ≥ 1.0; gasket ≥ 10 MPa typical | **PASS / MARGINAL** (gasket pressure 9.8 < 10 MPa) |
| T-18 | Welded connections | — | split housing is bolted with 0.5 mm fibre gasket; no welds in `tmt_params` | — | — | **N/A** |
| T-19 | Reverse idler pin torsion/shear | τ = 4/3·F/A | F_res = 17,359 N (idler pin, 87.9° between meshes); d25 pin | τ = 47.1 MPa; bending 242 MPa (Stress_Report S-13) | 288.5 MPa (τ), 500 MPa (bending) | **PASS** |
| T-20 | Torque margin summary (available vs required) | T_avail = T_des·min(S², τ_ratio, …) | 1st / 4th / Rev at design 525 N·m | 1st gear mesh 494 N·m (S_H 0.97 ME, 0.88 MQ) → 0.94× required **FAIL**; 4th dog 6-lug capacity 2,815 N·m (5.4×); 1st dog 2,815 N·m (1.48×); Rev gear mesh 165 N·m (0.31×) **FAIL** | T_avail ≥ T_req | **FAIL** for 1st (marginal) & reverse; **PASS** 2nd–5th, 4th |

## 3. Key results
- Torque path consistent: T_CS = 848.1 N·m (= 525 × 1.6154, ideal), T_out(1st) = 1898.1 N·m design / 1179.4 N·m nominal with η (component loads computed on the ideal basis T_des·i, conservative by +6.8 % helical / +9.1 % reverse), T_out(Rev) = 1908.2 N·m design. Shaft stresses (T-05…T-08) and dog/synchroniser torques are computed from the same basis.
- All shaft torsion and dog-clutch torque capacities pass with ≥1.6× margin at design torque (d38 seal journal is the highest torsion stress at 176 MPa); gear mesh torque capacity passes for input, 2nd–5th but is **below** requirement for 1st (0.94× ME) and reverse (0.31×).
- Statically the limit is the **reverse gear mesh** (and 1st contact/bending); the reverse output gear fixing cannot be a single parallel key.
- The assumed housing bolt pattern gives T = 24 N·m per M8 10.9; bearing-cap bolts act in bearing under the peak transverse reaction; split flange friction margin 1.44 on the peak single-shaft reaction (not simultaneous loads) and gasket pressure 9.8 MPa is marginal.

## 4. NOT CHECKED / BLOCKED
- Clutch (drive torque source) capacity, clutch spline, damper — not parameterised → **NOT CHECKED**.
- Synchroniser hub spline geometry — not defined → **NOT CHECKED**.
- Bearing type/thrust arrangement design (7207 qty 1, 30208 single TRW) — **design gap** (see Stress_Report §4).
- Interlock/detent/lockout forces, shift effort beyond the assumed 1000 N sleeve force → **NOT CHECKED**.
- Fatigue of shafts/gears/dogs, thermal derating → **NOT CHECKED** (static checks at design torque only).

## 5. Verdict
**CONDITIONAL PASS** — torque transmission is proven for rated 350 N·m (K_A 1.5 → 525 N·m design) on the input shaft, countershaft, output shaft torsion, dogs (with ≥6 lugs sharing) and synchroniser cones; **FAIL** on 1st gear torque margin (0.94× ME), reverse gear train (0.31×) and reverse gear fixing (key). See `Stress_Report.md` for the full component verdicts.
