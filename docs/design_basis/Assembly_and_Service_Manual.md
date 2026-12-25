# S5M 5-Speed Manual Transmission - Assembly and Service Manual

**Project:** `S5M_5Speed_Manual_Transmission` (project code S5M)
**Document status:** IN PROGRESS - planning document; all CAD parts are `PLANNED` (see `BOM.csv`).
**Master data source:** `14_Automation/Build_Scripts/tmt_params.py` (read-only). If this manual and
`tmt_params.py` disagree, `tmt_params.py` governs; report the discrepancy to the design lead.
**Units:** mm, N.m, degrees unless stated. Assembly frame: X = shaft axis (front negative, rear positive),
Y = lateral (main axis Y = 0, countershaft at Y = -A_CS), Z = vertical (main axis Z = 0, sump below).

> This manual defines the intended build sequence, operating rules and service routine for the design
> as specified. Final torques, fits, clearances and run-in limits must be confirmed against the
> Torque / Stress / Motion reports once those analyses are issued; nothing in this document is a
> statement of completed test results.

---

## 1. Technical data

| Parameter | Value | Source |
|---|---|---|
| Input torque (continuous rating) | 350 N.m | `INPUT_TORQUE_NM` |
| Service factor / design torque | 1.5 / 525 N.m | `SERVICE_FACTOR`, `DESIGN_TORQUE_NM` |
| Max input speed | 6500 rpm | `INPUT_SPEED_RPM` |
| Forward gears | 5 helical, constant-mesh, 3 synchronizers | `GEARS` |
| Normal module / normal pressure angle / helix angle | 3.5 mm / 20 deg / 20 deg | `MN`, `ALPHA_N_DEG`, `BETA_DEG` |
| Helix hand | RH input + output gears, LH countershaft cluster | `GEARS[*].hand` |
| Center distance input - countershaft | 126.637 mm (z26 / z42) | `A_CS` |
| Teeth: input / CS cluster | z26 / z42 (input), z37 (3rd), z30 (2nd), z21 (1st), z45 (5th), z20 (reverse pinion) | `GEARS` |
| Teeth: output gears | z31 (3rd), z38 (2nd), z47 (1st), z23 (5th), z45 (reverse driven, spur) | `GEARS` |
| Reverse gear train | Spur, m 3.5, alpha 25 deg, b 40; z20 CS - z18 idler - z45 output; CS-idler 66.5, output-idler 110.25 | `REV_*` |
| Reverse idler | z18, bore 33, needle cage K25x33x20 on fixed pin dia 25; slides 49 mm to engage | `REV_*`, `BEARINGS` |
| Gear widths | input pair 40; 3rd 36; 2nd 40; 1st 45; 5th 34; reverse 40 | `GEARS[*].b` |
| Shaft axes | input/output on main axis Y = 0, Z = 0; countershaft Y = -126.637; idler Y = -93.85, Z = +57.86 | `A_CS`, `IDLER_Y/Z` |
| Shift rails | dia 12 at Z = 100; Y = -45 (1/2), -15 (3/4), +15 (5th), +45 (Reverse) | `RAILS` |
| Synchronizer travel | 9.5 mm design specification; **8.8 mm realized in CAD Rev A.2** (0.2 mm face clearance after 3D interference closure) for the 3 synchronizers; reverse idler travel 49 mm | `SYNC_TRAVEL`, `REV_IDLER_TRAVEL` |
| Lubricant | 75W-90 API GL-4 manual transmission oil, approx. 1.6 L | this manual / design basis |
| Housing envelope | X -12 to 522, Y -232 to 112, Z -110 to 122 (split at Z = 0), wall 7 | `HOUSING` |

### 1.1 Gear ratios and road-speed relationship

Overall ratio = input pair (42/26 = 1.6154) x gear pair ratio.

| Gear | Ratio (input : output) | Output rpm at 6500 rpm input |
|---|---:|---:|
| 1st | 3.615 | 1798 |
| 2nd | 2.046 | 3177 |
| 3rd | 1.353 | 4803 |
| 4th (direct, input shaft dog ring) | 1.000 | 6500 |
| 5th | 0.826 | 7873 |
| Reverse | -3.635 (opposite rotation) | -1788 |

### 1.2 Operating states (`SYNC_STATES` in `tmt_params.py`)

Sleeve command: `0` = neutral, `-1` / `+1` = engaged in the corresponding direction as defined in
`SYNC_STATES`.

| State | Sleeve 1/2 | Sleeve 3/4 | Sleeve 5th | Reverse idler engaged | Lock |
|---|---:|---:|---:|---|---|
| Neutral | 0 | 0 | 0 | No | - |
| 1st | -1 | 0 | 0 | No | 1st |
| 2nd | +1 | 0 | 0 | No | 2nd |
| 3rd | 0 | -1 | 0 | No | 3rd |
| 4th | 0 | +1 | 0 | No | 4th |
| 5th | 0 | 0 | +1 | No | 5th |
| Reverse | 0 | 0 | 0 | Yes | - |

In 4th the 3/4 sleeve locks the output shaft directly to the input shaft dog ring (input dog ring at
X = 85..94, hub 3/4 at X = 110). Reverse is un-synchronised: the sliding idler z18 bridges the
countershaft reverse pinion z20 and output reverse gear z45.

---

## 2. Bill of materials and tooling

- Full BOM: `00_Design_Basis/BOM.csv` (70 rows: 59 component part numbers, 198 pieces, plus 10
  subassemblies and the main assembly). Readable version: `00_Design_Basis/BOM.md`.
- Regenerate the readable BOM and check which CAD files exist: `python 14_Automation/Build_Scripts/tmt_bom.py --md`.
- Subassemblies: S5M-301 input shaft, S5M-302 countershaft, S5M-303 output shaft, S5M-304 sync 1/2,
  S5M-305 sync 3/4, S5M-306 sync 5, S5M-307 reverse idler, S5M-308 shift selector, S5M-309 bearing
  support, S5M-310 housing; main assembly `5Speed_Manual_Transmission.iam` (PartNo `S5M-000`).

Recommended tooling: bearing heater or oven (80-100 degC max), seal drivers, soft-face mallet,
torque wrench 5-100 N.m, snap-ring pliers, press with bearing drivers, feeler gauges, clean lint-free
cloths, drain tray, funnel with hose, thread locker (medium strength) and sealing compound for plugs.

Consumables (not in BOM): clean 75W-90 GL-4 oil (approx. 1.8 L including fill loss), assembly
lubricant for bearings and seal lips, medium-strength thread locker, thread sealant for plugs.

---

## 3. Assembly sequence

### 3.0 Preparation and general rules

1. Clean every part; remove burrs and machining residue; blow out oil passages and blind bores.
2. Verify each part against its drawing/BOM (part number, quantity, teeth count, material).
3. Work on a clean bench; cover bearings and open casing faces until closing.
4. Bearings: heat to max 100 degC (bearing heater/oven), press only on the interference ring; never
   strike balls/rollers. Do not heat seals above 80 degC.
5. Lubricate all sliding and rotating contacts with clean 75W-90 oil during assembly.
6. Replace gaskets, seals, snap rings and self-locking fasteners whenever disturbed.
7. All bolted joints are tightened in 2-3 passes (approx. 40 %, 70 %, 100 % of torque) in a cross
   pattern. See Section 4 for torque values.

### 3.1 Subassembly S5M-301 - Input shaft

Parts: S5M-101 shaft, S5M-401 bearing 7207, S5M-404 needle cage K20x26x17, S5M-418 snap ring dia 35.

1. Fit snap ring S5M-418 into its groove on the input shaft (bearing axial location).
2. Heat bearing 7207 and seat it on the front bearing journal (station 0; journal dia 35) against
   the snap ring/shoulder. Confirm it is fully seated and turns smoothly.
3. Press needle cage K20x26x17 (S5M-404) into the rear pilot bore dia 26 of the input shaft (cage
   centred at station 80, behind the integral z26 gear).
4. Check the integral z26 gear and 4th-gear dog ring (X = 85..94) are free of damage and burrs.

### 3.2 Subassembly S5M-302 - Countershaft

Parts: S5M-102 cluster, S5M-402 bearings 30207 (x2), S5M-418 snap ring dia 35.

1. Heat both 30207 bearings and seat one on each dia 35 journal (stations 0 and 505) with the
   tapered roller cones facing as required by the bearing arrangement. Confirm full seating on the
   shoulders.
2. Fit snap ring S5M-418 at its groove.
3. Verify the 6 integral gears (z42, z37, z30, z21, z45, z20) are clean and undamaged; the cluster
   must rotate freely in both bearings.

### 3.3 Synchronizer assemblies S5M-304 (1/2), S5M-305 (3/4), S5M-306 (5th)

Each synchronizer uses the same design: hub S5M-161, sleeve S5M-162, 2x blocking ring S5M-163,
3x strut S5M-164, 2x spring S5M-165.

1. Place the hub on a clean surface; insert the 3 struts into the hub slots 120 deg apart.
2. Fit the 2 springs so they retain the struts in the hub (simplified wire-ring representation;
   check that all three struts spring outward equally).
3. Place one blocking ring on each side of the hub with its cone face toward the adjacent gear dog
   cone (cone mean dia 62, cone angle 7 deg).
4. Slide the sleeve over the hub with its 24 internal lugs engaging the hub dog teeth and its
   windows over the struts. The sleeve must slide 8.8 mm to each side in the Rev A.2 CAD (design intent 9.5 mm; reduced 0.7 mm to keep 0.2 mm clearance to the gear face) by hand and return to centre
   when released; blocking rings must not fall out.
5. Do not mix components between the three synchronizers once matched; keep each set together.

### 3.4 Subassembly S5M-303 - Output shaft gear train

Parts: S5M-103 shaft, free gears S5M-111 (3rd, z31), S5M-112 (2nd, z38), S5M-113 (1st, z47),
S5M-114 (5th, z23), S5M-115 reverse driven gear z45, sync sets S5M-304/305/306, 4x needle cage
S5M-406 K40x48x20, bearing S5M-403 30208, 2x snap ring S5M-419 dia 40. Output flange S5M-177 and
its 4x M10x35 bolts S5M-412 with washers S5M-414 belong to this subassembly kit but are fitted at
step 3.7, **after** the rear bearing cover.

Installation order along the output shaft from the front nose (station 66) toward the rear:

| Station X (mm) | Component | Notes |
|---:|---|---|
| 66..87 | Shaft nose dia 20 | pilots in K20x26x17 inside input shaft |
| 110 | Sync 3/4 (S5M-305) | hub splined/welded to shaft; blocking ring each side; rear side toward 3rd gear |
| 153 | Gear 3rd S5M-111 (z31) | on needle cage S5M-406; dog ring X 126..135 faces hub 3/4 |
| 215 | Gear 2nd S5M-112 (z38) | on needle cage S5M-406; dog ring X 235..244 faces hub 1/2 |
| 260 | Sync 1/2 (S5M-304) | hub fixed to shaft |
| 307.5 | Gear 1st S5M-113 (z47) | on needle cage S5M-406; dog ring X 276..285 faces hub 1/2 |
| 353 | Sync 5th (S5M-306) | hub fixed to shaft |
| 395 | Gear 5th S5M-114 (z23) | on needle cage S5M-406; dog ring X 369..378 faces hub 5 |
| 451 | Reverse gear S5M-115 (z45 spur) | fixed to shaft (spline/press fit per drawing) |
| 505 | Bearing 30208 (S5M-403) | rear bearing, outer ring in rear cover/lower casing |
| 520..542 | Seal journal dia 38 | runs in seal S5M-408 of rear bearing cover |
| 545..585 | Output flange seat | flange S5M-177 fitted at step 3.7 |

Steps:

1. Fit hub 3/4 (from S5M-305) onto the shaft spline at X = 110 and fix per drawing; check axial
   position relative to the 4th-gear dog ring of the input shaft (dog ring 85..94, blocking ring
   between).
2. Slide gear 3rd S5M-111 with a lubricated needle cage S5M-406 and its blocking ring onto the
   shaft until it meshes with the hub/blocking ring; it must spin freely on the cage with no
   axial float beyond drawing limits.
3. Fit hub 1/2 (S5M-304) at X = 260; install gear 2nd S5M-112 (cage + blocking ring on the rear
   side toward the hub) and gear 1st S5M-113 (cage + blocking ring on the front side toward the
   hub).
4. Fit hub 5th (S5M-306) at X = 353; install gear 5th S5M-114 with needle cage and blocking ring.
5. Fit reverse gear S5M-115 at X = 451 per drawing (fixed gear).
6. Heat bearing 30208 and press onto the dia 40 rear seat at X = 505; fit the 2 snap rings
   S5M-419 in their grooves.
7. Check every free gear spins smoothly, every synchronizer sleeve slides 8.8 mm both ways in CAD Rev A.2 (design intent 9.5 mm) and
   returns to centre, and each gear's dog teeth align with its blocking ring.
8. Set the assembly aside covered and clean. Do **not** fit the output flange yet.

### 3.5 Subassembly S5M-307 - Reverse idler

Parts: S5M-121 idler z18 (bore 33), S5M-122 fixed shaft dia 25, 2x thrust washer S5M-123,
S5M-405 needle cage K25x33x20.

1. Clean the fixed shaft S5M-122 and check both ends for press fit into the casing straddle bosses.
2. Place one thrust washer S5M-123 on the shaft, press needle cage K25x33x20 (S5M-405) into the
   idler bore dia 33, slide idler S5M-121 on the shaft, then fit the second thrust washer.
3. The idler must slide 49 mm along the shaft: position 0 = engaged (tooth plane X = 451),
   +49 mm = neutral rest position (rearward, disengaged from both z20 pinion and z45 gear).
   Confirm it does not contact the casing or gear faces over the full travel.

### 3.6 Subassembly S5M-308 - Shift selector

Parts: rails S5M-131 (1/2), S5M-133 (3/4), S5M-135 (5th), S5M-137 (Reverse); forks S5M-132,
S5M-134, S5M-136, S5M-138; lever S5M-139; lever housing S5M-140; gate plate S5M-141; selector finger
S5M-142; 8x detent ball S5M-143; 8x detent spring S5M-144; 3x interlock pin S5M-145; reverse lockout
plunger S5M-146.

1. Assemble each fork onto its rail (fork saddle at the hub station: 1/2 at X = 260, 3/4 at X = 110,
   5th at X = 353, Reverse at X = 500). Check fork-to-rail fixing per drawing (pin/clamp).
2. Lay the 4 rails in the selector bore order by gate Y: 1/2 (Y = -45), 3/4 (Y = -15), 5th (Y = +15),
   Reverse (Y = +45). Insert the 3 interlock pins S5M-145 in the spaces between adjacent rails so
   that movement of one rail locks the other three.
3. Fit 2 detent balls S5M-143 with 2 detent springs S5M-144 per rail, giving a neutral detent and
   an engaged detent at each end of the 8.8 mm realized travel (design 9.5 mm; 49 mm for Reverse).
4. Install the reverse lockout plunger S5M-146 in the Reverse gate; it must spring back and block
   the gate to Reverse unless deliberately lifted.
5. Fit the gate plate S5M-141, selector finger S5M-142, lever housing S5M-140 and shift lever
   S5M-139. Fix the lever housing with 4x M8x30 (S5M-409) and 4x washers (S5M-413).
6. Functional check: with the lever in Neutral, the selector finger can move between all 4 gates
   (1/2, 3/4, 5th) and Reverse is blocked until the lockout plunger is lifted; each rail can be
   moved through its full travel only when selected, and the interlock pins prevent two rails from
   moving at once.

### 3.7 Main assembly

#### Stage A - Lower casing preparation (S5M-171)

1. Clean the lower casing; verify all bearing bores, rail bores, plug bosses and the split flange
   face are free of damage and burrs.
2. Fit the 4 dowel pins S5M-417 into their locating holes in the lower casing flange (check
   stand-off height).
3. Fit the reverse idler shaft S5M-122 with S5M-307 idler assembly into the casing bosses; press
   to the specified depth (interference/retaining compound per drawing) and confirm the idler is
   at its neutral rest position (+49 mm from X = 451).
4. Install the 8 fork rail plugs S5M-178 later, after the selector rails are in place (stage C).

#### Stage B - Shafts into the lower casing

Work from the top opening; keep gears supported so the needle cages do not drop out.

1. Lower the countershaft cluster S5M-102 with its 2 bearings 30207 into the lower casing bearing
   seats (front station 0, rear station 505); the LH gears face to mesh correctly with the RH
   input/output gears at center distance 126.637 mm.
2. Lower the output shaft gear train S5M-303 into the lower casing, rear bearing 30208 into the
   rear bore at X = 505. Guide the rear end so the seal journal and bearing enter straight.
3. Lower the input shaft S5M-301 into the lower casing front bearing bore (X = 0), and guide its
   rear pilot bore over the output shaft nose with the needle cage K20x26x17. The input shaft
   z26 gear must mesh with the countershaft z42 gear and its 4th-gear dog ring must face the 3/4
   synchronizer blocking ring.
4. Check: all bearings fully seated, gears mesh on the correct tooth faces (helical gears need no
   timing marks - constant mesh), no axial binding; in Neutral all free gears spin freely and the
   output shaft is not driven by the input shaft.
5. Fit the remaining snap ring S5M-418 / S5M-419 if not fitted at subassembly stage (per subassembly
   steps 3.1, 3.2, 3.4), verifying axial restraint of every shaft.

#### Stage C - Shift selector into the casing

1. Shift all sleeves to Neutral and place the lower casing upright.
2. Lower the shift selector S5M-308 into the casing so each fork engages its groove: fork 1/2 in
   the 1/2 sleeve groove, fork 3/4 in the 3/4 sleeve groove, fork 5 in the 5th sleeve groove,
   fork Reverse in the reverse idler groove (groove dia 84 x 8 on the sleeves).
3. Seat the 4 rails in their casing bores (dia 12, Z = 100); verify the fork Y positions match the
   gate positions (-45, -15, +15, +45).
4. Fit the 8 rail plugs S5M-178 (both ends of all 4 rail bores) with sealing compound where
   specified.
5. Operate the lever through the gate plate: Neutral, 1st, 2nd, 3rd, 4th, 5th and Reverse (lift the
   lockout plunger). Confirm the selector finger engages the correct rail in each gate, the
   interlock pins release only the selected rail, and each sleeve reaches full engagement.

#### Stage D - Close the housing

1. Fit the 4 dowel pins S5M-417 if not already in the lower casing; wipe both flange faces dry
   and clean.
2. Place the new housing gasket S5M-176 (0.5 mm fibre) on the lower casing flange, locating on the
   dowel pins; do not stretch or overlap the gasket.
3. Lower the upper cover S5M-172 onto the dowels; fit the 8x M8x30 bolts (S5M-409) with 8x washers
   (S5M-413) finger tight.
4. Fit the 16x M8x40 housing flange bolts (S5M-410) with 16x washers (S5M-413) finger tight.
5. Tighten all cover and flange bolts in 2-3 cross-pattern passes to 24 N.m (Section 4).
6. Check the input shaft turns freely by hand in Neutral and in each gear position without binding.

#### Stage E - Bearing supports, seals and external parts

1. Press seal S5M-407 (35x52x7) into front bearing retainer S5M-173, lip toward the oil side;
   lubricate the lip. Fit the retainer onto the casing front face using its share of the 6x M8x30
   retainer bolts (S5M-409, shared with the rear bearing cover) and washers (S5M-413), per the
   torque table. Ensure the retainer locates the 7207 bearing outer ring without preload error.
2. Press seal S5M-408 (38x62x8) into rear bearing cover S5M-174, lip toward the oil side;
   lubricate the lip; slide the cover over the output shaft seal journal and secure with its share
   of the 6x M8x30 bolts + washers (cover the 30208 outer ring).
3. Install the output flange S5M-177 onto the rear shaft seat (X = 545..585) with 4x M10x35
   (S5M-412) and 4x washers (S5M-414) - tighten diagonally in 2 passes to 45 N.m.
4. Fit the inspection cover S5M-175 with its gasket/seal per drawing using 6x M8x16 (S5M-411) and
   washers (S5M-413).
5. Fit the 3x plugs S5M-415 M18x1.5 with new seal rings: drain plug (magnetic) at the lowest point
   of the sump, fill plug and oil-level plug at the positions shown on the casing drawing. Apply
   thread sealant to the threads; tighten to 30-35 N.m.
6. Fit the breather S5M-416 M12x1.5 into the upper cover, tighten 12-15 N.m; confirm it is clear
   (air passes both ways).

#### Stage F - Fill, leak check and functional test

1. Remove the fill plug (S5M-415) and fill with 75W-90 API GL-4 oil, approx. 1.6 L, until oil
   just weeps from the oil-level plug hole. Refit and torque the level plug.
2. Check for leaks at the split line, seals, plugs and covers; wait 10 min and re-check the level.
3. Bench functional check (hand rotation or slow drive, per the approved test procedure):
   - Neutral: input shaft rotates freely, output shaft stationary (free gears spin on needle cages).
   - Each gear: select with clutch/input stopped; rotate input and verify output rotates in the
     correct direction and relative speed (1st slowest forward, 4th 1:1, 5th fastest, Reverse
     opposite rotation).
   - Verify no two gears can be engaged simultaneously (interlock), Reverse gate is blocked until
     the lockout plunger is lifted, and the lever returns to Neutral detent.
   - Check detent feel in all 4 gates and smooth sleeve travel without binding.
4. Drain a small oil sample and check for metallic particles; refill to level. Record results in
   the validation report (not yet available - project IN PROGRESS).

---

## 4. Tightening torques (recommended assembly values)

Values are for clean, dry, zinc-flake coated grade 10.9 bolts unless noted; apply in 2-3 passes in a
cross pattern. Threads into aluminium (AlSi10Mg) are torque-limited to avoid stripping the casting.
Final values are to be confirmed in the Torque / Stress reports (`06_Analysis/Torque_Report.md`,
`06_Analysis/Stress_Report.md`) when issued.

| Joint | Fastener | Qty | Torque | Notes |
|---|---|---:|---:|---|
| Upper cover S5M-172 to lower casing S5M-171 | M8x30 S5M-409 + washer S5M-413 | 8 | 24 N.m | into aluminium; cross pattern |
| Lower casing flange / housing flange | M8x40 S5M-410 + washer S5M-413 | 16 | 24 N.m | into aluminium; light oil on thread |
| Front bearing retainer S5M-173 + rear bearing cover S5M-174 | M8x30 S5M-409 + washer S5M-413 | 6 total | 24 N.m | into aluminium; dry threads, no sealant needed |
| Shift lever housing S5M-140 | M8x30 S5M-409 + washer S5M-413 | 4 | 24 N.m | into aluminium |
| Inspection cover S5M-175 | M8x16 S5M-411 + washer S5M-413 | 6 | 22 N.m | into aluminium |
| Output flange S5M-177 | M10x35 S5M-412 + washer S5M-414 | 4 | 45 N.m | steel-to-steel; medium thread locker |
| Drain / fill / level plugs S5M-415 | M18x1.5 | 3 | 30-35 N.m | new seal ring, thread sealant |
| Breather S5M-416 | M12x1.5 | 1 | 12-15 N.m | seal ring; keep vent clear |
| Casing dowel pins S5M-417 | dia 8x24 | 4 | press fit | no torque; seat fully |
| Reverse idler shaft S5M-122 | dia 25 pin | 1 | press fit | per drawing, retaining compound if specified |
| Reverse idler thrust washers/snap rings | - | - | no torque | check correct seating in grooves |

---

## 5. Operating instructions

### 5.1 Gearshift pattern (H-pattern, 4 gates)

```
        1        3        5        R
        |        |        |        |
      --+--------+--------+--------+--
        |        |        |        |
        2        4       (5)      (R)
   gate 1/2  gate 3/4   gate 5   gate R
```

- Gate order left to right: **1/2, 3/4, 5th, Reverse**. Gate positions Y = -45, -15, +15, +45 mm.
- Up/Down within a gate selects the two gears of that plane: 1st/2nd on the 1/2 gate, 3rd/4th on
  the 3/4 gate, 5th on the 5th gate, Reverse on the Reverse gate.
- **Reverse lockout:** Reverse is protected by a spring-loaded plunger (S5M-146). It is not possible
  to move from Neutral into the Reverse gate by a normal 5th-plane movement; lift the lockout
  collar/plunger deliberately while stationary, then move the lever into the Reverse gate and
  engage. The plunger springs back when the lever leaves the gate.
- Always depress the clutch fully and pause in Neutral (approx. 0.5 s) before selecting Reverse, so
  the input shaft stops rotating - Reverse is un-synchronised (sliding idler); selecting Reverse
  while the input shaft turns will cause gear clash and dog/tooth damage.
- The synchronizers (1/2, 3/4, 5th) allow shifting while moving: apply steady light pressure on the
  lever; do not force or slam the lever. The blocking rings will stop the sleeve until speeds match.
- 4th gear is direct (1:1): the 3/4 sleeve locks the output shaft to the input shaft through the
  input dog ring; 5th is the overdrive gear (0.826:1).

### 5.2 Shift procedure

1. Start: lever in Neutral, clutch depressed, engine at idle; the reverse lockout is closed and
   detents hold all three sleeves in the neutral centre position.
2. Select 1st or Reverse from standstill only (clutch pressed, vehicle stationary for Reverse).
3. Upshift 1-2-3-4-5 at the desired engine speed; downshift sequentially 5-4-3-2-1, matching engine
   speed (throttle blip) to reduce synchronizer wear.
4. From 5th to Reverse: stop the vehicle completely, select Neutral, wait for input shaft to stop,
   lift reverse lockout, move to Reverse gate, engage.
5. Park: select 1st or Reverse (or leave in gear) with parking brake applied. Do not rest the hand
   on the lever while driving - this loads the fork pads and can cause detent wear or popping out
   of gear.

### 5.3 Operating limits

- Rated input torque 350 N.m continuous; design torque 525 N.m with service factor 1.5. Do not
  exceed the design torque (clutch slip/driveline protection must be set accordingly).
- Max input speed 6500 rpm.
- Oil temperature: normal operating range; stop and inspect if the casing becomes too hot to touch
  (possible bearing failure or low oil).
- Do not coast with the engine off (loss of lubrication to the output/input bearings) or tow the
  vehicle with the transmission in gear over long distances (output shaft turns with the engine
  stopped - bearings at the rear/output and the countershaft receive only splash oil).

---

## 6. Inspection and maintenance

### 6.1 Lubrication schedule

| Interval (normal use) | Action |
|---|---|
| Every 10,000 km or monthly | Check oil level at the level plug; top up with 75W-90 API GL-4. Inspect for leaks at split line, seals and plugs. |
| Every 60,000 km or 3 years (whichever first) | Oil change: drain (hot), replace drain plug seal ring, inspect magnetic drain plug for debris, refill approx. 1.6 L 75W-90 GL-4 until level plug weeps. |
| Severe duty (frequent towing, stop-go, dusty, short trips) | Oil change every 40,000 km; check breather and driveshaft/seal area more often. |
| Every oil change | Clean or replace breather S5M-416; check it is not blocked. Inspect shift lever boot/gate area for debris. |

**Oil specification:** 75W-90 API GL-4 manual transmission oil. **Do not use API GL-5 gear oil** -
its high EP additive content can corrode the brass blocking rings (CuSn6) and brass/bronze reverse
washers. Use only oil approved for synchronized manual transmissions with brass/bronze parts.
Capacity approx. 1.6 L (fill until overflow at the level plug).

### 6.2 Routine inspection checklist

| Item | Check | Action if abnormal |
|---|---|---|
| Oil level / condition | Level at plug hole; oil not milky (water) or burnt-smelling | Top up or change oil; find source of water/heat |
| Leaks | Rear seal 38x62x8 (output), front seal 35x52x7 (input), split gasket, plugs, inspection cover | Replace seal/gasket/plug seal ring; check breather |
| Magnetic drain plug | Fine grey paste is normal; large chips/flakes are not | Investigate; remove and inspect transmission |
| Shift quality | Smooth engagement in all gears cold/hot; detents hold gear; no jumping out | Check oil, clutch release, detent springs/balls, dog teeth, shift linkage |
| Reverse lockout | Lever cannot enter Reverse gate without lifting plunger; plunger returns | Clean/lubricate linkage; replace plunger/spring if damaged |
| Noise | No whine growing with speed in a specific gear (gear/bearing wear); no rumble in Neutral (input/front bearing) | Identify gear/plane, inspect bearings and tooth contact |
| Front/rear bearing area | No oil mist or seepage around retainer (S5M-173) and rear cover (S5M-174) | Replace seal, re-torque retainer bolts to 24 N.m |
| Mounts / fasteners | Casing flange bolts 16x M8x40, cover bolts, lever housing bolts tight | Re-torque to Section 4 values |

### 6.3 Service operations

- **Oil change:** run transmission warm (not hot), position drain tray under the magnetic drain
  plug S5M-415, remove level and fill plugs first, then drain plug. Inspect the magnetic plug and
  oil for metal debris. Refit drain plug with a new seal ring. Fill with approx. 1.6 L 75W-90 GL-4
  through the fill plug until oil weeps from the level plug; refit level and fill plugs with new
  seal rings. Run engine in Neutral for a few minutes, check for leaks and re-check the level.
- **Seal replacement (front, S5M-407 35x52x7):** drain oil, remove front bearing retainer S5M-173
  (6x M8x30 bolts), pry out the seal, press in the new seal (lip toward oil, lubricated), refit the
  retainer with new bolts/washers and gasket if fitted. Check input shaft seal journal for wear.
- **Seal replacement (rear, S5M-408 38x62x8):** drain oil, remove driveshaft/output flange (4x
  M10x35), remove rear bearing cover S5M-174, replace the seal as above, refit cover and flange
  (45 N.m, new bolts/thread locker). Check output shaft seal journal.
- **Inspection cover S5M-175:** remove the 6x M8x16 bolts to inspect the gear train/selector without
  removing the transmission (per the casing geometry). Replace the cover gasket on reassembly.
- **Shift lever / gate:** remove the lever housing S5M-140 (4x M8x30) to inspect the selector
  finger, gate plate and detent/lockout plunger; clean and lubricate with light grease.
- **Reverse lamp switch / linkage:** not included in this BOM; interface per vehicle installation
  drawing (to be added if required).

### 6.4 Storage

Store the assembled transmission with all plugs fitted (drain/fill/level), breather covered,
input shaft and output flange splines/faces coated with preservative oil, in a dry, dust-free place.
Rotate the shafts at least monthly if stored longer than 3 months to redistribute oil over the
bearings and seal lips. Do not stack heavy parts on the shift lever or breather.

---

## 7. Troubleshooting (initial guide)

| Symptom | Likely cause | Remedy |
|---|---|---|
| Hard to select any gear | Clutch drag, low/wrong oil, selector linkage binding, detent/lockout issue | Check clutch release, oil level/spec (GL-4 only), inspect linkage/fork/rail alignment |
| Grinds going into 1st/Reverse | Selecting Reverse while moving, worn blocking ring/clutch not releasing, idle speed too high | Stop fully, pause in Neutral; inspect blocking rings, clutch, reverse idler/gears |
| Jumps out of gear under load | Worn dog teeth/blocking ring, bent fork, weak detent spring, worn bearings | Disassemble; replace synchro/detent parts and bearings |
| Whine in one forward gear | Worn/damaged teeth on that gear pair or needle cage | Inspect teeth and needle cage K40x48x20; replace pair |
| Rumble in Neutral, changes with clutch | Front input bearing 7207 or pilot needle bearing | Replace bearing/needle cage |
| Rumble that changes with vehicle speed in all gears | Output rear bearing 30208 / countershaft bearings 30207 | Replace bearings, check preload/end play |
| Oil leak at bellhousing/front | Front seal 35x52x7 or retainer gasket | Replace seal, re-torque retainer bolts (24 N.m) |
| Oil leak at rear/driveshaft | Rear seal 38x62x8 | Replace seal, check seal journal and breather |
| Oil leak at split line | Gasket S5M-176 damaged, bolts loose | Re-torque cover/flange bolts in cross pattern (24 N.m) or replace gasket |
| Reverse cannot be engaged | Reverse lockout plunger not lifted / stuck | Lift plunger deliberately; clean/lubricate/replace plunger and spring |
| Transmission noisy / hot | Low oil level, wrong oil | Check level, refill 75W-90 GL-4 approx. 1.6 L; inspect for leaks |

---

## 8. Open items and assumptions (to be confirmed as CAD/analysis completes)

1. All CAD parts and assemblies are `PLANNED`; BOM quantities and subassembly allocations are the
   design baseline (`tmt_bom.py` reports files present vs. missing).
2. Torque values in Section 4 are recommended standard values for grade 10.9 fasteners in aluminium
   casings / steel shaft; they must be confirmed by `06_Analysis/Torque_Report.md` and the
   `Stress_Report.md` when issued.
3. `S5M-412` M10x35 x4 is allocated to the output flange S5M-177 (BOM assumption); if the flange
   bolts are assigned to another joint, update `BOM.csv` and this table together.
4. Snap-ring sizes/stations (S5M-418 dia 35 x2, S5M-419 dia 40 x2) follow the BOM brief; the exact
   grooves are defined by the shaft designers' drawings.
5. Oil capacity approx. 1.6 L and lubricant 75W-90 GL-4 are the design-basis specification; confirm
   final fill level against the casing level-plug height in the housing CAD.
6. Assembly/step signs for sleeve travel are taken from `SYNC_STATES`; "1st/2nd/3rd/5th/Reverse"
   engagements must be verified against the final assembly motion study before production release.
