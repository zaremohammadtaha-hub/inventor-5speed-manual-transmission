# S5M 5-Speed Manual Transmission

**Status: CAD Rev A.4 (functional gear selector redesign) / KINEMATIC DELIVERABLE COMPLETE - DESIGN VALIDATION CONDITIONAL, RELEASE NO-GO (2026-12-23 late evening).**
Rev A.4 (2026-12-24): gear selector rebuilt to be geometrically functional - computed H-gate slots, spherical lever pivot ball on integral tower seat, hollow tower, selector window + detent spring pockets in upper cover, two-lug rail/fork yokes, seated detent balls, reverse lockout plunger at the reverse gate. Native selector rig (`13_Simulation/Selector_Rig/Selector_Rig.iam`): 12 poses / 840 interference checks, 0 unintended failures; reverse gate blocked with plunge protruded (508 mm3) and free when retracted 15.5 mm. Kinematic 7 states re-run: all PASS; state configs 7/7 PASS; S5M-310 193/193 and S5M-308 80/80 targeted pairs PASS. Reverse direct 49 mm lever travel is not feasible: reverse gate is sized for a 12.2 mm relay input, relay not modelled; release remains NO-GO. Details: `15_Validation_Reports/RevA4_Selector_Functional_Report.md`.
All 71 BOM rows / 60 component part numbers / 202 component pieces are built on disk. The native main assembly (`11_Main_Assembly/5Speed_Manual_Transmission.iam`, 60 occurrences, 167 constraints, only lower casing grounded) passed the kinematic ratio tests (Neutral 0.000 deg; 3.61538 / 2.04615 / 1.35343 / 1.00000 direct / 0.82564 / -3.63462; travel 8.8 mm) and all 7 saved state configurations were individually verified (Rev A.2 re-run; states not re-driven after the local Rev A.3 material changes). Rev A.3 closed the CAD-actionable fastener stack findings (tapped flange bosses, retainer/rear-cover/inspection/lever-housing joints, long-shank plugs/breather, dowels), added rail detent notches, completed the H-pattern gate plate and re-profiled the reverse pin/washer seat. Targeted 3D interference: Rev A.2 main states 68 unique pairs (70 rows) + Rev A.3 `S5M-310` 193 pairs + `S5M-308` 80 pairs + main-state pin/washer 36 pairs: **379 test rows; 362 distinct (assembly, unordered pair) tests** (15 main-state pairs repeat Rev A.2 pairs), all PASS 0.0 mm3; S5M-310 batch re-run at 22:14 on final geometry. BOM adds `S5M-420` Bolt M8x140 (4x) and redefines `S5M-411` as M8x25; `S5M-410` is superseded.
Read `15_Validation_Reports/RevA3_CAD_Closure_Report.md` and `RevA3_Analysis_Closure.md` first, then `Final_Engineering_Report.md` (addenda at the end), `QA_Closure_Report.md` (Rev A.2 snapshot), `QA_Report.md`, `Stress_Report.md`, `Torque_Report.md`, `Motion_Report.md`, `Fastener_Stack_Check.md`, `RevB_Design_Closure_Report.md`, `FEA_Report.md`, `Documentation_Closure_Note.md`. **The design remains NOT release-ready at 525 N.m:** 1st gear and reverse strength plus shaft deflection FAIL; the Rev A.3 analysis shows the reverse idler pin cantilever now FAILS (SF 0.63, 0.513 mm deflection, ceiling ~102 N.m) and no package-feasible reverse train passes at 525 N.m on the existing axes (twin-rim constant-mesh idler proposed, not implemented); FEA and Dynamic Simulation were NOT RUN; snap rings S5M-418/419 and output flange bolts S5M-412/414 are not placed; drawings are not production-ready (8/19 sheets without auto dims, no section/detail/balloons); whole-assembly single-call interference, iLogic native execution and physical interlock motion are NOT CHECKED.

- **Project code / name:** S5M / `S5M_5Speed_Manual_Transmission`
- **Design basis:** 5-speed constant-mesh manual transmission with 3 synchronizers (1/2, 3/4, 5th),
  direct 4th gear, unsynchronised sliding-idler Reverse with spring lockout, cast aluminium
  split housing (upper cover + lower casing), 4 shift rails / H-pattern gate plate.
- **Master parameter file:** `14_Automation/Build_Scripts/tmt_params.py` (read-only source of truth;
  do not edit - all scripts, CAD and documents derive from it).
- **Units:** mm, N.m, degrees. Assembly frame: X = shaft axis (front negative, rear positive),
  Y = lateral (main axis Y = 0, countershaft at Y = -126.637), Z = vertical (sump below).

## Directory map

| Folder | Content |
|---|---|
| `00_Design_Basis/` | `BOM.csv`, `BOM.md`, `BOM_Reconciliation.md`, `Design_Specification.md`, `Assembly_and_Service_Manual.md`, `Parameter_Register.csv`, `Assumption_Register.csv`, `Gear_Ratio_Calculations.csv`, `Engineering_Calculations.xlsx` |
| `01_Input_Shaft/` | S5M-101 input shaft (integral z26 helical gear, 4th-gear dog ring) |
| `02_Countershaft/` | S5M-102 countershaft cluster (6 integral gears: z42, z37, z30, z21, z45, z20) |
| `03_Output_Shaft/` | S5M-103 output shaft |
| `04_Gear_Sets/` | S5M-111..115 output gears (3rd, 2nd, 1st, 5th, Reverse) |
| `05_Synchronizers/` | S5M-161..165 common synchronizer parts (hub, sleeve, blocking ring, strut, spring) |
| `06_Reverse_Mechanism/` | S5M-121..123 reverse idler, fixed shaft, thrust washers |
| `07_Shift_Selector/` | S5M-131..146 rails, forks, lever, housing, gate plate, finger, detents, interlock, lockout |
| `08_Bearings_And_Fasteners/` | S5M-401..419 bearings, seals, bolts, washers, plugs, breather, dowels, snap rings |
| `09_Housing/` | S5M-171..178 lower casing, upper cover, retainers, inspection cover, gasket, output flange, rail plugs |
| `10_Subassemblies/` | S5M-301..310 subassemblies (shafts, synchronizers, reverse idler, selector, bearing support, housing) |
| `11_Main_Assembly/` | `5Speed_Manual_Transmission.iam` complete assembly (PartNo `S5M-000`) |
| `12_Drawings/` | 19 drawing sheets `S5M-D01…D19` (IDW + PDF + dims manifests), `Drawing_Index.md` |
| `13_Simulation/` | `kinematic_test_results.json`, `configurations.json`, `Configurations/State_*.iam` |
| `14_Automation/Build_Scripts/` | Parametric build scripts: `tmt_params.py`, `tmt_gear_math.py`, `tmt_gear_cache.py`, `tmt_inv.py`, `tmt_parts_*.py`, `tmt_main_build*.py`, `tmt_build_subs.py`, `tmt_drawings.py`, plus fast CAD kit (`inv_*.py`), `inventor_bridge.py`, `tmt_bom.py`, `tmt_pdf_merge.py` |
| `14_Automation/iLogic_Rules/`, `Validation_Scripts/` | `Select_Gear.iLogic`; `tmt_sim.py`, `tmt_make_configs.py`, `test_gear_math.py` |
| `15_Validation_Reports/` | `Final_Engineering_Report.md`, `Torque_Report.md`, `Stress_Report.md`, `Selector_Synchronizer_Design.md`, `Motion_Report.md`, `QA_Report.md`, `Documentation_Closure_Note.md`, `Calculation_Data.json` |
| `16_Exports/` | `5Speed_Manual_Transmission.step`, `S5M_Drawing_Package.pdf`, `Deliverable_Manifest.json`, `README_Exports.md`, `Screenshots/*.png` |
| `work/` | Scratch: logs, calculation scripts/evidence (`analysis/`, `fea/`, `hardware/`, `gear_math/`, `logs/`), smoke-test part, build result JSONs (obsolete OldVersions/backup/scratch removed in cleanup) |

## How to open in Autodesk Inventor

1. Start **Autodesk Inventor Professional 2027**.
2. Open the main assembly: `File > Open > 11_Main_Assembly/5Speed_Manual_Transmission.iam`.
   All parts are referenced from the numbered folders of this project; keep the folder structure
   intact (do not rename/move individual `.ipt`/`.iam` files). If a file is not found, use
   `File > Manage > Projects` and add this project folder to the active project's search paths, or
   resolve each file once via the `Resolve Link` dialog.
3. Open a subassembly from `10_Subassemblies/` or a single part from its numbered folder for
   detail work. Drawings go to `12_Drawings/`, exports to `16_Exports/`.
4. Do **not** run the build scripts with Inventor open unless intended - `inventor_bridge.py` attaches
   to the running Inventor instance and builds/modifies documents via COM.

Command-line helpers (pure Python, no Inventor needed):

```powershell
python 14_Automation\Build_Scripts\tmt_bom.py            # BOM summary + CAD file presence check
python 14_Automation\Build_Scripts\tmt_bom.py --md       # regenerate 00_Design_Basis\BOM.md
python 14_Automation\Build_Scripts\tmt_pdf_merge.py merge out.pdf a.pdf b.pdf
python 14_Automation\Build_Scripts\tmt_pdf_merge.py render in.pdf out_dir 150
```

(If `python` is not on PATH, use `python`.)

## Key parameters (from `tmt_params.py`)

| Parameter | Value |
|---|---|
| Input torque / service factor / design torque | 350 N.m / 1.5 / 525 N.m |
| Max input speed | 6500 rpm |
| Forward gears | Helical, mn = 3.5 mm, alpha_n = 20 deg, beta = 20 deg, b = 34..45 mm |
| Gear teeth: input / CS cluster | input z26; CS z42, z37 (3rd), z30 (2nd), z21 (1st), z45 (5th), z20 (reverse pinion) |
| Gear teeth: output | z31 (3rd), z38 (2nd), z47 (1st), z23 (5th), z45 spur (reverse) |
| Center distance (input - countershaft) | 126.637 mm |
| Reverse train | Spur m 3.5, alpha 25 deg, b 40; z20 CS - z18 idler - z45 output; CS-idler 66.5 mm, output-idler 110.25 mm; idler slides 49 mm |
| Axial stations X (mm) | input gear 45, hub 3/4 110, 3rd 153, 2nd 215, hub 1/2 260, 1st 307.5, hub 5 353, 5th 395, reverse 451; bearings at 0 / 505 |
| Synchronizers | Common design: 24-tooth dog hub, 24-lug sleeve, cone mean dia 62 / 7 deg, design travel 9.5 mm (8.8 mm realized in CAD Rev A.2); 1/2, 3/4, 5th |
| Bearings | 7207 (input front, 35x72x17); 2x 30207 (countershaft, 35x72x18.25); 30208 (output rear, 40x80x19.75); needle K20x26x17 (pilot); 4x K40x48x20 (free gears); K25x33x20 (idler) |
| Seals | 35x52x7 (input front), 38x62x8 (output rear) |
| Shift selector | 4 rails dia 12 at Z = 100, Y = -45 (1/2), -15 (3/4), +15 (5th), +45 (Reverse); 8 detent balls/springs; 3 interlock pins; reverse lockout plunger |
| Housing | X -12..522, Y -232..112, Z -110..122, split at Z = 0, wall 7 mm, AlSi10Mg |
| Lubricant | 75W-90 API GL-4, approx. 1.6 L (do not use GL-5) |
| Materials | Gears 18CrNiMo7-6; shafts 42CrMo4; sync hub/sleeve 16MnCr5; blocking ring CuSn6 brass; housing AlSi10Mg; gasket 0.5 mm fibre; fasteners grade 10.9 |

## Ratios and operating states

| Gear | Ratio | Output rpm at 6500 rpm input | Sleeve state (1/2, 3/4, 5th, reverse idler) |
|---|---:|---:|---|
| Neutral | - | - | 0, 0, 0, disengaged |
| 1st | 3.615 | 1798 | -1, 0, 0, disengaged |
| 2nd | 2.046 | 3177 | +1, 0, 0, disengaged |
| 3rd | 1.353 | 4803 | 0, -1, 0, disengaged |
| 4th (direct) | 1.000 | 6500 | 0, +1, 0, disengaged |
| 5th | 0.826 | 7873 | 0, 0, +1, disengaged |
| Reverse | -3.635 | -1788 | 0, 0, 0, engaged (idler shifted -49 mm from neutral) |

H-pattern gates left to right: **1/2, 3/4, 5th, Reverse** (Reverse protected by spring lockout).
See `00_Design_Basis/Assembly_and_Service_Manual.md` for the full assembly sequence, torques,
operating instructions, maintenance and troubleshooting.

## BOM summary (from `00_Design_Basis/BOM.csv`)

| Category | Part numbers | Qty (pieces) |
|---|---:|---:|
| 01_Input_Shaft | 1 | 1 |
| 02_Countershaft | 1 | 1 |
| 03_Output_Shaft | 1 | 1 |
| 04_Gear_Sets | 5 | 5 |
| 05_Synchronizers | 5 | 27 |
| 06_Reverse_Mechanism | 3 | 4 |
| 07_Shift_Selector | 16 | 32 |
| 08_Bearings_And_Fasteners | 19 | 112 |
| 09_Housing | 8 | 15 |
| **Component parts (01-09)** | **59** | **198** |
| 10_Subassemblies | 10 | 10 |
| 11_Main_Assembly | 1 | 1 |
| **All rows** | **71** | **213** |

## Operating / project status notes

- **BUILT / VERIFIED (2026-12-23, Rev A.3):** all 71 BOM rows exist on disk (`tmt_bom.py --strict` exits 0, 60 `.ipt` + 10 module `.iam` + 1 main `.iam`; 0 missing).
- Delivered: CAD models in folders 01-11, 19 drawings in `12_Drawings/`, 7 state configurations + kinematic results in `13_Simulation/`, analysis reports in `15_Validation_Reports/`, and exports in `16_Exports/`.
- **BOM reconciliation (see `00_Design_Basis/BOM_Reconciliation.md`):** the design BOM lists 202 component pieces (60 part numbers), but the main IAM is a flat kinematic master with 60 component occurrences (44 distinct part numbers) and does not nest the 10 module IAMs. **142 design pieces are not in the main IAM**; the 10 standalone module IAMs contain 222 occurrences (Rev A.3; S5M-310 = 94, S5M-308 = 36). **Unplaced:** S5M-410 x16 (superseded), S5M-412 x4, S5M-414 x4, S5M-418 x2, S5M-419 x2 = 28 pieces / 5 part numbers delivered as IPT only. Hardware actually placed in S5M-310: 36x S5M-409 M8x30 (24 tapped flange + 6 front retainer + 6 rear cover), 4x S5M-420 M8x140 (lever housing/gate plate), 6x S5M-411 M8x25 (inspection cover), 28x S5M-413 washer, 3x S5M-415, 1x S5M-416, 4x S5M-417, 4x S5M-178.
- The design is NOT release-ready at 525 N.m design torque: 1st gear, reverse train, shaft deflection and the reverse idler pin cantilever fail the checks; FEA, Dynamic Simulation, whole-assembly interference and physical interlock motion are NOT CHECKED. See `RevA3_CAD_Closure_Report.md`, `RevA3_Analysis_Closure.md`, `QA_Closure_Report.md` and `Final_Engineering_Report.md`.

## Deliverables map / documentation links

| Topic | Document / file |
|---|---|
| Start here / engineering verdict | `15_Validation_Reports/Final_Engineering_Report.md` |
| Design basis and parameters | `00_Design_Basis/Design_Specification.md`, `14_Automation/Build_Scripts/tmt_params.py`, `00_Design_Basis/Parameter_Register.csv`, `00_Design_Basis/Assumption_Register.csv` |
| Bill of materials | `00_Design_Basis/BOM.csv`, `00_Design_Basis/BOM.md` (regenerated by `tmt_bom.py --md`) |
| BOM vs assembly reconciliation | `00_Design_Basis/BOM_Reconciliation.md` |
| Analysis reports | `15_Validation_Reports/Torque_Report.md`, `Stress_Report.md`, `Motion_Report.md`, `Selector_Synchronizer_Design.md`, `Calculation_Data.json`, `00_Design_Basis/Engineering_Calculations.xlsx` |
| Independent QA audit (unchanged audit record) | `15_Validation_Reports/QA_Report.md` |
| Documentation closure note | `15_Validation_Reports/Documentation_Closure_Note.md` |
| Assembly and service manual | `00_Design_Basis/Assembly_and_Service_Manual.md` |
| Drawings | `12_Drawings/Drawing_Index.md`, `12_Drawings/S5M-D01...D19.idw/.pdf` |
| Simulation / configurations | `13_Simulation/kinematic_test_results.json`, `13_Simulation/configurations.json`, `13_Simulation/Configurations/State_*.iam` |
| Exports manifest | `16_Exports/README_Exports.md`, `16_Exports/Deliverable_Manifest.json` |
| STEP / drawing package / screenshots | `16_Exports/5Speed_Manual_Transmission.step`, `16_Exports/S5M_Drawing_Package.pdf` (19 pages), `16_Exports/Screenshots/` (6 valid PNGs) |
