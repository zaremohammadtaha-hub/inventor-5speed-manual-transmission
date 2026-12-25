# S5M 5-Speed Manual Transmission — Selector & Synchroniser Design

Project: S5M · Rev A · 2026-12-23 · Prepared by: design & analysis engineer agent
Companion evidence: `Calculation_Data.json → selector, synchronizer, dog_teeth`, `Stress_Report.md` (§4.3), `Selector_Bolts_Connections` / `Synchronizer_Dogs` sheets of `Engineering_Calculations.xlsx`.
Geometry from `tmt_params.py` (SPECIFIED): SYNC, RAILS, shafts; assumptions A-15…A-23. Units: mm, N, N·m, MPa.

## 1. Selector layout (as specified)
| Rail | y (mm) | Rail x (mm) | Fork at (mm) | Travel (mm) | Function |
|---|---|---|---|---|---|
| 1_2 | −45 | 260 | hub 1/2 x = 260 | 9.5 | 1st ↔ 2nd synchroniser (single sleeve, both sides) |
| 3_4 | −15 | 110 | hub 3/4 x = 110 | 9.5 | 3rd ↔ 4th synchroniser |
| 5 | +15 | 353 | hub 5 x = 353 | 9.5 | 5th ↔ neutral (single side; neutral is the other end) |
| R | +45 | 500 | reverse idler x = 500 | **49.0** | reverse idler sliding into mesh (non-synchronised) |

- Rails Ø12 at z = 100, pitch 30 mm in y (−45/−15/+15/+45); fork arm length from rail axis to main axis = 100 mm (z = 100 → z = 0, A-18).
- Sleeve groove: OD 84 / width 8; sleeve OD 92; fork prongs engage the groove (pad area 2 × 8 × 4 = 64 mm², A-20).
- H-gate (lever) geometry, detent positions, interlock and reverse lockout are **not parameterised in `tmt_params`** → mechanism design NOT CHECKED (requirements §5).

## 2. Sleeve travel budget (per synchroniser)
| Component | Value (mm) | Check |
|---|---|---|
| Blocker free play before dog engagement (`SYNC_BLOCK_GAP`) | 0.5 | 0.5 |
| Dog engagement (`SYNC_TRAVEL − SYNC_BLOCK_GAP`) | 9.0 | = `SYNC_DOG_LEN` 9.0 → full dog overlap at end of travel |
| Total sleeve travel (`SYNC_TRAVEL`) | 9.5 | 0.5 + 9.0 = 9.5 ✓; no overtravel margin on the dog |
| Dog teeth: 24 × (tip R40 / root R36) → height 4.0; lug width 5.1; slot 5.5; lug inner R 36.4; sleeve bore R 40.4 | — | circumferential flank clearance 5.5 − 5.1 = **0.4 mm** (limits load sharing to ~6 lugs, §4); radial clearance 0.4 mm |
| Hub half-width 11, dog start 16, dog length 9, face offset 25, sleeve width 32 | — | dog rings sit 5 mm clear of the hub face (16 − 11); sleeve (32) covers hub (22) + 5 mm each side when centred → engagement 9.0 mm on one side when shifted |

**Observation:** the 0.4 mm dog flank clearance is large for 24 lugs on a 38 mm mean radius (arc pitch = 2π·38/24 = 9.95 mm): only about 6 lugs can be in contact at once (see §4). No blocking-ring index/lead-chamfer geometry is parameterised → blocker torque and pre-engagement are NOT CHECKED.

## 3. Synchroniser cone capacity
Cone: mean diameter 62 mm (r_m = 31), cone angle α = 7°, ring width 4 mm, material CuSn6/special brass, μ_c = 0.09 (A-15).
- Synchronising torque: **T = F·μ_c·r_m / sin α = F × 0.09 × 31 / sin 7° = F × 22.89 N·mm per N**
  → 300 N: 6.9 N·m · 800 N: **18.3 N·m** · 1000 N: **22.9 N·m** · 1200 N: **27.5 N·m**.
- Non-locking condition: α > atan(μ) → μ_crit = tan 7° = **0.1228**; μ_c 0.09 → **PASS** (margin 0.033). At μ = 0.12, atan = 6.84° → only 0.16° margin: verify ring friction pair and oil additive.
- Cone area (for heat/wear): A = π·D·b_cone/cos α = π × 62 × 4 / cos 7° = **785 mm²** (b_cone = ring width 4, ASSUMED full contact).

### Shift work (input-referred inertia J_in = 0.032 kg·m², A-16; shift time 0.5 s, A-17)
Δω is the input-shaft speed change when the next gear is engaged at the same output speed: Δω = |ω_in − n_out·i_new·2π/60| (old gear determines n_out).

| Shift | Δω (rad/s) | T_sync = JΔω/0.5 s (N·m) | F_req (N) | t at 1000 N (s) | Energy ½JΔω² (J) |
|---|---|---|---|---|---|
| 1→2 | 295.4 | 18.8 | **820** | 0.41 | 1387 |
| 2→3 | 230.4 | 14.6 | 640 | 0.32 | 844 |
| 3→4 | 177.8 | 11.3 | 493 | 0.25 | 502 |
| 4→5 | 118.7 | 7.5 | 329 | 0.16 | 224 |

- Worst shift 1→2: F_req 820 N ≤ 1000 N assumed sleeve force (A-17) → **PASS**; cone torque capacity at 1000 N = 22.9 N·m > 18.8 N·m required (SF 1.22 on force).
- 1→2 energy density 1387 J / 785 mm² = **1.77 J/mm²**; mean power density = 1387/0.5/785 = **3.53 W/mm²** — indicative molybdenum/brass synchroniser ring values (no project limit given) → acceptable with oil-bath lubrication (thermal NOT CHECKED).
- Assumption sensitivity: J_in (A-16) scales T_req, F_req and energy linearly; if the clutch disc inertia is 0.02 instead of 0.010 kg·m², F_req rises to ≈ 880 N (still < 1000 N). The CS cluster contribution is small after reflection (0.049/1.6154² = 0.0188).

## 4. Dog clutch capacity (synchroniser engagement, 9.0 mm)
Per-lug load: Ft = T/r_mean (r_mean = 38); shear τ = Ft/(N·9.0×5.1), bearing p = Ft/(N·9.0×4.0). Allowables (16MnCr5 core 700 MPa, ASSUMED, factored): τ_allow 269 MPa, p_allow 373 MPa.

| Gear | T (N·m) | Ft (N) | 24 lugs uniform τ/p (MPa) | 6 lugs τ/p (MPa) | 4 lugs τ/p (MPa) | Verdict |
|---|---|---|---|---|---|---|
| 1st (hub 1/2) | 1898.1 | 49,949 | 45.3 / 57.8 | **181 / 231** | 272 / 347 | **PASS** at ≥6 lugs (SF 1.48/1.62); FAIL shear at 4 lugs |
| 2nd (hub 1/2) | 1074.2 | 28,269 | 25.7 / 32.7 | 103 / 131 | 154 / 196 | **PASS** |
| 3rd (hub 3/4) | 710.6 | 18,699 | 17.0 / 21.6 | 68 / 87 | 102 / 130 | **PASS** |
| 5th (hub 5) | 433.5 | 11,407 | 10.4 / 13.2 | 41 / 53 | 62 / 79 | **PASS** |
| 4th (input dog ring) | 525.0 | 13,816 | 12.5 / 16.0 | 50 / 64 | 75 / 96 | **PASS** |

With the specified 0.4 mm flank clearance, 6 effective lugs is a reasonable assumption for 1st gear; 4 effective lugs would only be tolerable for 2nd–5th. **Requirement:** control dog flank clearance/indexing (or use 12-lug engagement) so that ≥ 6 lugs share in 1st; 1st gear is the governing dog (SF 1.48). Dog teeth are static-checked at design torque only (impact/shift abuse and wear NOT CHECKED).

## 5. Selector components (assumed geometry A-18…A-22; F_shift = 1000 N)
| Item | Formula | Result | Allowable | Verdict |
|---|---|---|---|---|
| Fork prong (each 10 × 14 mm, arm 100 mm, F/2 per prong) | M = 500 × 100 = 50,000 N·mm; W = 10×14²/6 = 326.7 mm³; σ = M/W | **153.1 MPa** | 500 MPa (Re 750/1.5) | **PASS** SF 3.27 |
| Fork pad pressure | p = 1000 N / 64 mm² | 15.6 MPa | 30 MPa (assumed guide surface) | **PASS** |
| Shift rail Ø12, span 150 mm (A-19) | M = FL/4 = 37,500 N·mm; W = πd³/32 = 169.6 mm³; σ = M/W; δ = FL³/(48EI), I = 1,017.9 mm⁴ | σ **221.0 MPa**; δ **0.34 mm** | 500 MPa; δ ≤ 0.10 mm | stress **PASS** SF 2.26; **deflection FAIL** at 150 mm span → boss span ≤ **~100 mm** gives δ ≤ 0.10 mm (δ ∝ L³) |
| Reverse idler pin Ø25 (A-21: span 100, load 31 mm from support) | M = Fab/L = 371,309 N·mm; σ = 32M/πd³; τ = 4F/(3A) | σ 242.1 MPa; τ 47.1 MPa; δ 0.067 mm | 500 MPa; 0.10 mm | **PASS** SF 2.07 |

- Rail deflection is indicative (support boss spacing not in `tmt_params`); it does not by itself cause failure, but excessive rail bending can make the fork pads rub the sleeve groove → keep boss span ≤ 100 mm.
- Rail Ø12 in bending at 1000 N has SF 2.26; combined bending + torsion of the fork shaft/selector shaft (not parameterised) NOT CHECKED.

## 6. Reverse gear selection
| Check | Value | Verdict |
|---|---|---|
| Idler axial travel (neutral shift 49 mm) | engaged span x 431–471 (b 40); neutral span x 480–520 | SPECIFIED |
| Neutral clearance to housing rear wall (x = 522) | **2.0 mm** | **PASS (tight)** — requires positive stop/rail travel control; tolerance stack must be < 2 mm |
| Engaged clearance to 5th gear teeth (5th gear edge x = 395 + 17 = 412) | 19 mm | **PASS** |
| Idler z18 undercut limit at α 25°: z_min = 2/sin²25° | 11.20 < 18 | **PASS** (no undercut) |
| Idler speed / output speed in reverse | 4470.9 rpm / 1788.4 rpm | — |
| Idler pin stress | 242.1 MPa (SF 2.07) | **PASS** |
| Reverse idler needle K25x33x20 | Fr 17,359 N, L10h 16.3 h at design torque (0.5 % duty share → 126,570 h mixed), s0 2.30 | **PASS** |
| Synchronisation | **none** — sliding idler, no synchroniser: reverse must only be selected at standstill | requirement |
| Reverse lockout gate | not parameterised | **NOT CHECKED** |

## 7. NOT CHECKED / requirements on the mechanism design
1. **Interlock** (only one rail movable at a time) and **detent** (rail held in each of 3 positions; typical 150–300 N release force) — geometry not in `tmt_params` → NOT CHECKED.
2. **Reverse lockout** gate (must prevent reverse above crawl speed; recommended ≤ 30 km/h defeat) — NOT CHECKED.
3. **Blocking-ring indexing / lead chamfer / pre-engagement torque** — ring geometry not parameterised → NOT CHECKED; cone non-locking margin at μ 0.12 is only 0.16° → verify friction pair.
4. **Shift lever H-gate kinematics**, cable/rod linkage, shift effort at the knob — NOT CHECKED.
5. **Sleeve groove contact stress** on the fork pads and groove wear, lubrication — NOT CHECKED.
6. **Dog tooth impact / engagement under power, wear and abuse** — static only.

## 8. Verdict
| Area | Verdict |
|---|---|
| Synchroniser cone torque capacity (1→2 worst: 18.8 N·m req vs 22.9 N·m at 1000 N) | **PASS** (SF 1.22 on force; μ 0.09 < 0.1228 non-locking) |
| Dog clutch (≥6 lugs sharing) | **PASS** (1st 181/231 MPa vs 269/373; SF 1.48) — control flank clearance |
| Fork, pad, rail strength, idler pin | **PASS** (SF 2.1–3.3) |
| Rail deflection | **FAIL** at assumed 150 mm boss span → keep span ≤ 100 mm |
| Travel budget 0.5 + 9.0 = 9.5 mm, full dog overlap | **PASS** |
| Reverse idler clearances (2.0 mm to rear wall; 19 mm to 5th) | **PASS (tight)** |
| Interlock / detent / reverse lockout / blocking-ring detail | **NOT CHECKED** — not parameterised; must be designed and verified |
