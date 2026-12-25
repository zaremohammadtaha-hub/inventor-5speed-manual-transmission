
> **Rev A.2 note (closure):** after this check was written, CAD Rev A.2 reduced placed casing flange bolts from 28 to 24 (S5M-409 M8?30 total in S5M-310 = 40; S5M-413 washers = 28) by splitting front/rear flange lands around the shaft openings. All F-01 findings remain valid for the 24 flange bolts: O9 clearance holes in both halves, no nuts/tapped holes, under-head 30 mm vs 26.1 mm clamped stack ? no clamp (FAIL). Other findings (retainer/cover tap phase, lever-housing length, inspection bolts, plugs, dowels, IPT-only items) are unchanged.

# S5M 5-Speed Manual Transmission — Fastener Stack & Engagement Check

- **Date:** 2026-12-23 (closure phase). **No CAD, BOM or audited report was modified.**
- **Placement source of truth:** `14_Automation/Build_Scripts/tmt_build_subs.py` (S5M-310 block, lines 199–243; S5M-303/307/308 for the other hardware) — this check was computed for the Rev A.1 placements (flange 28; CAD Rev A.2 reduced the casing flange to 24 bolts - see the Rev A.2 note at the top, the F-01 finding is unchanged for all 24), whose fastener placements equal the build script (flange 28× M8×30 S5M-409, not M8×40; S5M-410/412/414/418/419 are **not placed anywhere**, BOM only; see `00_Design_Basis/BOM_Reconciliation.md`).
- **Hardware dimensions:** `work/hardware/hardware_notes.md` (modelled geometry of S5M-409…419): M8 SHCS head Ø13×8, under-head lengths 30 / 40 / 16, thread length b = 22 (M8×30, M8×40), full thread (M8×16), M10×35 head Ø16×10, b = 26; washers M8 8.4/16×1.6, M10 10.5/20×2.0; plug M18×1.5 hex AF24×8 (under-head seat at local z = 8) + shank Ø18×14 (z 8…22); breather M12×1.5 shank Ø12×7 (z 0…7) + hex AF17×4 (7…11) + cap Ø16×7 (11…18); dowel Ø8×24; snap rings Ø35×1.5 and Ø40×1.75.
- **Housing geometry:** `tmt_parts_housing.py` (outer X −30…522, Y −232…112, Z −110…128; interior X 15…495, Y −225…105, Z −102…118; front wall 45 mm (−30…15), rear wall 27 mm (495…522), top wall 10 mm (118…128); flange rim 12 mm each half, 16 wide; gasket model 0…0.8 (nominal 0.5 compressed); flange holes Ø9 clearance in **both** halves; upper dowel holes Ø8 only; front retainer X −42…−30 (12), rear cover X 522…534 (12), inspection cover Z 128…134 (6); lever housing Z 130…242).
- **Bolt mechanics (class 8.8 — as modelled — ISO 898-1; the BOM text claims grade 10.9 → inconsistency F-16):** A_s(M8) = 36.6 mm², R_p0.2 = 640 MPa, F_preload = 0.75·R_p0.2·A_s = **17.57 kN**, T = 0.20·d·F = **28.1 N·m** (10.9: 25.8 kN / 41.3 N·m; M10 8.8: A_s 58.0, 27.84 kN, 55.7 N·m). **Thread-engagement rule (hardware notes):** tapped Al ≥ 1.5–2 d (M8: 12–16 mm; M10: 15–20 mm), blind tap depth ≥ engagement + 2–3 pitches (M8 pitch 1.25 → +3.75 mm; M10 +4.5 mm), bolt tip must not bottom.
- **Limitation:** all checks are computed from build-script coordinates and manifest dimensions; no live re-measure of the IAM/IP was possible (no Inventor allowed in this phase). Items depending on CAD topology (hole existence, interference) are derived from the part build scripts.

## 1. Summary of findings

| ID | Joint (placed qty) | Placed hardware | Under-head grip (computed) | Engagement available vs required | Verdict |
|---|---|---|---|---:|---|
| F-01 | Casing/cover flange (28) | S5M-409 M8×30 + S5M-413 washer | washer 1.6 + upper 12 + gasket 0.5 (0.8 model) + lower 12 = **26.1 (26.4) mm** | under-head 30 → protrusion 3.9 (3.6) mm; **no nuts exist** and both halves have Ø9 clearance → **0 mm engagement, no clamp** | **FAIL** |
| F-02 | Front bearing retainer (6) | S5M-409 M8×30, no washer | retainer 12 + 18 into wall | 18 mm = 2.25 d ✓ vs 12–16 required; tip 27 mm from cavity face; **housing front wall has no hole/tap at the 6 positions** (R55, 30°+60i) → 0 mm as-built | **FAIL (CAD)** — geometry available, features missing |
| F-03 | Rear bearing cover (6) | S5M-409 M8×30, no washer | cover 12 + 18 into rear wall (27) | 18 mm = 2.25 d ✓, tip 9 mm from cavity face; but cover holes at 0°+60i and the 3 upper-cover taps at 30/90/150° (the 210/270/330 cuts fall below the split plane = air), no taps in lower casing → **0 of 6 aligned** | **FAIL** |
| F-04 | Inspection cover (6) | S5M-411 M8×16 | cover 6 + 10 into top wall (10) | tip flush with inner face; holes are Ø9 clearance, not tapped → 0 mm; even tapped, 10 < 12 mm (1.5 d) and < 15.75 tap depth | **FAIL** |
| F-05 | Lever housing (4) | S5M-409 M8×30 + S5M-413 washer | tower 112 + 2 mm gap + washer 1.6 | shank ends at z = 212, **82 mm short of the cover** → 0 mm; washer 242…243.6 is inside the head 242…250; tower bottom 130 is 2 mm above cover top 128; cover taps only 10 mm deep | **FAIL** |
| F-06 | Output flange (4) | S5M-412 M10×35 + S5M-414 washer — **not placed** | — | flange holes Ø10.5 on PCD 75 lie outside the Ø35 splined shaft end → no mating part in the gearbox; **axial retention of the flange is missing** | **FAIL (no joint defined)**; bolts are a driveline (external) interface |
| F-07 | Drain plug (1) | S5M-415 M18×1.5 at (470, 60, −122) | seat at z = −114 vs boss outer face −116 | seat 2 mm sunk into the boss; shank −114…−100 → engagement 12 mm = **0.67 d** (vs 27 mm = 1.5 d) | **FAIL** |
| F-08 | Level plug (1) | S5M-415 at (546, 78, −45), axis −X | seat at x = 538 vs wall face 522 | plug floats **16 mm off the wall**, shank 524…538 → **0 mm**; corrected (origin x = 530) → 14 mm = 0.78 d (thread length limit) | **FAIL** |
| F-09 | Fill plug (1) | S5M-415 at (150, 70, 128) identity orientation | shank 128…136 points **upward** | **0 mm**; corrected (rotate 180°, origin z = 136) → 10 mm = 0.56 d, tip 4 mm into cavity; thread length limits to 0.78 d | **FAIL** |
| F-10 | Breather (1) | S5M-416 M12×1.5 at (60, 60, 128) | shank 128…135 **above** the cover | **0 mm**; corrected (origin z = 121) → 7 mm = **0.58 d** (vs 18 mm = 1.5 d), wall 10 mm | **FAIL** |
| F-11 | Dowels (4) | S5M-417 Ø8×24 at z −8…16 | upper 12 + gasket 0.8 + lower 8 | **4 mm protrusion above the cover flange**; **lower casing has no dowel holes**; shear capacity 4 × 40.2 kN = 160 kN ≫ flange shear | **FAIL (geometry)**; capacity PASS |
| F-12 | Snap rings (2 + 2) | S5M-418 Ø35, S5M-419 Ø40 — **not placed** | — | BOM-only; Rev A single bearings need axial location (the 418/419 rings were intended for that) | **NOT PLACED** |
| F-13 | Rail plugs (8 BOM / 8 placed) | S5M-178 at x = 540 (4 in S5M-310, 4 in S5M-308, same positions) | — | duplicates in two modules; rail front ends (x = 15/55) have no plugs | **FAIL (BOM/CAD mismatch)** |
| F-14 | M8/M10 grade | BOM text "grade 10.9" vs hardware modelled ISO 4762 class 8.8 | — | torque/preload tables must match the purchased grade | **FAIL (documentation)** |

## 2. Joint-by-joint computations

### F-01 Casing/cover flange — 28 × M8×30 (S5M-409) + 28 × washer (S5M-413) — **FAIL**

Placement: `C((x, y, 21.6), z-axis −Z)`: head 21.6…13.6, under-head face 13.6, shank 13.6 → −16.4; washer 12.0…13.6 on the upper flange top face (z = 12). 28 positions: 8 × (5, 75, 145, 215, 285, 355, 425, 495) along y = −239.5 and y = +119.5 (16) plus 6 × (−205, −175, −75, −25, 25, 75) along x = −37.5 and x = +529.5 (12) → **28** (the code comment "16x" and the BOM "16" are stale).

Clamped stack (nominal / model): washer 1.6 + upper flange 12 + gasket 0.5 (0.8 modelled) + lower flange 12 = **26.1 mm / 26.4 mm**. Under-head length 30 → **protrusion below the lower flange face (z = −12): 3.9 mm (3.6 mm)**. Both halves have **Ø9 clearance holes** (`FlangeBoltHole_.._D9`, z −12.5…0.5 and −0.5…12.5); no tapped holes, and **no M8 nut exists in the hardware library**. The bolt therefore clamps nothing: it is a loose pin with 3.6–3.9 mm protrusion and zero preload → the flange joint has **no clamping capacity** (friction/shear capacity = 0). Verdict **FAIL**.

Correct fix — through-bolt with nut (M8×40 + ISO 4032 M8 nut m = 6.8 + washers both sides):
- L_req = grip 26.1 + nut 6.8 + 2 pitches (2.5) = **35.4 mm** → **M8×40** (S5M-410, already in library, qty 16 in BOM → change to **28**).
- M8×40: thread length 22 → thread starts 18 mm below the head (z = 13.6 − 18 = −4.4, i.e. inside the lower flange) → the whole lower-flange + nut zone is threaded ✓. Protrusion beyond the nut = 40 − 26.1 − 6.8 = **7.1 mm** (≥ 2 pitches ✓). Tip at z = 13.6 − 40 = −26.4, clear of all casing features (flange rim z −12). 
- Nut bearing: add a washer under the nut (M8 washer 16/8.4/1.6) → grip 26.1 + 1.6 = 27.7 → still M8×40 (protrusion beyond nut 5.5 mm) ✓; washer stack: 2 × 28 = 56 washers.
- Clamp: 28 × 17.57 kN = 492 kN (class 8.8) — friction shear at μ 0.15 = 73.8 kN ≫ maximum bearing/flange reaction (~25 kN, `closure_calcs.json:revB_bearings` / `revA_bearing_reference`); bolt shear capacity 28 × 36.6 mm² × 0.5·800 MPa = 410 kN. **PASS once nuts and M8×40 are used.**
- Alternative (tapped lower flange): requires Ø6.8 tapped holes in the lower flange; a 12 mm thick flange gives only 12 mm (1.5 d) thread and a blind tap depth of 15.75 mm is impossible → needs a 20 mm local boss/pad and M8×25 (new) — not recommended; the through-bolt is simpler.
- Gasket: nominal 0.5 mm fibre; bolt preload 17.57 kN/bolt gives ample gasket compression (the audited report's 9.8 MPa local pressure note remains valid for the original 16-bolt assumption; with 28 bolts local pressure drops).

### F-02 Front bearing retainer — 6 × M8×30 — **FAIL (missing holes/taps in the housing)**

Placement: `C((-50, 55·cos, 55·sin), axis +X)` → head −50…−42, under-head face −42, shank −42 → −12. Retainer S5M-173: X −42…−30 (12 mm thick), 6 × Ø9 holes at R55, angles 30° + 60°i (matches placement ✓). Housing front wall −30…15 (45 mm): shank goes 18 mm into the wall (X −30 → −12), tip 27 mm short of the interior face (X = +15) → no bottoming ✓. Thread: bolt thread length 22 from the tip −12 → threaded to +10; the whole 18 mm inside the wall is threaded ✓ → **engagement 18 mm = 2.25 d** (rule for Al: 12–16 mm) ✓. Required tap depth = 18 + 3.75 = 21.75 mm ≤ 45 ✓ (blind hole 24 mm). **However** `tmt_parts_housing.py` cuts only the bearing bore (Ø72.6 at X −8.7…8.7), relief Ø64 and the seal bore Ø52.3 — **there are no Ø9/Ø6.8 features at R55, 30°+60°i in either casing half**: the six bolts are embedded in solid Al (CAD interference) and engage no thread. **FAIL as-built.**

Fix: add 6 × (Ø9 clearance 12 mm through the retainer — exists) and in the housing front wall 6 × Ø6.8 tap drill × 24 mm deep at (R55, 30°+60°i), tapped M8 × 21.75; optionally add 6 washers (S5M-413) under the heads. Engagement 18 mm ✓, protrusion/clearance ✓ → **PASS after the holes are added**.

### F-03 Rear bearing cover — 6 × M8×30 — **FAIL (holes and taps 30° out of phase)**

Placement: `C((542, 58·cos(60i), 58·sin(60i)), axis −X)`: head 542…534, under-head 534, shank 534 → 504 = 12 mm cover (S5M-174, X 522…534) + **18 mm into the 27 mm rear wall** (X 522 → 504), tip 9 mm from the interior face (495) ✓; engagement 18 mm = 2.25 d ✓; tap depth required 21.75 ≤ 27 ✓. **But:** the cover has 6 holes at **0°, 60°, 120°, 180°, 240°, 300°** (R58) while `RearCoverTap` cuts Ø6.8 at **30° + 60°i** (R58), and only where |z| > 6 → angles 30°, 90°, 150° are in the upper cover (z > 0); 210°, 270°, 330° are cut below z = 0 where the upper cover has no material (air) and **the lower casing has no rear-cover taps at all**. Result: **0 of 6 bolts align with a thread**; 3 tap holes exist but are unusable. **FAIL.**

Fix (choose one): (a) rotate the cover hole pattern to 30° + 60°i (6 holes) and add 3 tapped holes (Ø6.8 × 21.75) at 210/270/330° in the **lower casing** rear wall; (b) keep the cover at 0° + 60°i and move the 6 housing taps to 0/60/120/180/240/300 (3 in each half: 0°, 60°, 120° upper; 180°, 240°, 300° lower). Either gives 18 mm engagement = 2.25 d ✓ → **PASS after alignment**.

### F-04 Inspection cover — 6 × M8×16 (S5M-411) — **FAIL**

Placement: `C((x, y, 142), axis −Z)`: head 142…134, shank 134 → 118 (16 mm) = 6 mm cover (S5M-175, z 128…134) + **10 mm top wall** (118…128), tip flush with the inner face 118. Upper-cover holes `InspectionBoltHole_.._D9` (z 112…132) are **Ø9 clearance, not tapped** → 0 engagement. Even if tapped: available depth 10 mm < required 12 mm (1.5 d) and tap depth 15.75 mm impossible → **FAIL**. The cover is also only retained by friction-free pins; the 100×70 opening is unsealed against oil mist.

Fix: add 6 local bosses on the cover top (raise z 128 → 142, 14 mm, or thicken the top wall locally to 20 mm inward) and tap M8 × 14 mm, then use **M8×20** (new part, under-head 20 = cover 6 + engagement 14 = 1.75 d ✓, tap depth 14 + 3.75 = 17.75 ≤ 20 ✓) with 6 washers. Alternative: through-bolt with M8 nut (M8×25/30) — but the inside roof at z = 118 must then be accessible. **PASS after boss + M8×20.**

### F-05 Shift lever housing — 4 × M8×30 (S5M-409) + 4 × washer (S5M-413) — **FAIL (grossly short, washer misplaced, gap)**

Placement: `C((x, y, 250), axis −Z)`: head 250…242, under-head face 242, shank 242 → **212** (30 mm). Washer at `I((x, y, 242))` → z 242…243.6, i.e. **inside the bolt head** (242…250) → 1.6 mm solid overlap. Tower S5M-140: z 130…242 (112 mm), bottom face z = 130 is **2 mm above the upper-cover top face z = 128** (no seating contact). Cover taps `LeverHousingTap` Ø6.8 cut z 90…128.5 → effective thread only in the 10 mm top wall (118…128); below 118 is cavity air. With the bolts as placed the shank ends at z = 212, **82 mm above the cover** → **0 mm engagement**; the lever housing is not attached at all. **FAIL.**

Required: under-head ≥ washer 1.6 + tower 112 + engagement 12 = **125.6 mm** → **M8×130** (not in library; use 4 × M8×130 studs/bolts with thread length ≥ 45 mm, e.g. DIN 938 M8×130 studs + nuts, or full-thread screws). Recommended configuration:
- Cast 4 bosses on the upper cover **+14 mm** (z 128 → 142) around the tower bolts; tower bottom machined at z = 142 (tower height unchanged 112 → top at 254; the lever height rises 14 mm — re-check lever/gate geometry);
- washer under head (placed at z 254…255.6), bolt under-head face at 255.6, tip at 255.6 − 130 = **125.6**;
- tapped material 118…142 = 24 mm: engagement = 142 − 125.6 = **16.4 mm = 2.05 d** ✓; tap depth required 16.4 + 3.75 = 20.2 ≤ 24 ✓; tip 7.6 mm above the cavity roof 118 ✓ (no protrusion into the cavity);
- preload 4 × 17.57 kN = 70 kN; shift-lever moment ≈ 90 N·m gives ≈ 0.4 kN tension per bolt → clamp ample ✓.
**PASS after boss + M8×130 + washer repositioned.**

### F-06 Output flange — 4 × M10×35 (S5M-412) + 4 × M10 washer (S5M-414) — **not placed; joint undefined**

S5M-177 (in S5M-303 at X = 563, part z 0…22): plate Ø110 × 12 (x 563…575) with 4 × Ø10.5 holes on **PCD 75** at 45/135/225/315°, spigot Ø60 × 10, hub with Ø35 bore + 8 lugs engaging the output-shaft 8-slot spline (shaft x 542…585, Ø35). The PCD 75 holes (radius 37.5) are **outside the Ø35 shaft end (radius 17.5)** and nothing in the gearbox has matching tapped holes at PCD 75 → the 4 × M10×35 + washers are the **external driveline (propeller-shaft) interface**, not a gearbox joint; their non-placement in the gearbox IAMs is geometrically consistent. What is **missing** is the flange's own **axial retention** on the shaft: no snap ring, end plate or centre bolt is modelled; snap rings S5M-418 (Ø35, 2) and S5M-419 (Ø40, 2) are not placed, and a Ø35 DIN 471 ring cannot be fitted across the 8 spline slots (the shaft has no groove). **FAIL (no axial fixing defined).**

Fix: add an axial retainer — e.g. extend the shaft end and tap M10 × 22 in the shaft end face for a central M10 bolt + thick washer (Ø34/10.5 × 5) bearing on the flange hub face; or add a non-splined Ø35 collar with a DIN 471 35×1.5 groove between the spline and the seal journal. Then either delete S5M-412/414 from the gearbox BOM (driveline hardware, qty 4 each, listed as external) or define the matching driveline flange. Note M10×35 through a 12 mm flange leaves 23 mm engagement into the shaft (if the shaft end is drilled) — or 21 mm with a 2 mm washer → 21 mm = 2.1 d ✓ if the shaft end is extended/drilled accordingly.

### F-07..F-10 Plugs and breather — **FAIL (engagement and/or placement)**

**Drain plug** `I((470, 60, −122))`: plug local +Z = global +Z → head (z 0…8) at −122…−114, seat at **−114**; shank −114…−100. Housing: drain boss pad z −116…−108 (x 448…492, y 38…82) joined to the outer bottom −110; drain hole Ø18.2 cut z −117…−97; material to be threaded: boss −116…−108 + floor −110…−102 → continuous −116…−102 = **14 mm**. Mismatch: the seat (−114) is **2 mm below the outer boss face (−116)** → the hex head sinks into the boss (2 mm interference). Engagement: shank −114…−100 → in material −114…−102 = **12 mm = 0.67 d** (rule 1.5–2 d = 27–36 mm in Al; even 1 d = 18 mm is not reached). Fix: set origin z = **−124** (seat −116) and provide a 28 mm deep local boss/insert; the 14 mm thread cannot give 1.5 d → use a steel thread insert (Heli-Coil/Keensert M18×1.5) or a longer-thread plug (thread ≥ 26 mm) with a Ø30 boss to z = −134. With insert: engagement 14 mm = 0.78 d into a steel insert (rule for steel 1.0–1.5 d → 18–27 mm; 14 mm = 0.78 d is still short → specify a 20 mm insert).

**Level plug** `C((546, 78, −45), x=(0,0,1), y=(0,1,0), z=(−1,0,0))` → local +Z = global −X: head 546…538, seat at **x = 538**, shank 538…524. Hole Ø18.2 cut x 496…526 through the 27 mm rear wall (495…522), outer face x = 522, no boss. The plug seat is **16 mm outside the wall** and the shank tip (524) does not even reach the wall face (522) → **0 mm engagement, floating plug**. Correct: origin x = **530** (seat at 522, shank 522…508) → 14 mm = 0.78 d into 27 mm wall; thread length 14 mm caps the engagement at 0.78 d → steel insert or longer thread as for the drain plug.

**Fill plug** `I((150, 70, 128))` → local +Z = global +Z: head 128…136, shank 136…150 pointing **upward** out of the housing; hex sits on the cover top (z = 128) → **0 mm engagement, not inserted**. Hole Ø18.2 cut z 112…132; top wall 118…128 (10 mm; top ribs are at y −200…−193 / −90…−83 / 80…87 and do not cover y = 70). Correct: rotate 180° (local +Z → global −Z), origin z = 136 → seat at 128, shank 128…114 (14 mm) → wall 118…128 = **10 mm = 0.56 d**, tip 4 mm into the cavity (thread in air below 118). Thread length limits engagement to 0.78 d. Fix: cast boss to 20–28 mm with steel insert.

**Breather** `I((60, 60, 128))`: part has shank z 0…7 (below the hex), hex 7…11, cap 11…18; placed unrotated at origin z = 128 → shank **128…135 above** the cover, hex 135…139, cap 139…146 → **0 mm insertion**. The mounting face is the under-hex plane (local z = 7). Correct placement: same orientation, origin z = **121** (under-hex at 128, shank 121…128 into the 10 mm wall) → **7 mm = 0.58 d** (rule 1.5 d = 18 mm). Holed Ø12.3 cut z 110…132. Fix: local boss 18 mm + longer-thread breather or steel insert; also verify vent Ø3 area vs thermal pressure (hardware notes).

### F-11 Dowel pins — 4 × Ø8×24 (S5M-417) — **FAIL (geometry/capacity OK)**

Placement `I((225, −236, −8))` etc. → z −8…+16. Upper flange 0…12 (Ø8 hole cut −0.5…12.5 ✓), gasket 0…0.8, lower flange −12…0 (no dowel hole modelled in the lower casing) → lower end 8 mm into solid lower flange (CAD interference), **4 mm protruding above the cover flange top** at (225, −236), (300, −236), (225, 116), (300, 116). The adjacent flange bolts are at (215, −239.5) etc. — distance 10.5 mm = head radius 6.5 + dowel radius 4.0 → the 4 mm protrusion touches the M8 head envelope. Capacity: double shear area 2 × π·8²/4 = 100.5 mm²; τ_allow ≈ 0.5·R_m 400 MPa → **40.2 kN per dowel, 160 kN total** ≫ flange shear (≤ 25 kN) ✓. Fix: add Ø8 H7 reamed holes 11.5 mm deep in the lower flange; keep Ø8×24 (12 + 0.8 gasket + 11.2 in lower, 0.8 mm bottom clearance) and spot-face/counterbore the upper hole to remove the 4 mm protrusion (or use Ø8×20: 12 + 0.8 + 7.2).

### F-12..F-14 Other findings

- **Snap rings S5M-418 (Ø35 ×2), S5M-419 (Ø40 ×2):** not placed anywhere. They were meant for axial location of the single 7207/30207/30208 bearings. In Rev B the paired bearings provide location; in Rev A.1 their absence leaves the input/CS/output bearings axially unlocated (design gap already noted in `Stress_Report.md`). Decide: place (with grooves modelled on shafts/housings) or delete from the BOM. **NOT PLACED.**
- **Rail plugs S5M-178:** 4 placed in S5M-310 at x = 540 (rear) and the same 4 positions again in S5M-308 (duplicate module placement), total 8 = BOM qty, but the rail front ends (x = 15 for rails 1_2/3_4/5, x = 55 for Reverse, emerging from the front wall bore at x = −31…16) have **no plugs**. Fix: place 4 front plugs at x ≈ 7–15 (or delete 4 BOM pieces and state front bores are blind in the housing). **FAIL (BOM/CAD mismatch).**
- **Grade inconsistency:** BOM descriptions say "grade 10.9" (S5M-409/410/411/412) while `hardware_notes.md` models ISO 4762 class 8.8 (and head Ø13×8 / socket AF6 is the ISO 4762 geometry, not a "hex flange bolt"). Tightening torques: 8.8 M8 = 28 N·m, M10 = 56 N·m; 10.9 M8 = 41 N·m, M10 = 82 N·m (K = 0.20). Align BOM, hardware descriptions and assembly torque table to one grade.

## 3. Corrected fastener allocation (proposal for the BOM/documentation owner — `BOM.csv` NOT edited)

| PartNo | Item | BOM qty (current) | Placed (current) | **Recommended Rev B allocation** | Where |
|---|---|---:|---:|---|---|
| S5M-409 | M8×30 SHCS 8.8 | 18 | 44 | **12** | 6 front retainer + 6 rear cover (tapped into housing) |
| S5M-410 | M8×40 SHCS 8.8 | 16 | 0 | **28** (+ 28 × M8 nut, new S5M-420) | casing/cover flange through-bolts |
| S5M-411 | M8×16 SHCS 8.8 | 6 | 6 | **0** (replace by M8×20, new S5M-421 ×6) | inspection cover |
| S5M-412 | M10×35 SHCS 8.8 | 4 | 0 | **0** in gearbox BOM (mark "driveline interface – external", qty 4) or 4 if flange retention redesigned | output flange PCD 75 |
| S5M-413 | washer M8 | 40 | 32 | **72** = 28 (flange bolt side) + 28 (flange nut side) + 4 (lever housing) + 12 (front retainer + rear cover, optional) | — |
| S5M-414 | washer M10 | 4 | 0 | **0** (external with S5M-412) or 4 | output flange |
| S5M-415 | plug M18×1.5 | 3 | 3 | **3** (+ 3 × M18×1.5 steel thread inserts or longer-thread plugs; bosses) | drain / level / fill |
| S5M-416 | breather M12×1.5 | 1 | 1 | **1** (+ local boss / insert, longer thread) | upper cover |
| S5M-417 | dowel Ø8×24 | 4 | 4 | **4** (+ lower casing reamed holes, spot-face top) | flange |
| S5M-418 | snap ring Ø35 | 2 | 0 | **0** (Rev B paired bearings) or 2 if retained in Rev A.1 | — |
| S5M-419 | snap ring Ø40 | 2 | 0 | **0** (Rev B) or 2 | — |
| S5M-178 | rail plug | 8 | 8 (4+4 duplicate) | **4** rear (+4 front if front plugs are required) | S5M-310 only |
| **new** | M8 nut ISO 4032 | — | — | **28** | flange |
| **new** | M8×130 bolt/stud | — | — | **4** | lever housing (with +14 bosses) |
| **new** | M8×20 | — | — | **6** | inspection cover (with bosses) |
| **new** | M18×1.5 / M12×1.5 inserts | — | — | **3 + 1** | Al housing thread reinforcement |

## 4. Verdict

**All 14 fastener items FAIL or are NOT PLACED as delivered (Rev A.1):** the flange has 28 bolts with no nuts; the front retainer and rear cover bolts find no (or mis-phased) threads; the inspection cover and lever housing have zero engagement (lever bolts are 95 mm short and the washer is inside the head); the output flange has no axial retention; the three M18 plugs and the breather have 0–0.78 d engagement (two are also mis-placed by 2/16/7 mm or inverted); the dowels protrude 4 mm and have no lower holes; snap rings and rail plugs are inconsistent with the BOM. Capacity-wise the corrected joints pass (flange friction 73.8 kN vs ≤ 25 kN; retainer/cover 2.25 d engagement in Al; lever clamp 70 kN), so all items are closable by the geometry/hardware corrections in §2–3 without changing the structure. **These fastener findings do not change the release verdict (NO-GO, pending Rev B + FEA).**

## Rev A.3 fastener closure (CAD pass, 2026-12-23 late evening)

CAD Rev A.3 implemented the joint corrections listed above. As-built status after the Rev A.3 rebuild (`RevA3_CAD_Closure_Report.md`; targeted interference `13_Simulation/interference_revA3_results.json`: `S5M-310` 193/193 pairs 0.0 mm3):

| ID | Joint | Rev A.3 geometry | Engagement | Verdict |
|---|---|---|---|---|
| F-01 | Casing flange, 24x S5M-409 M8x30 + 24x S5M-413 washer | lower casing `S5M-171`: 24 D16 cast bosses (Z -20..-11.5) + nominal tapped holes D8.05; upper cover `S5M-172`: 24 D16.4 washer spot-faces (Z 12..13.8); gasket `S5M-176`: 24 D9 holes; rear/front flange bolt row at y=-80 moved to y=-150 (clear of idler support pad) | 16.4 mm = 2.05 d in AlSi10Mg | **PASS** (thread-strip SF 1.76, class 8.8, per `RevA3_Analysis_Closure.md`; torque 28.1 N.m) |
| F-02 | Front bearing retainer, 6x M8x30 | 3 lower-casing + 3 upper-cover tapped holes R55 PCD, D8.05 x 19 mm (angles 210/270/330 and 30/90/150) | 18 mm = 2.25 d | **PASS** |
| F-03 | Rear bearing cover, 6x M8x30 | `S5M-174` holes re-cut at 30+60i and plate narrowed to Y +/-60 (clears level boss); 3+3 taps R58 in rear wall D8.05 | 18 mm = 2.25 d | **PASS** |
| F-04 | Inspection cover, 6x S5M-411 (redefined M8x25, file `S5M-411_Bolt_M8x25.ipt`) | 6 D16 bosses below top wall (Z 108..118.5) + D8.05 holes through wall+boss; cover `S5M-175` enlarged to 142x112x6 (X 14..156, Y -121..-9); middle top rib starts at X=166 | 19 mm = 2.4 d | **PASS** |
| F-05 | Lever housing/gate plate, 4x new S5M-420 M8x140 + 4x washer | `S5M-140` tower Z 128..242 seated on cover with 4 D9 through-holes and D30 lower-rod clearance bore; `S5M-141` gate holes aligned to tower bolts; upper cover 4 D16 bosses + D8.05 holes; washers on gate plate top Z 248 | 18.4 mm = 2.3 d | **PASS** |
| F-07..F-10 | Plugs and breather | `S5M-415` shank 30 mm (overall 38) in D30 inner drain boss / D30 outer level boss (face X=534.5) / D30 inner fill boss (fill rotated 180 deg at y=65); `S5M-416` shank 18 mm (overall 29) through D22 boss Z 128..136 + wall | 30 mm = 1.67 d; 18 mm = 1.5 d | **PASS** |
| F-11 | Dowel pins 4x S5M-417 8x24 | lower casing 4x D8.05 holes + gasket 4x D8.05 holes; dowels Z -12..12 flush both faces | full 24 mm in both flanges | **PASS** |
| F-06 | Output flange bolts S5M-412 M10x35 x4 + S5M-414 washer x4 | NOT placed in Rev A.3 - belongs to the external driveline companion-flange interface; output flange axial retention (on D35 8-spline) still not modelled | - | **OPEN (not placed)** |
| F-12 | Snap rings S5M-418 x2 (D35), S5M-419 x2 (D40) | NOT placed in Rev A.3 - requires shaft groove rebuilds (input shaft, countershaft cluster, output shaft) | - | **OPEN (not placed)** |
| - | S5M-410 M8x40 x16 | superseded by the tapped-boss flange joint; retained as IPT / design-BOM spare | - | **NOT USED (superseded)** |

Class 8.8 vs 10.9: hardware is modelled class 8.8 (Rp0.2 640 MPa, preload 17.57 kN, torque 28.1 N.m at K=0.20); the BOM material/description text has been corrected accordingly. Threads are modelled as nominal D8.05 holes (no helical thread geometry); thread engagement lengths above are geometric.
