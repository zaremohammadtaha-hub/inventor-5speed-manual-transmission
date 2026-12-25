# S5M — 5-Speed Manual Transmission

**Constant-mesh 5-speed manual transmission with three synchronizers, unsynchronised reverse and an H-pattern selector — full native CAD, 19 drawing sheets and a candid verification package.**

![S5M 5-speed manual transmission — assembled isometric view](media/hero.png)

![Autodesk Inventor 2027](https://img.shields.io/badge/Autodesk%20Inventor-2027-FF6A00)
![Status](https://img.shields.io/badge/status-Rev%20A.4%20%C2%B7%20release%20NO--GO%20at%20525%20N%C2%B7m-critical)
![License](https://img.shields.io/badge/license-not%20specified-lightgrey)

[English](README.md) | [فارسی](README.fa.md)

---

## At a glance

| | |
|---|---|
| **Project code** | S5M (`S5M-000` main assembly) |
| **Type** | 5-speed constant-mesh manual transmission: 3 synchronizers (1/2, 3/4, 5th), direct 4th, unsynchronised sliding-idler reverse with spring lockout, split aluminium housing, 4 shift rails / H-pattern gate plate |
| **Revision** | CAD **Rev A.4** (2026-12-24) — functional gear-selector redesign |
| **Tooling** | Autodesk Inventor Professional 2027 · mm, N·m, degrees |
| **Project file** | [`cad/5Speed_Manual_Transmission.ipj`](cad/5Speed_Manual_Transmission.ipj) |
| **Designed by** | Taha Zare |

> ### Engineering verdict
> **Kinematic deliverable complete; design validation conditional; RELEASE NO-GO at the 525 N·m design torque.**
> First gear, reverse train, shaft deflection and the reverse idler pin cantilever fail the strength checks. FEA and Dynamic Simulation were **not run**. See [Status, limitations & open items](#status-limitations--open-items).

---

## Overview

This repository contains the complete Autodesk Inventor model of a 5-speed manual gearbox sized around a 350 N·m input torque (service factor 1.5 → **525 N·m design torque**, 6500 rpm maximum input speed):

- **Gear train** — helical forward gears (mₙ = 3.5 mm, αₙ = 20°, β = 20°) on a 126.637 mm input–countershaft centre distance; direct 4th; spur reverse train with a sliding idler.
- **Synchronizers** — one common design (24-tooth dog hub, 24-lug sleeve, Ø62 cone at 7°) used on the 1/2, 3/4 and 5th gear sets.
- **Selector** — four Ø12 rails, three interlock pins, eight detent balls/springs, spring reverse lockout, and (Rev A.4) a functionally rebuilt selector with computed H-gate slots, spherical lever pivot, hollow tower and two-lug rail/fork yokes.
- **Housing** — cast AlSi10Mg lower casing + upper cover, split at Z = 0, 7 mm walls.
- **Deliverables** — 60 manufactured/hardware parts + 10 subassemblies + main assembly, 19 drawing sheets (`S5M-D01…D19`), 7 saved state configurations, a functional selector rig, kinematic results and 22 validation reports.

Tolerance for all texts: this is a **CAD/kinematic design deliverable**, not a released, validated product. The project documents its own failures explicitly.

---

## Key specifications

| Parameter | Value |
|---|---|
| Input torque / service factor / design torque | 350 N·m / 1.5 / **525 N·m** |
| Max input speed | 6500 rpm |
| Forward gears | Helical, mₙ = 3.5 mm, αₙ = 20°, β = 20°, b = 34…45 mm |
| Teeth — input / countershaft cluster | input z26; countershaft z42, z37 (3rd), z30 (2nd), z21 (1st), z45 (5th), z20 (reverse pinion) |
| Teeth — output gears | z31 (3rd), z38 (2nd), z47 (1st), z23 (5th), z45 spur (reverse) |
| Centre distance (input – countershaft) | 126.637 mm |
| Reverse train | Spur m 3.5, α 25°, b 40; z20 CS – z18 idler – z45 output; CS–idler 66.5 mm, output–idler 110.25 mm; idler slide 49 mm |
| Synchronizers | Common design: 24-tooth dog hub, 24-lug sleeve, cone mean Ø62 / 7°, design travel 9.5 mm (8.8 mm realised in CAD) |
| Bearings | 7207 (input front, 35×72×17); 2× 30207 (countershaft, 35×72×18.25); 30208 (output rear, 40×80×19.75); needle K20×26×17 (pilot); 4× K40×48×20 (free gears); K25×33×20 (idler) |
| Seals | 35×52×7 (input front), 38×62×8 (output rear) |
| Shift rails | 4 rails Ø12 at Z = 100; Y = −45 (1/2), −15 (3/4), +15 (5th), +45 (reverse) |
| Housing envelope | X −12…522, Y −232…112, Z −110…122 mm; split at Z = 0; AlSi10Mg |
| Lubricant | 75W-90 API GL-4, ≈1.6 L (**do not use GL-5**) |
| Materials | Gears 18CrNiMo7-6 · shafts 42CrMo4 · sync hub/sleeve 16MnCr5 · blocking ring CuSn6 brass · housing AlSi10Mg · gasket 0.5 mm fibre · fasteners grade 10.9 |

### Ratios and operating states

| Gear | Ratio | Output rpm at 6500 rpm input | Sleeve state (1/2, 3/4, 5th, reverse idler) |
|---|---:|---:|---|
| Neutral | — | — | 0, 0, 0, disengaged |
| 1st | 3.61538 | 1798 | −1, 0, 0, disengaged |
| 2nd | 2.04615 | 3177 | +1, 0, 0, disengaged |
| 3rd | 1.35343 | 4803 | 0, −1, 0, disengaged |
| 4th (direct) | 1.00000 | 6500 | 0, +1, 0, disengaged |
| 5th | 0.82564 | 7873 | 0, 0, +1, disengaged |
| Reverse | −3.63462 | −1788 | 0, 0, 0, engaged (idler shifted −49 mm from neutral) |

H-pattern gates, left to right: **1/2, 3/4, 5th, Reverse** (reverse guarded by a spring lockout).

---

## Model & verification summary

**Built and checked (Rev A.4):**

- **BOM** — 71 rows, 60 component part numbers, 202 component pieces (plus 10 module subassemblies and the main assembly); all exist on disk: 60 `.ipt` + 10 module `.iam` + 1 main `.iam`.
- **Main assembly** — `cad/11_Main_Assembly/5Speed_Manual_Transmission.iam`: 60 occurrences, 167 constraints, only the lower casing grounded. Kinematic ratio test PASS (ratios in the table above, 8.8 mm sleeve travel); all 7 saved state configurations verified.
- **Functional selector rig** — `cad/13_Simulation/Selector_Rig/Selector_Rig.iam`: 12 poses / 840 interference checks, 0 unintended failures. Reverse gate is blocked with the lockout plunger protruded (508 mm³) and free when retracted 15.5 mm.
- **Targeted 3D interference** — 379 test rows covering 362 distinct (assembly, unordered pair) tests, all PASS at 0.0 mm³ (Rev A.2 main states, `S5M-310` 193 pairs, `S5M-308` 80 pairs, main-state pin/washer 36 pairs).
- **Drawings** — 19 IDW + PDF sheets with dimension manifests in `cad/12_Drawings/`; combined PDF in [`drawings/S5M_Drawing_Package.pdf`](drawings/S5M_Drawing_Package.pdf).

**Evidence:** [`docs/validation/Final_Engineering_Report.md`](docs/validation/Final_Engineering_Report.md), [`RevA4_Selector_Functional_Report.md`](docs/validation/RevA4_Selector_Functional_Report.md), [`RevA3_CAD_Closure_Report.md`](docs/validation/RevA3_CAD_Closure_Report.md), [`RevA3_Analysis_Closure.md`](docs/validation/RevA3_Analysis_Closure.md), [`State_Config_Verification.md`](docs/validation/State_Config_Verification.md), [`BOM_Reconciliation.md`](docs/design_basis/BOM_Reconciliation.md).

---

## Status, limitations & open items

> **NOT RELEASE-READY.** This section is intentionally direct; the validation reports contain the full calculations.

**Strength / design failures at 525 N·m:**

- 1st gear and reverse gear strength **FAIL**; shaft deflection **FAILS**.
- Reverse idler pin cantilever: **SF 0.63**, 0.513 mm deflection, torque ceiling ≈ 102 N·m. No package-feasible reverse train passes at 525 N·m on the existing axes (a twin-rim constant-mesh idler was proposed but **not implemented**).

**Functionality not closed:**

- Direct reverse engagement via the lever's 49 mm travel is **not feasible** with a rigid lever; the Rev A.4 reverse gate is sized for a **12.2 mm relay input**, and that relay is **not modelled**.
- Physical interlock motion is **not checked**.
- iLogic rule `Select_Gear.iLogic` is delivered as a file, but native execution in Inventor is **not checked**.

**Analysis not performed:**

- **FEA is NOT RUN** and **Dynamic Simulation is NOT RUN** (the FEA report is a plan/sizing document, not results).

**Assembly/BOM gaps:**

- The main IAM is a **flat kinematic master**: 60 occurrences of 44 distinct part numbers; it does **not** nest the 10 module IAMs. **142 design pieces are not in the main IAM**; the standalone module IAMs hold 222 occurrences (`S5M-310`: 94, `S5M-308`: 36). See [`BOM_Reconciliation.md`](docs/design_basis/BOM_Reconciliation.md).
- **Unplaced hardware** (delivered as IPT only): S5M-412 ×4 and S5M-414 ×4 (output flange bolts), S5M-418 ×2 and S5M-419 ×2 (snap rings), plus S5M-410 ×16 (superseded).

**Drawing/documentation gaps:**

- Drawings are **not production-ready**: 8 of 19 sheets have no automatic dimensions; no section/detail views or balloons.
- Whole-assembly single-call interference was **not checked** (only the targeted pair/state tests listed above were run).

---

## Repository layout

```text
inventor-5speed-manual-transmission/
├─ cad/                              native Inventor project
│  ├─ 5Speed_Manual_Transmission.ipj
│  ├─ 01_Input_Shaft … 09_Housing/   part .ipt files by subsystem
│  ├─ 10_Subassemblies/              10 module .iam files
│  ├─ 11_Main_Assembly/              5Speed_Manual_Transmission.iam
│  ├─ 12_Drawings/                   19 .idw + 19 *.dims.json manifests
│  └─ 13_Simulation/                 state configs, selector rig, kinematic results
├─ automation/                       Build_Scripts/, Validation_Scripts/, iLogic_Rules/
├─ docs/                             SOURCE_README.md, design_basis/, validation/
├─ drawings/                         S5M_Drawing_Package.pdf, sheets/*.pdf, Drawing_Index.md
├─ exports/                          5Speed_Manual_Transmission.step, README_Exports.md, manifest
└─ media/                            hero.png, screenshots/*.png, videos/*.mp4
```

> The [original project README](docs/SOURCE_README.md) and the validation reports were written against the original folder layout. Mapping: `00_Design_Basis/` → `docs/design_basis/`, `15_Validation_Reports/` → `docs/validation/`, `14_Automation/` → `automation/`, `16_Exports/` → `exports/` + `drawings/` + `media/`, and every numbered CAD folder lives under `cad/`. Relative links inside `cad/` are preserved, so Inventor resolves the model as-is.

Excluded from publication: `work/` scratch, build logs, `OldVersions/`, `*.bak`, `*.000N.*`, progress dashboards and backup files.

---

## Deliverables

| Deliverable | Where |
|---|---|
| Drawing package (19 sheets, PDF) | [`drawings/S5M_Drawing_Package.pdf`](drawings/S5M_Drawing_Package.pdf) · index: [`drawings/Drawing_Index.md`](drawings/Drawing_Index.md) |
| Assembly STEP (≈52 MB) | [`exports/5Speed_Manual_Transmission.step`](exports/5Speed_Manual_Transmission.step) · notes: [`exports/README_Exports.md`](exports/README_Exports.md) |
| Bill of materials | [`docs/design_basis/BOM.csv`](docs/design_basis/BOM.csv) · [`BOM.md`](docs/design_basis/BOM.md) · [`BOM_Reconciliation.md`](docs/design_basis/BOM_Reconciliation.md) |
| Design basis | [`Design_Specification.md`](docs/design_basis/Design_Specification.md) · [`Assembly_and_Service_Manual.md`](docs/design_basis/Assembly_and_Service_Manual.md) · [`Parameter_Register.csv`](docs/design_basis/Parameter_Register.csv) · [`Assumption_Register.csv`](docs/design_basis/Assumption_Register.csv) · [`Engineering_Calculations.xlsx`](docs/design_basis/Engineering_Calculations.xlsx) |
| Engineering verdict | [`docs/validation/Final_Engineering_Report.md`](docs/validation/Final_Engineering_Report.md) |
| Torque / stress / motion / FEA plan | [`Torque_Report.md`](docs/validation/Torque_Report.md) · [`Stress_Report.md`](docs/validation/Stress_Report.md) · [`Motion_Report.md`](docs/validation/Motion_Report.md) · [`FEA_Report.md`](docs/validation/FEA_Report.md) |
| Selector & synchronizer design | [`Selector_Synchronizer_Design.md`](docs/validation/Selector_Synchronizer_Design.md) · [`RevA4_Selector_Functional_Report.md`](docs/validation/RevA4_Selector_Functional_Report.md) |
| QA records | [`QA_Report.md`](docs/validation/QA_Report.md) · [`QA_Closure_Report.md`](docs/validation/QA_Closure_Report.md) · [`RevA3_CAD_Closure_Report.md`](docs/validation/RevA3_CAD_Closure_Report.md) |
| Fastener stack check | [`docs/validation/Fastener_Stack_Check.md`](docs/validation/Fastener_Stack_Check.md) |
| Simulation data | [`cad/13_Simulation/kinematic_test_results.json`](cad/13_Simulation/kinematic_test_results.json) · [`configurations.json`](cad/13_Simulation/configurations.json) |
| Screenshots & videos | [`media/screenshots/`](media/screenshots) · [`media/videos/`](media/videos) (2 MP4 + posters) |
| Master parameters | [`automation/Build_Scripts/tmt_params.py`](automation/Build_Scripts/tmt_params.py) (read-only source of truth) |

---

## Opening the CAD

1. Clone this repository (or download it as a ZIP and extract **the whole folder**).
2. In Autodesk Inventor Professional 2027: **File → Manage → Projects** and add/open [`cad/5Speed_Manual_Transmission.ipj`](cad/5Speed_Manual_Transmission.ipj) (workspace = `cad/`).
3. Open [`cad/11_Main_Assembly/5Speed_Manual_Transmission.iam`](cad/11_Main_Assembly/5Speed_Manual_Transmission.iam) (File → Open). Floating states are saved under `cad/13_Simulation/Configurations/`; the selector rig is under `cad/13_Simulation/Selector_Rig/`.
4. **Keep the folder structure inside `cad/` intact** — all `.iam/.ipt/.idw` files reference each other by relative path. If a link is not found, point the project search path at `cad/` or resolve it once in the Resolve Link dialog.
5. Using an older Inventor release? Use the STEP export in `exports/` (geometry only, no assembly constraints or drawings). Files were authored in Inventor 2027 and cannot be opened natively by older versions.

---

## Automation scripts

`automation/Build_Scripts/`, `automation/Validation_Scripts/` and `automation/iLogic_Rules/` are the Python/COM scripts and iLogic rule used to build and check the model. They are included **for provenance and review only**:

- They target Autodesk Inventor Professional 2027 through `win32com` and were written for the author's original workspace layout.
- Local machine paths have been redacted (`<WORKSPACE>`, `<REPO_ROOT>`, `<USERPROFILE>`); output paths follow the original layout, not this repository's `cad/ drawings/ exports/` layout.
- Some shared helper modules from the authoring workspace are not bundled. Expect to adapt paths and imports before regenerating anything.
- Build scripts overwrite their output folders — never run them against your only copy of the CAD.

---

## Credits & license

- **Design, CAD modelling, analysis and documentation:** Taha Zare.
- **Automation:** Python + Autodesk Inventor COM build/check scripts (included under `automation/`).
- **License:** no license has been selected for this repository yet. No `LICENSE` file is included, which means all rights are reserved by default; add a license before reusing or redistributing the files.
