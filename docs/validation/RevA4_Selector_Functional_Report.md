# Rev A.4 Functional Gear Selector Report

Date: 2026-12-24 (late-night pass)  
Project: `<WORKSPACE>\5Speed_Manual_Transmission`  
Scope: make the gear selector geometrically practical and functional (H-gate kinematics, lever pivot support, selector finger/lug engagement, detent seating, reverse lockout), build a native functional rig, and re-verify the gearbox after the selector rebuild.

## 1. What was wrong before (Rev A.3 selector)

- Gate plate slots were at Y = -45/-15/+15/+45 (same as rails) with lever pivot at (260,0,181) - kinematically wrong sign and spacing for a rigid lever; slots 16 wide narrower than the projected rod ellipse when tilted.
- Tower was a solid block with a D44 pocket and D30 floor bore: the lever/finger could not swing to outer gates and the pivot "ball" was a D28 cylinder, not a sphere.
- Single shift lug per rail X 247..273 Z 104..113: the finger could not enter laterally, collided with the rail top, and on rail 1/2 the lug overlapped fork S5M-132 rail boss.
- Selector finger was a floating block not matching lever radius; reverse lockout plunger was on the wrong side (Y=+75) of the old gate layout; upper cover top wall had no lever opening and no detent spring pockets.
- Rigid lever geometry check: direct 49 mm reverse rail travel at the finger (radius 72.5 mm below pivot) requires ~66 deg combined tilt; the upper rod would leave the tower/gate envelope. A reverse relay with ~4:1 ratio is required (not modelled in Rev A.4).

## 2. Rev A.4 selector design (implemented in CAD)

| Part | Rev A.4 change |
|---|---|
| S5M-139 Shift lever | Lower rod D9 Z 111.0..169.5 merging into a **spherical pivot ball R14** (32-slice envelope) centred (260,0,181); upper rod D14 + knob unchanged. Pivot radius to finger centre = 72.5 mm. |
| S5M-140 Lever housing | Hollow two-level selector chamber X 221..299, Y -62..62 (lower sweep Z 128..170, upper swing Z 175.3..242.5) around an integral pivot diaphragm Z 170..175.3 with **D26 seat lip** at Z 175.3, D52 relief below; 4x D9 through mounting holes (M8x140 S5M-420). |
| S5M-142 Selector finger | 25.6 x 12 x 5 block (X 247.2..272.8, Y +/-6, Z 106.0..111.0 at neutral; centre at radial 72.5 below pivot), attached under the lever rod end; 0.2 mm nominal pocket clearance. |
| S5M-141 Gate plate | Slots computed from lever kinematics: 1/2 at Y=+51.0 X 241.5..278.5 half-width 12.0; 3/4 at Y=+13.6 X 243.5..276.5 half-width 8.5; 5th at Y=-13.6 X 243.5..276.5 half-width 8.5; Reverse input at Y=-51.3 X 251.5..283.0 half-width 12.5; neutral cross channel X 252..268 Y -62..62; D12.4 lockout bore from Y=-75.2 into reverse gate at X=260, Z=245.5; 4x D9 mounting holes on tower bolts. Slot widths include rod projection through the 6 mm plate thickness. |
| S5M-171 upper cover S5M-172 | Selector window X 221..299, Y -62..62 through the top wall (Z 116.5..128.5) under the hollow tower; 8 detent spring pockets D10.5 (Z 117.5..125.5) above the seated balls; inspection-cover hole (85,-22) moved to (65,-22) so fork 3/4 rail boss no longer hits the inspection bolt boss when shifted -8.8. |
| S5M-131/133/135 Rails | Two selector lugs per rail (X 231..247 and 273..289, Z 104..126, Y rail +/-8) forming a 26 mm finger pocket; finger clearance flat X 246..274, Y +/-7.2, Z 104.5 at rail top. Rail 1/2 has no lugs (lugs on fork S5M-132); reverse rail R has no direct lugs (relay drive, see section 5). |
| S5M-132 Fork 1/2 | Rail boss top saddle-relieved in the finger pocket (Z 103.5); two selector lugs X 231..247 / 273..289, Z 106.2..126 added on the fork (X 246..274 boss overlap); relief/flat as rails. |
| S5M-146 Lockout plunger | Relocated to the reverse gate side: origin (260, -80.5, 245.5), local +Z = world +Y (head outside plate edge Y=-75, body D8 through the D12.4 bore protruding into the cross/reverse gate path). Default PROTRUDED = reverse gate blocked; retract 15.5 mm = released. |
| Main IAM + 7 State IAMs | LOCKOUT_PLUNGER constraints replaced in place (same names LOCK_LOCKOUT_PLUNGER_X/Y/Z): main 60 occ / 167 constraints / 0 unhealthy; all 7 state configs updated (167 constraints, 0 unhealthy each). Selector geometry of all other parts is referenced from the same rebuilt IPT files. |

## 3. Lever kinematics used for the gate plate

Pivot P=(260,0,181), finger centre radius L=72.5 mm, gate plane Z=245 (s = 64/u_z). For a finger target T=(260+dx, Y_tip, z on sphere):
u = (-(dx)/L, -(Y_tip)/L, sqrt(1 - ...)); gate crossing G = P + s*u.

| Gate | Rail / finger Y_tip | dx stroke at finger | Gate centre (X, Y) | Slot |
|---|---|---:|---|---|
| Neutral | 0 | 0 | (260.0, 0.0) | cross channel |
| 1/2 | -45 | +8.8 rail -> dx ~ +8.9 | (250.26, +51.25) / (269.74, +51.25) | Y=+51.0, X 241.5..278.5 |
| 3/4 | -15 | +/-8.8 rail | (252.08, +13.64) / (267.92, +13.64) | Y=+13.6, X 243.5..276.5 |
| 5th | +15 | +8.8 rail | (252.08, -13.64) | Y=-13.6, X 243.5..276.5 |
| Reverse (relay input) | +45 | dx = -12.17 (relay input stroke) | (274.03, -51.87) | Y=-51.3, X 251.5..283.0 |

Note the gate Y positions are opposite in sign to the rail Y positions (lever upper rod tilts opposite to the lower finger), which the old plate ignored.

## 4. Functional rig and test results (`13_Simulation/Selector_Rig/`)

Native assembly `Selector_Rig.iam` (30 occurrences: upper cover, tower, gate plate, lever, finger, 4 rails, 4 forks, lockout plunger, 8 detent balls, 8 detent springs). Poses are generated by rigid-body rotation of lever+finger about the pivot and translation of fork/rail pairs; 3D interference is checked with native `AnalyzeInterference` at every pose (840 pair checks across 12 poses): `selector_motion_results.json`.

| Pose | Result |
|---|---|
| N_Neutral | all checks PASS (lever/finger/gate/tower/cover/rails/forks/detents); gate margin 1.0 mm in cross slot |
| SEL_1_2, SEL_3_4, SEL_5 | all PASS; gate margins X 9.5-11.5 mm, Y 0.36-1.03 mm (minimum slot clearance 0.36 mm at outer gate) |
| SEL_R_blocked (plunger protruded) | **LOCKOUT BLOCKED AS DESIGNED**: LOCKOUT_PLUNGER x SHIFT_LEVER = 508.16 mm3 (lever cannot enter reverse gate) |
| SEL_R_released (plunger retracted 15.5 mm) | all PASS, 0.0 mm3 - reverse gate selectable |
| G1_1st, G2_2nd | finger contacts fork 1/2 lugs (micro contact 1.52 mm3 at nominal contact face, <0.02 mm local penetration), all other checks PASS; rail/fork shift +/-8.8 mm, gate margins >=0.38 mm |
| G3_3rd, G4_4th, G5_5th | finger contacts rail 3/4 or 5 lugs (micro contact 0.54 mm3), all other checks PASS; rail/fork shift +/-8.8 mm |
| R_input_released | all PASS, 0.0 mm3; reverse gate accepts the 12.17 mm relay input stroke |

Summary: 840 checks, **0 unintended failures**; 5 finger/lug nominal contact-face micro-contacts <=1.52 mm3 (listed in JSON), 1 expected lockout-block interaction; all clearance checks are 0.0-0.1 mm3. Detent balls seated in rail notches and springs in cover pockets pass at neutral and engaged rail positions.

## 5. Reverse gear and remaining limitations (honest)

- **Direct reverse shift by the lever is not geometrically feasible** with the current tower/gate/pivot (49 mm finger travel at 72.5 mm radius -> ~66 deg combined tilt; upper rod/gate projection leaves the tower/gate plate). Rev A.4 provides the reverse gate slot and lockout for a **12.2 mm relay input**; reverse rail R therefore has no direct selector lugs, and a reverse relay lever (about 4:1) is **NOT modelled**. In the main assembly and state configs reverse remains parameter-driven (X_Idler/Rail_R_Pos = -49) as before.
- Interlock pins S5M-145 remain modelled as geometry only in S5M-308; physical interlocking motion (pin blocking other rails) is still **NOT TESTED**.
- Reverse lockout spring return is not modelled; plunger retract 15.5 mm is set manually in the rig.
- Kinematic 7 states re-run after Rev A.4 on the native main assembly: **all 7 PASS** (Neutral output 0.000, CS -222.857, GEAR_1 +99.574; ratios 3.61538 / 2.04615 / 1.35343 / 1.00000 / 0.82564 / -3.63462; 0 unhealthy). `tmt_sim.py` Neutral unwrap bug (prev=cur inside the angle loop) was fixed before the rerun.
- State config verification after the lockout constraint update: **7/7 PASS**, 60 occ / 167 constraints / 0 unhealthy each.
- Re-tested targeted interference on final rebuilt modules: `S5M-310` **193/193 PASS 0.0 mm3**, `S5M-308` **80/80 PASS 0.0 mm3**; main `State_Neutral` selector-region pairs **16/16 PASS 0.0 mm3** (`interference_revA4_main_selector.json`).
- Not regenerated for Rev A.4 yet: drawings D04 (upper cover selector window/pockets/inspection hole), D16 (fork 1/2 lugs), D17 (rails), D18 (selector assembly), D01/D02 reference sheets; STEP export; screenshots. These remain Rev A.3 / earlier visuals and are a documentation debt.
- Designer iProperties: `tmt_set_designer.py` re-stamped Author/Designer/Engineer = Taha Zare on 60 IPT and 19 IAM (60 parts + 18 project assemblies + Selector_Rig) at 00:03-00:04; 19 IDW were already stamped at 22:26. A fresh full COM read-back after the Rev A.4 saves was not re-run (`work/iproperty_readback.json` remains the 22:26/21:51 evidence); state file `work/designer_update_state.json` = 60 IPT + 19 IAM + 0 IDW for this pass.
- `RevA3_Analysis_Closure.md` / `RevA3_CAD_Closure_Report.md` remain the analysis basis; Rev A.4 changes are selector geometry only (the reverse idler pin cantilever FAIL, reverse train capacity, gear/shaft strength, FEA and Dynamic Simulation statuses are unchanged; design release remains **NO-GO**).

*End of Rev A.4 functional selector report.*
