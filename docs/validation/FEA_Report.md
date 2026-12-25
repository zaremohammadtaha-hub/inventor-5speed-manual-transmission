# S5M 5-Speed Manual Transmission — FEA Report (Inventor Stress Analysis attempt)

Project: S5M · Rev A · 2026-12-23 · Prepared by: CAE engineer subagent (`qa_fea` Inventor instance, pid 32012)
Status date: 2026-12-23 17:59 local · Working folder: `work\fea\`
Companion inputs: `15_Validation_Reports\Stress_Report.md` §3 (hand calc S-14, S-27), `Calculation_Data.json`, `03_Output_Shaft\S5M-103_Output_Shaft.ipt`

> ## VERDICT: **INVENTOR STRESS ANALYSIS — NOT RUN / BLOCKED**
> A static study was **created and two pin constraints were applied** on a working copy of the output shaft, but
> **no loads, no torque-reaction constraint, no mesh, no solver run, no reactions and no stress results exist**.
> The FEA solver was never started. FEA verdict: **NOT CHECKED**. Nothing in this file is an FEA result.
> No delivered CAD file and no existing report was modified. The study document was closed **without saving**.

---

## 1. Purpose

Make a bounded, honest attempt to run Autodesk Inventor Professional 2027 **Stress Analysis** (linear static FEA) on the
critical shaft — output shaft **S5M-103**, **1st gear, load case LC-1** (design torque) — to check the hand-calc
marginal section (S-14: σ_eq = 491.6 MPa, SF = 1.02 vs allowable 500 MPa) and the hand-calc deflection complaint
(S-27: δ = 1.60 mm at the 1st-gear mesh). If automation proved infeasible inside the timebox, record the exact blocker
and stop rather than claim FEA.

## 2. Outcome summary

| Item | Status |
|---|---|
| Inventor instance | Isolated instance `qa_fea` (pid 32012) used; `main` and `qa_interf` never touched |
| Working copy | `work\fea\FEA_Output_Shaft_1st.ipt` — byte-identical to delivered `03_Output_Shaft\S5M-103_Output_Shaft.ipt` (SHA-256 `09E9432D…CEA7B0`), still identical after the attempt |
| Stress Analysis environment | Reached (ribbon "Analysis"; screenshots `shot_04.png`, `shot_12.png`) |
| Static study | **Created**: `S5M_Output_Shaft_1stGear_LC1` (Static Analysis, 1 configuration) — `shot_07.png` |
| Material | Inventor default **"Steel, Alloy"** shown in study tree; **not overridden** to 42CrMo4 (see §4) |
| Constraints applied | **2 of 3** — Pin `PIN_Pilot_x80_RadialOnly` (pilot D20 journal, Z≈80 mm: radial only), Pin `PIN_Rear30208_x505_RadialAxial` (rear D40 journal, Z≈495 mm: radial + axial). Torque-reaction Fixed constraint at the output flange: **NOT applied** |
| Loads applied | **NONE** — Force dialog opened and target face identified, face pick never registered (blocker B9); Moment load dialog never reached |
| Mesh | **NOT generated** (no element/node count exists) |
| Solver | **NOT run** — no simulate, no solver log, no convergence data, no stress/displacement/reaction/safety-factor output |
| FEA result files / report | **NONE** (no HTML report, no `.fmsh/.fres`, no `Simulation.log`) |
| Verdict | **NOT CHECKED (FEA)** — Inventor Stress Analysis blocked; hand calculations in `Stress_Report.md` remain the only stress evidence |

## 3. Model and idealization that were prepared (intended study)

* **Geometry (unmodified, as delivered):** solid stepped shaft S5M-103, 1 body / 24 features, axis = **Z**, bbox
  Z = 66.0 … 585.0 mm, max Ø46 (X/Y = ±23 mm), volume 633,968 mm³, 4.90 kg.
  Stations (mm): Ø20 pilot nose 66–94 · Ø30 94–97 · Ø40 97–98.9 · Ø46 hub 98.9–121 · Ø40 121–248.9 · Ø46 hub 248.9–271 ·
  Ø40 271–341.9 (**1st gear free seat, centre 307.5**) · Ø46 hub 341.9–364 · Ø40 364–430 · Ø46 reverse seat 430–472 ·
  Ø40 **rear bearing journal 472–516 (30208 centre 505)** · Ø46 shoulder 516–520 · Ø38 seal journal 520–542 ·
  Ø35 **output flange spline 542–585**. Eight axial spline slots (5.6 mm wide × 4.7 mm deep) on the three sync-hub
  seats, the reverse-gear seat and the flange. No chamfers/fillets in the model.
* **Method intended:** linear static, single part (no contact), direct simulation on the real splined geometry — no
  simplified shaft idealization was required.
* **Boundary idealization (standard Euler–Bernoulli / beam comparison):**
  * Pilot journal Ø20 at Z = 80 mm: needle bearing K20x26x17 → **Pin, radial fixed only** (axial float and rotation free). *Applied.*
  * Rear bearing journal Ø40 at Z = 505 mm: tapered roller bearing 30208 → **Pin, radial + axial fixed**, tangential free (inner ring clamped axially to the shoulder). *Applied on the journal face at Z≈495 mm (same Ø40 cylinder, 472–516).*
  * Output flange spline Ø35 (Z = 542–585, beyond the rear bearing): **Fixed constraint on the flange end face (Z = 585)**, intended to react the output torque T = 1,898,077 N·mm and to close the axial force path. **NOT applied.** (This is a stiff overhung clamp; it adds a third bending support ≈80 mm behind the rear bearing and will make the shaft stiffer in bending than the 80–505 simply-supported beam of the hand calc — must be stated when results are eventually produced. Alternative: fix the spline lands and accept the same idealization.)

## 4. Material (as-prepared vs. required)

| Property | Required: 42CrMo4 QT (Stress_Report A-22, A-08) | What the study actually carries |
|---|---|---|
| E | 210,000 MPa (steel, assumed) | **"Steel, Alloy" (Inventor default) — values not read/overridden** |
| ν | 0.30 | as above |
| Yield Re | 750 MPa | as above |
| Rm | 1,000 MPa | as above |
| Allowable | Re/1.5 = **500 MPa** (static), τ_allow 288.5 MPa | to be set as 500 MPa (or Re 750 MPa → auto SF) before solving |

The Material override dialog inside the Stress Analysis environment was not reached (the ribbon "Material" button was
never exercised; the dialog sequence was abandoned at the load step, blocker B9). When the study is resumed, set the
material override to E = 210 GPa, ν = 0.30, Re = 750 MPa, Rm = 1,000 MPa (or supply a 42CrMo4 material asset) —
otherwise the report will show an SF against "Steel, Alloy" yield by default.

## 5. Loads and constraints — numbers, directions, units (prepared, NOT applied except the two pins)

Operating point: LC-1, 1st gear (z47 output / z21 countershaft, m_n 3.5 mm, β 20°), gear pitch diameter
d = 47·3.5/cos 20° = **175.06 mm → r_p = 87.53 mm**, gear station X(on shaft axis) = **307.5 mm**.
Source: `Stress_Report.md` §1.1 / §3 (S-14), `Calculation_Data.json → forces_design_N`.

Coordinate convention for the study: shaft axis = +Z; gear mesh point at (0, +r_p, 307.5) mm; Ft tangential (+X), Fr separating (+Y), Fa axial (+Z).
Applying these at the pitch point is statically equivalent to a force at the shaft axis plus the two moments below.

| Load | Real value | Enters Inventor as (FEA unit system = English: in, lbf, psi — see B8) | Applied? |
|---|---|---|---|
| Tangential Ft | 21,685 N (+X) | Fx = **4,875.0 lbf** | No |
| Radial Fr | 8,399 N (+Y) | Fy = **1,888.2 lbf** | No |
| Axial Fa | 7,893 N (+Z) | Fz = **1,774.4 lbf** | No |
| Torque T = Ft·r_p | 1,898,058 ≈ **1,898,077 N·mm** (design T_out) | Mz = **−16,799 lbf·in** | No |
| Tilting moment M = Fa·r_p | **690,863 N·mm** | Mx = **+6,114.7 lbf·in** | No |

Application method foreseen: one **Force** load (vector components, Fx/Fy/Fz) and one **Moment** load (components
Mx/Mz) on the Ø40 1st-gear seat cylinder (Z = 271–342 mm). Conversion factors: 1 N = 0.2248089 lbf;
1 N·mm = 0.008850746 lbf·in; 1 MPa = 145.0377 psi; 1 in = 25.4 mm. (If the Stress Analysis Settings unit system is
switched to Metric (mm, N) the native values can be typed directly — that dialog was not exercised.)

Equilibrium targets for a future run (independent hand check of the reaction table):
* Force equilibrium: Σ reactions = **(−21,685, −8,399, −7,893) N** (axial −7,893 N is taken by the rear pin or the fixed flange).
* Torque about Z: reaction at the fixed flange = **+1,898,078 N·mm** (≈ +16,799 lbf·in), zero elsewhere.
* Bending (beam sanity check, supports at Z = 80 and 505, load at 307.5, ignoring the overhung flange clamp):
  tangential-plane reactions A(pilot) = −14,692 N, B(rear) = +36,377 N if the moment Mz were reacted by the two pins —
  in the actual model the moment is a free vector at the gear seat and only the flange clamp reacts it; this difference
  is exactly why the FEA boundary must be checked against the reaction table before comparing stresses.
* Displacement target to compare: hand-calc δ at the mesh = **1.596 mm** design / 1.064 mm nominal (S-27) — the FEA
  value will be lower because of the clamped flange (stiffer boundary), so agreement is not expected to be better
  than tens of percent; report both honestly.

## 6. Mesh, solver, results

| Item | Value |
|---|---|
| Mesh settings / element size | **not set** (default global mesh; Mesh Settings dialog never opened) |
| Element count / node count | **none — mesh never generated** |
| Jacobian / quality | n/a |
| Solver status | **NOT RUN** — Simulate was never executed; no `AIP\FEA\Simulation.log`, `.fmsh`, `.fres` or HTML report exists |
| Max von Mises | **no result** |
| Max displacement | **no result** |
| Reaction forces / moments | **no result** |
| Safety factor vs 500 MPa | **no result** |
| Mesh convergence (2 densities) | **not performed** |

## 7. Comparison with hand calculations

| Quantity | Hand calc (`Stress_Report.md`) | Inventor FEA |
|---|---|---|
| σ_eq at Ø40 1st-gear seat (S-14) | 491.6 MPa = √(416.2² + 3·151.0²); SF = 1.02 vs 500 MPa | **NOT CHECKED** (no result) |
| Gear-mesh deflection at 1st gear (S-27) | 1.596 mm design / 1.064 mm nominal (limit 0.10 mm); uniform-Ø40 bound 2.177 mm | **NOT CHECKED** (no result) |
| Pilot / 30208 reactions (combined line, 1st) | 9,817 N / 13,513 N | **NOT CHECKED** (no result) |

No FEA value exists, so no agreement/disagreement statement can be made. The hand-calc verdict (PASS marginal on
strength, FAIL on deflection) stands unchanged and is **not** corroborated by FEA.

## 8. Exact blocker log (chronological)

Environment: 4 Inventor 2027 processes on the machine (`main` pid 28212 busy, `qa_interf` 12000, manual 28140,
`qa_fea` 32012); physical RAM 15.7 GB total, **2.4–2.6 GB free** during the whole attempt; `qa_fea` was already
running with 0 documents; all actions below on pid 32012 only.

| # | Time | Action / observation | Result |
|---|---|---|---|
| B1 | 16:55 | `app.Documents.Open(copy)` with MCP default `SilentOperation=True`; `app.ActiveDocument` returned **None**; doc visible but window at (−25600,−25600) (minimized/offscreen); every `Fea*` command `Enabled=False` | No study possible; fixed by `app.SilentOperation=False` + `ShowWindow(SW_MAXIMIZE)`; reopen took 24–29 s (low RAM) |
| B2 | 17:00–17:02 | Enumerating `Application.CommandManager.ControlDefinitions` (2,240 entries) takes **143 s** through the COM wrapper; first pass timed out at 60 s | Worked around with `ControlDefinitions.Item("FeaCreateSimCmd")` by name (0.09–0.3 s) |
| B3 | 17:01 | `cm.Item("FeaCreateSimCmd").Enabled = False` while Model tab active | Switched to Analysis tab via ribbon coordinate (1740, 96) |
| B4 | 17:12–17:14 | Ribbon click at (32,93) selected a model face instead of "Create Study" (ribbon click hit viewport); `FeaCreateSimCmd` was enabled via COM after the Analysis tab | Executed `FeaCreateSimCmd.Execute()` → "Create New Study" dialog (`#32770`, Title Static Analysis); typed name `S5M_Output_Shaft_1stGear_LC1`, clicked OK → study created, `shot_07.png` |
| B5 | 17:26–17:29 | Pin constraint dialog "Pin Constraint" is a modal Win32 dialog at (1280,190)–(1685,571) that **overlaps the viewport region** where the rear journal lies; first pick on the axis selected an ambiguous neighbouring face ("Select Other" toolbar) | Cancelled; moved dialog with `MoveWindow(250,130)` (`step_pin3.py`); pick at top silhouette of Ø40 journal `(0,20,495) mm → screen (1398,489)` accepted (OK enabled) |
| B6 | 17:29 | Pin 1: radial ON / axial ON by default; toggled "Fix Axial Direction" OFF via `BM_CLICK`; name `PIN_Pilot_x80_RadialOnly`; OK | Constraint 1 created (red glyph on pilot journal, `shot_08.png`) |
| B7 | 17:35 | Pin 2 on cylinder point `(0,20,495) mm`; radial + axial kept ON; name `PIN_Rear30208_x505_RadialAxial`; OK | Constraint 2 created (glyph at Z≈495, `shot_after3_…png`, `shot_12.png`) |
| B8 | 17:46–17:50 | Opened **Force** dialog (ribbon 590,90). Expanded with ">>" (`MoveWindow`/expand OK). Discovered the Stress Analysis unit system is **English**: fields display `0.000 lbforce`; component edits Fx/Fy/Fz enabled after ticking "Use Vector Components" | Values must be entered in lbf / lbf·in (or Settings→Units changed to Metric, not attempted) |
| B9 | 17:50–17:53 | **BLOCKER.** Target pick point for the 1st-gear seat: `(0,20,307.5) mm → screen (1012.3, 523.6)`. Clicked the dialog's Location pick button (`BM_CLICK`, accepted) then synthesized a mouse click: the ground window at that point was **Chrome** (pid 15888, user's foreground app); `qa_fea` had been minimized to (−32000,−32000) again and the dialog lost | Pick never registered: **OK stayed disabled** (`force_fill.log`: `post-pick … OK DIS`). After the foreground theft the Force dialog was gone/none (`ui.dialogs()` empty), the qa_fea window was iconic. Force load **not created**; Moment and Fixed dialogs never opened |
| B10 | 17:55–17:59 | Attempt to redo the pick with focus re-assertion: `WindowFromPoint` at all viewport targets returned `Chrome_RenderWidgetHostHWND` (pid 15888) — the interactive desktop user was covering the screen; every `ShowWindow`/`SetForegroundWindow` of `qa_fea` was re-lost within ~1 s | UI-automation path **infeasible under foreground contention**; stopped |
| B11 | 17:59 | Closed the study document **without saving** (`doc.Close(True)` → Dirty=True discarded); `Documents.Count = 0`; SHA-256 of the working copy still equals the delivered part | No delivered file touched; no study file saved (per instruction) |

Root cause: **Autodesk Inventor exposes no COM API for Stress Analysis studies** (no study/load/mesh objects — only
UI commands). The workflow therefore depends on modal Win32 dialogs + viewport picking via synthesized mouse input on
the interactive desktop. On this machine the desktop was being actively used (foreground/minimized state changed
repeatedly) and free RAM was ~2.5 GB, so the remaining steps (Force, Moment, Fixed, Mesh, Simulate, Report) could not
be driven reliably inside the timebox. Inventor itself did not crash and no FEA error message was produced — the
blocker is **input automation/foreground contention**, not a solver failure.

## 9. What is needed to finish (checklist for a follow-up run)

1. Quiet, unlocked desktop (no other app taking foreground) and ≥ 6–8 GB free RAM (close `qa_interf`/manual
   instances); use the `qa_fea` instance. Keep `app.SilentOperation = False` and the Inventor window restored.
2. Open `work\fea\FEA_Output_Shaft_1st.ipt`; ensure the Analysis tab; either resume a fresh study
   (`FeaCreateSimCmd`, Static Analysis, name) or redo the two pins (`FeaCreateConstrPinCmd`, ribbon 476,82):
   pilot `(0,20,80)` radial only; rear `(0,20,495)` radial + axial — dialog moved to (250,130) first
   (`work\fea\step_pin3.py`), viewport projection via `work\fea\proj.py` (calibrated to camera:
   Eye (−85.655,−1.849,−27.48) cm, Target (0,0,32.55) cm, Up (−0.073,0.995,0.073), 25.23 px/cm, viewport
   (189,181,1731,779)).
3. Ribbon "Material" → override E 210 GPa, ν 0.30, Re 750 MPa, Rm 1000 MPa (or leave default and re-scale SF).
4. Loads on the Ø40 1st-gear seat (`FeaCreateLoadForceCmd` ribbon 590,90; pick `(0,20,307.5)` → screen
   (1012,524); tick "Use Vector Components"; Fx 4875.0, Fy 1888.2, Fz 1774.4 lbf) and Moment
   (`FeaCreateLoadMomentCmd` ribbon 716,107; Mx +6114.7, Mz −16799 lbf·in). If Settings→Units can be set to
   Metric, use the N / N·mm values from §5 instead.
5. Fixed constraint (`FeaCreateConstrFixedCmd` ribbon 424,108) on the flange end face or spline lands (Z 542–585).
6. Mesh settings (`FeaMeshSettingCmd`), Simulate (`FeaSimulateCmd`, Run), Report (`FeaGenerateReportCmd`) → parse
   the HTML report (table layout as in `scripts\shaft_bearing\fea_parse_reports.py`), convert psi→MPa (÷145.038)
   and in→mm (×25.4), compare with §5/§7; repeat with a second mesh density for convergence.
7. Fallback if UI automation stays unavailable: independent 3D linear-elastic FE (gmsh 5.0.0 + scikit-fem 12.0.2 +
   pyamg are installed; pattern in `scripts\gear_pump\gp_fea.py`) on a STEP/geometry of the same shaft with the
   same loads/BCs; that is **not** Inventor Stress Analysis and must be labelled as an independent check.

## 10. Limitations of this report

* No FEA result of any kind was produced; the study could not be saved as evidence either (instruction: close
  without saving). The only evidence is the screenshots and logs in `work\fea\` listed below.
* Linear static FEA alone (even when run) would not cover fatigue, stress concentration at shoulders/spline roots
  (peak stress is mesh-sensitive at sharp re-entrant edges of the as-modelled shaft), gear tooth/root stress,
  housing stiffness, or the needle-bearing contact; those remain NOT CHECKED as stated in `Stress_Report.md` §6.
* The as-delivered geometry has sharp shoulders and 90° spline-slot edges; a converged peak von Mises at those
  edges will be mesh-dependent and is not directly comparable with the nominal Ø40-section hand calc (S-14);
  compare nominal-section stress and deflection, and report peaks as mesh-sensitive.

## 11. Evidence files (`work\fea\`)

| File | Content |
|---|---|
| `FEA_Output_Shaft_1st.ipt` | Working copy of S5M-103 (SHA-256 identical to delivered part; never saved over) |
| `shot_04.png`, `shot_12.png` | Stress Analysis environment / ribbon ("Analysis" tab), study present |
| `shot_07.png` | Study tree with study `S5M_Output_Shaft_1stGear_LC1` (Material, Constraints, Loads, Contacts, Mesh, Results) |
| `shot_08.png`, `shot_after3_PIN_Rear30208_x505_RadialAxial.png` | Two pin-constraint glyphs on the shaft (pilot Z≈80; rear journal Z≈495) |
| `shot_proj.png` | Camera-projection calibration overlay (model stations Z=66…585 on the axis) |
| `shot_pin_dlg.png`, `shot_pin_opts_*.png`, `shot_pin_pick_*.png` | Pin dialog states (radial only / radial+axial) |
| `shot_force_dlg.png`, `shot_force_expanded.png`, `shot_force_afterpick_…png` | Force dialog in English units (`lbforce`), vector-components mode, OK disabled (pick not accepted) |
| `shot_14.png`, `force_fill.log`, `close.log`, `cam.log`, `probe_*.log` | Foreground/window state, pick failure log, close log, camera data, add-in and command probes |
| `proj.py`, `ui.py`, `step_*.py`, `wake.py`, `probe_*.py`, `check_pt.py`, `close_doc.py` | Automation scripts used for the attempt |

**Final FEA verdict: NOT RUN / BLOCKED → NOT CHECKED.** Hand calculations in `15_Validation_Reports\Stress_Report.md`
(S-14 strength PASS marginal SF 1.02; S-27 deflection FAIL 1.60 mm vs 0.10 mm; overall CONDITIONAL — NOT READY FOR
RELEASE) are unaffected and remain the only basis for the shaft assessment.
