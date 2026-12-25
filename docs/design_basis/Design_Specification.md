# S5M 5-Speed Manual Transmission — Design Specification (Design Basis)

Project: S5M custom 5-speed manual transmission (transaxle-type 2-shaft layout with integral countershaft cluster) · Rev A · Date 2026-12-23
Prepared by: design & analysis engineer agent · Status: **CONDITIONAL** (calculations complete; no FEA - see Stress_Report §5)
Source of truth: `14_Automation\Build_Scripts\tmt_params.py` (read only, not modified). All numbers in `15_Validation_Reports\Calculation_Data.json`, `00_Design_Basis\Engineering_Calculations.xlsx`, `Gear_Ratio_Calculations.csv`, `Parameter_Register.csv`, `Assumption_Register.csv`.

## 1. Function and duty
- Light-duty passenger/utility vehicle manual gearbox, 5 forward speeds (4th direct, 5th overdrive) + sliding-idler reverse.
- Input: rated torque **350 N·m**, max speed **6500 rpm**, service factor **K_A = 1.5** → **design torque 525 N·m** (SPECIFIED in `tmt_params`).
- Power: P_nom = 350 × 680.678 / 1000 = **238.2 kW**; P_des = 525 × 680.678 / 1000 = **357.4 kW** (ω = 2π·6500/60 = 680.678 rad/s).
- Layout (x = axial station, mm): input shaft 7207-BECBP front bearing x = 0, input pinion z26 at x = 45; countershaft (CS) on 30207 pair x = 0 / 505 with gears at x = 45 (z42), 153 (3rd z37), 215 (2nd z30), 307.5 (1st z21), 395 (5th z45), 451 (reverse z20); output shaft supported by pilot needle bearing K20x26x17 at x = 80 (inside input bore) and 30208 at x = 505, with free gears 3rd (153), 2nd (215), 1st (307.5), 5th (395) on K40x48x20 needle bearings, synchroniser hubs at 110 (3/4), 260 (1/2), 353 (5), flange 545–585.
- Housing: AlSi10Mg, x −12…522, y −232…112, z −110…122, wall 7, split at z = 0, 0.5 mm fibre gasket.
- Lubrication oil-bath splash (not parameterised → thermal/lubrication NOT CHECKED).

## 2. Specified inputs (from `tmt_params.py`)
| Item | Value | Status |
|---|---|---|
| Rated / design torque | 350 / 525 N·m | SPECIFIED / DERIVED |
| Input speed | 6500 rpm | SPECIFIED |
| Helical gears | m_n 3.5, α_n 20°, β 20° (input RH, CS LH, output RH), x = 0, h_a* = 1.0, h_f* = 1.25, ρ_f = 0.38, backlash 0.10 | SPECIFIED |
| Reverse gears | spur m 3.5, α 25°, z 20 (CS) / 18 (idler, centre Y −93.850, Z +57.855) / 45 (out), a1 66.50, a2 110.25, b = 40, idler neutral shift 49 mm | SPECIFIED |
| Stations and face widths | input 45 (40), hub 3/4 110, 3rd 153 (36), 2nd 215 (40), hub 1/2 260, 1st 307.5 (45), hub 5 353, 5th 395 (34), reverse 451 (40) | SPECIFIED |
| Synchronisers | hub half-width 11, blocker gap 0.5, ring width 4, dog start 16, dog len 9, face offset 25, sleeve width 32, travel 9.5 specified (8.8 realized in Rev A.2 CAD), 24 teeth, tip R40 / root R36, slot 5.5, lug 5.1, lug inner R 36.4, sleeve bore R 40.4, OD 92, groove OD 84 × 8, cone mean Ø62, cone angle 7° | SPECIFIED |
| Shafts | input: journal d35, bore d26 (66…94, bottom 66), rear end 94, front tip −100, seal journal −28…−8; CS journals d35; output: nose d20 from 66, rear end 585, flange 545…585, seal 520…542, free-gear seats d40, gear bore d48 (needle OD), cage width 20 | SPECIFIED |
| Selector | 4 rails d12 at z = 100, y = −45 / −15 / +15 / +45; travel 9.5 specified / 8.8 realized in Rev A.2 CAD (reverse 49) | SPECIFIED |
| Bearings | 7207-BECBP ×1 (input x = 0), 30207 ×2 (CS), 30208 ×1 (output x = 505), K20x26x17 ×1 (pilot x = 80), K40x48x20 ×4 (free gears), K25x33x20 ×1 (idler) | SPECIFIED |
| Materials | gears 18CrNiMo7-6 case-carburized ("ISO 6336 ME quality assumed"), shafts 42CrMo4 QT, sync hub 16MnCr5 carburized, ring CuSn6, housing AlSi10Mg, forks 42CrMo4, fasteners 10.9, gasket 0.5 mm fibre | SPECIFIED |

## 3. Derived design data
- m_t = 3.5/cos20° = **3.72462 mm**; α_t = atan(tan20°/cos20°) = **21.1728°**; a = m_t(26+42)/2 = **126.637 mm**.
- Gear ratios (exact): input pair 42/26 = 1.61538; **1st 47/21 → 3.6154** (target 3.6, +0.43 %); **2nd 38/30 → 2.0462** (2.05, −0.19 %); **3rd 31/37 → 1.3534** (1.35, +0.25 %); **4th 1.000** (direct); **5th 23/45 → 0.8256** (0.82, +0.69 %); **Reverse −(42/26)(45/20) = −3.6346** (−3.63, +0.13 %). All within 0.7 % of the ASSUMED targets.
- Output speed (rpm): 1797.9 / 3176.7 / 4802.6 / 6500 / 7872.7 / 1788.4 (reverse). CS speed = 6500/1.61538 = **4023.8 rpm** in all gears.
- Efficiencies (A-10, η = 0.985 per helical mesh × 0.99 per shaft support × 0.995 per seal): **η = 0.932** (1st/2nd/3rd/5th, 2 meshes), **0.9606** (4th direct), **0.9089** (Reverse, 3 meshes). Nominal output power P_out = T_nom·i·η·ω_out = **222.04 kW** (1st/2nd/3rd/5th), 228.86 kW (4th), 216.52 kW (Reverse).
- Output torque (N·m): **nominal (with η)** T_out,nom = T_nom·|i|·η = 1179.4 / 667.5 / 441.5 / 336.2 / 269.3 / 1156.2 (Rev). **Design basis used for all component loads and stresses (conservative, efficiency not deducted)** T_out,des = T_des·|i| = **1898.1 / 1074.2 / 710.6 / 525.0 / 433.5 / 1908.2**; with η deducted the physical design-torque output would be 1769.4 / 1001.2 / 662.2 / 504.3 / 404.0 / 1734.3 N·m. Using T_des·i overstates gear/shaft/dog/bearing loads by +6.8 % (helical gears), +9.1 % (reverse) and +3.9 % (4th) — on the safe side; nominal-torque component loads equal design loads ÷ 1.5 exactly.
- Gear diameters: input z26 d 96.84 (df 88.09); CS z42 d 156.43; 3rd CS z37 d 137.81 / out z31 d 115.46; 2nd CS z30 d 111.74 / out z38 d 141.54; 1st CS z21 d 78.22 / out z47 d 175.06; 5th CS z45 d 167.61 / out z23 d 85.67; rev CS z20 d 70, idler z18 d 63, out z45 d 157.5.
- Forces at design torque (N): input mesh Ft 10,843, Fr 4,200, Fa 3,946 (Fn 12,279); 1st 21,685 / 8,399 / 7,893 (Fn 24,558); 2nd 15,180 / 5,880 / 5,525; 3rd 12,308 / 4,767 / 4,480; 5th 10,120 / 3,920 / 3,683; reverse Ft 24,231, Fr 11,299 (spur, Fn 26,736). Reverse idler pin resultant 17,359 N (mesh angle 87.9°), idler torque 763.3 N·m at 4470.9 rpm.

## 4. Assumed inputs (register `00_Design_Basis\Assumption_Register.csv`, IDs A-01…A-29; Parameter_Register marks each ASSUMED)
Main assumptions and impact:
- **A-01/A-02** K_A = 1.5 (also in tmt_params SERVICE_FACTOR — confirmed by user as intended design input); dynamic factor K_V by AGMA 2001 Qv = 10 (K_V 1.58–2.00).
- **A-03/A-04** K_Hβ 1.15 helical / 1.20 reverse; K_Hα 1.0 (ε_β ≥ 1) / 1.1 spur; K_Fβ = K_Hβ^N, K_Fα = K_Hα^0.9.
- **A-05…A-08** Material allowables ISO 6336-5: MQ σ_Hlim 1500 / σ_Flim 430 MPa; **ME 1650 / 500 MPa (primary, per tmt_params "ME quality assumed")**; Z_NT = Y_NT = 1, Z_LZVR 0.95, Y_ST 2.0, Y_R 0.95, Z_W = Z_X = Y_X = Y_δrelT = 1, S_Hmin 1.1, S_Fmin 1.5 → σ_HP MQ 1295.5 / ME 1425 MPa; σ_FP MQ 544.7 / ME 633.3 MPa.
- **A-09** Tooth form factors Y_F/Y_S evaluated at virtual spur tooth tip load (rack-generated envelope + 30° tangent); validated z20 Y_F 3.29 → z25 3.10 → z40 2.84.
- **A-10** Efficiency η_mesh 0.985, bearing 0.99/pair, seal 0.995.
- **A-11/A-11b/A-12/A-14** Bearing catalogue C/C0 (7207-BECBP 43/31.5 kN, 30207 60.5/63 kN, 30208 75/80 kN, K20x26x17 18.5/27 kN, K40x48x20 40/60 kN, K25x33x20 27/40 kN); life model p = 3 ball/needle (+ 10/3 roller); **target L10h ≥ 2000 h** (A-14, supersedes preliminary A-12 1000 h).
- **A-13** Duty cycle: 1st 1 %, 2nd 5 %, 3rd 14 %, 4th 45 %, 5th 34.5 %, R 0.5 %; mean torque = 175 N·m (0.5 × rated = 1/3 of design).
- **A-15/A-16/A-17** Synchroniser cone μ 0.09; J_in = 0.032 kg·m² (clutch 0.010 + input 0.003 + CS 0.049/1.61538² = 0.0188); shift 0.5 s at F_a 1000 N.
- **A-18…A-23** Fork prong 10 × 14 mm, arm 100 mm; rail span 150 mm; fork pad 64 mm²; idler pin span 100 mm, load at 31 mm; rail/pin material Re 750 MPa; **mesh deflection limit 0.10 mm** (slope ≤ 0.001 rad at needle seats).
- **A-24…A-26** Housing bolt pattern 16 × M8 10.9 on split flange + 4 × M8 per bearing cap, Al thread engagement ≥ 16 mm; M8 data As 36.6 mm², Rp0.2 940 MPa (10.9), AlSi10Mg Rm ~250 MPa, K = 0.20, preload 15 kN; flange width 14 mm, gasket area 24,584 mm².
- **A-27/A-28** Reverse output gear fixing assumed single key 14 × 9 × 32 at d45 (indicative); synchroniser hub spline NOT DEFINED.
- **A-29** (in `Parameter_Register.csv`) Shaft diameters not in `tmt_params`: CS necks d55/d60, output hub seats d45, reverse hub d50, seal journal d38, input neck OD 48 — ASSUMED.

## 5. Analysis method and acceptance criteria
- Units: N, mm, MPa, N·mm, N·m for torque; internal length cm never used (no Inventor).
- Gear strength: ISO 6336-2/-3 structural factors (Z_H = 2.371 helical / 2.285 spur 25°; Z_E = 189.81; Z_ε, Z_β; Y_F, Y_S, Y_β, Y_ε), safety factors defined against σ_HP/σ_FP which already contain S_Hmin 1.1 / S_Fmin 1.5 → **PASS iff S_H ≥ 1.0 and S_F ≥ 1.0** at design torque 525 N·m; nominal-torque values = design × 2/3.
- Shafts: simply supported beams (combined input+output shaft line supported at x = 0 and x = 505 through the pilot bearing at x = 80), σ_b = M/W, τ = T/(2W), σ_eq = √(σ_b² + 3τ²), allow Re/1.5 = 500 MPa (42CrMo4 QT Re 750 MPa ASSUMED); deflection by virtual work with stepped EI.
- Bearings: ISO 281 L10 = (C/P)^p, P per catalogue rules; static s0 = C0/P0; duty-cycle mixed life 1/Σ(share/L).
- Dog clutch: shear τ = F/(9.0 × 5.1), bearing p = F/(9.0 × 4.0) on the lug, allow 269 / 373 MPa (16MnCr5 core 700 MPa factored, ASSUMED).
- Synchroniser: T = μ_c·r_m/sin α per N of sleeve force.
- Bolts: T = K·d·F_i; friction capacity μ·ΣF_i; thread stripping in Al.
- **FEA (Inventor Stress Analysis): NOT RUN** — no CAD models exist for this task and Inventor/COM use was excluded; all verdicts rest on hand calculations.

## 6. Deliverables
| File | Content |
|---|---|
| `00_Design_Basis\Design_Specification.md` | this document |
| `00_Design_Basis\Gear_Ratio_Calculations.csv` | ratios, targets, speeds, torques, efficiencies |
| `00_Design_Basis\Parameter_Register.csv` | all parameters with SPECIFIED / DERIVED / ASSUMED status |
| `00_Design_Basis\Assumption_Register.csv` | A-01…A-29 value, basis, impact |
| `00_Design_Basis\Engineering_Calculations.xlsx` | 8-sheet calculation workbook |
| `15_Validation_Reports\Torque_Report.md` | torque/power/speed chain, torque-path checks, bolt torque |
| `15_Validation_Reports\Stress_Report.md` | gear, shaft, bearing, pin, dog, bolt hand calculations |
| `15_Validation_Reports\Selector_Synchronizer_Design.md` | shift mechanism geometry, synchroniser capacity, clearances |
| `15_Validation_Reports\Calculation_Data.json` | full machine-readable results |

## 7. Open design gaps (must be closed by the design owner)
1. **Shaft stiffness**: output shaft 425 mm span at d40 → 1.06–1.60 mm deflection in 1st (limit 0.10 mm); CS 0.30–0.45 mm; increase diameters / add support / shorten span.
2. **1st gear & reverse gear strength** at design torque 525 N·m (1st marginal: S_H(ME) 0.97, S_F 0.89; reverse fails even at 350 N·m). Increase face width (1st b ≥ 51 mm for S_F ≥ 1, ≥ 48 mm for S_H) or reduce K_A / rating.
3. **Axial location**: 7207-BECBP single row at qty 1 cannot take reversed thrust (overrun); BEARINGS note says "paired-face preloaded" → need qty 2 (universal pair, e.g. BECBP matched set) or double-row bearing; single 30208 likewise takes thrust in one direction only.
4. **Reverse output gear fixing** to output shaft: single key impossible (697 MPa) → spline.
5. **Synchroniser hub splines**, clutch input spline, output flange geometry: not specified.
6. **1st gear dog-clutch** load sharing: PASS only if ≥ 6 lugs share (6 lugs: 181/231 MPa vs 269/373 allow, SF 1.48/1.62); with 4 effective lugs shear reaches 272 MPa > 269 → specify small flank clearance / indexed lugs (ideal 24-lug: 45.3/57.8 MPa).
7. **Reverse idler neutral clearance** only 2.0 mm to housing rear wall (x 520 vs 522); engagement to 5th gear teeth 19 mm.
8. Thermal, lubrication, seals, interlock/detent/lockout mechanism: not parameterised → NOT CHECKED.
