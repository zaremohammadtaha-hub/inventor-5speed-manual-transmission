# S5M 5-Speed Manual Transmission - BOM / Assembly Reconciliation

> **Rev A.3 update (latest; supersedes counts below where different):** BOM now has **71 rows / 60 component part numbers / 202 component pieces** after adding `S5M-420` Bolt M8x140 (4x in S5M-310) and redefining `S5M-411` as M8x25 (6x in S5M-310). Actual Rev A.3 placements in S5M-310 (94 occurrences): `S5M-409` = **36** (24 tapped flange + 6 front retainer + 6 rear cover), `S5M-420` = 4, `S5M-411` = 6, `S5M-413` = 28 (24 flange + 4 lever housing), `S5M-415` = 3, `S5M-416` = 1, `S5M-417` = 4, `S5M-178` = 4. `S5M-410` M8x40 is **superseded/not used** (flange uses M8x30 in tapped bosses); still unplaced: `S5M-412` x4, `S5M-414` x4, `S5M-418` x2, `S5M-419` x2 (plus superseded `S5M-410` x16). Module total stays 222 occurrences; S5M-308 stays 36. The sections below retain the Rev A.2 reconciliation text as the audit history; see `RevA3_CAD_Closure_Report.md` for the Rev A.3 changes.


> **Rev A.2 note (closure):** after 3D interference testing the housing front/rear flange lands were split around the shaft axes and the casing flange bolt count was reduced from 28 to 24 (M8?30 total 40, washers total 28); S5M-310 was regenerated at 94 occurrences (module total 222). The BOM `Qty` column remains the original design allocation; the `Placed_In` column carries the actual Rev A.2 placement counts. The 5 IPT-only part numbers (S5M-410, 412, 414, 418, 419) remain unplaced.


- **Date:** 2026-12-23 (documentation closure)
- **Scope:** reconciles `00_Design_Basis/BOM.csv` (70 rows, 59 component part numbers, 198 design pieces) with the actual occurrences in the main assembly (`11_Main_Assembly/5Speed_Manual_Transmission.iam`, 60 occurrences) and in the 10 standalone module subassemblies (`10_Subassemblies/S5M-301...310`, 222 occurrences).
- **Sources (no Autodesk Inventor / COM was used):** `14_Automation/Build_Scripts/tmt_main_build.py` (`occ_specs()`, main-assembly occurrence list), `14_Automation/Build_Scripts/tmt_build_subs.py` (every `Occurrences.Add` in the 10 module builders), `00_Design_Basis/BOM.csv`, and the occurrence counts recorded from the build (301=3, 302=3, 303=40, 304=9, 305=9, 306=9, 307=5, 308=36, 309=14, 310=94 after Rev A.2).
- **Fastener_Stack_Check.md:** `15_Validation_Reports/Fastener_Stack_Check.md` did not exist on disk when this note was written, so the fastener allocation below is derived directly from `tmt_build_subs.py`. If a later revision of that report differs, the build script is the placement source of truth and this table should be re-checked against it.

## 1. Headline reconciliation

| Quantity | Value |
|---|---:|
| BOM rows | 70 (59 components + 10 module subassemblies + 1 main assembly) |
| BOM component part numbers / design pieces | 59 / **198** |
| Main IAM component occurrences | **60** (44 distinct component part numbers, directly referenced `.ipt` files; no subassembly IAM is nested) |
| Module IAM occurrences (10 standalone files) | **222** (Rev A.2) |
| Total occurrence-instances (main + modules) | **290** |
| Design pieces represented in the main IAM | 60 |
| Design pieces **not** instantiated in the main IAM | **138** (15 part numbers) |
| ... of those, instantiated in at least one module IAM | 110 design pieces (10 part numbers) |
| ... of those, instantiated in **no assembly at all** | **28** design pieces (5 part numbers) - IPT only |

**Key statement:** the BOM design quantity is 198 component pieces, but the main assembly contains only 60 component occurrences. **138 piece-instances are not in the main IAM**; 110 of them are instantiated in the module subassemblies and **28 are not instantiated anywhere** (delivered as IPT files only, listed in section 6). The 10 module IAMs are independent breakdown assemblies (not nested in the main IAM), and they contain 222 occurrences - 52 more than the 170 design pieces they collectively represent, because several modules duplicate parts that also exist in other modules (section 7).

**Correction to QA_Report.md section 5 wording:** QA wrote "60 occurrences (59 part numbers, S5M-402 x2)". The 60 main occurrences actually reference **44 distinct part numbers** (S5M-402 x2, S5M-123 x2, S5M-161 x3, S5M-162 x3, S5M-163 x6, S5M-406 x4, S5M-415 x3, plus 34 part numbers x1). 15 component part numbers are absent from the main IAM: S5M-143, 144, 145, 164, 165, 409, 410, 411, 412, 413, 414, 417, 418, 419, 178.

## 2. Main assembly - 60 occurrences (from `tmt_main_build.py` `occ_specs()`)

| # | PartNo | Occurrence name(s) | Qty | Description |
|---:|---|---|---:|---|
| 1 | S5M-171 | `LOWER_CASING` | 1 | Lower casing |
| 2 | S5M-172 | `UPPER_COVER` | 1 | Upper cover |
| 3 | S5M-176 | `HOUSING_GASKET` | 1 | Housing gasket |
| 4 | S5M-173 | `FRONT_RETAINER` | 1 | Front bearing retainer |
| 5 | S5M-174 | `REAR_COVER` | 1 | Rear bearing cover |
| 6 | S5M-175 | `INSPECTION_COVER` | 1 | Inspection cover |
| 7 | S5M-140 | `LEVER_HOUSING` | 1 | Shift lever housing |
| 8 | S5M-141 | `GATE_PLATE` | 1 | Gate plate |
| 9 | S5M-139 | `SHIFT_LEVER` | 1 | Shift lever |
| 10 | S5M-142 | `SELECTOR_FINGER` | 1 | Selector finger |
| 11 | S5M-146 | `LOCKOUT_PLUNGER` | 1 | Reverse lockout plunger |
| 12, 13, 14 | S5M-415 | `PLUG_DRAIN`<br>`PLUG_LEVEL`<br>`PLUG_FILL` | 3 | Plug M18x1.5 (drain, level, fill) |
| 15 | S5M-416 | `BREATHER` | 1 | Breather M12x1.5 |
| 16 | S5M-131 | `RAIL_1_2` | 1 | Shift rail 1/2 |
| 17 | S5M-133 | `RAIL_3_4` | 1 | Shift rail 3/4 |
| 18 | S5M-135 | `RAIL_5` | 1 | Shift rail 5 |
| 19 | S5M-137 | `RAIL_R` | 1 | Shift rail Reverse |
| 20 | S5M-132 | `FORK_1_2` | 1 | Shift fork 1/2 |
| 21 | S5M-134 | `FORK_3_4` | 1 | Shift fork 3/4 |
| 22 | S5M-136 | `FORK_5` | 1 | Shift fork 5 |
| 23 | S5M-138 | `FORK_R` | 1 | Shift fork Reverse |
| 24 | S5M-401 | `BRG_IN_7207` | 1 | Bearing 7207 |
| 25, 26 | S5M-402 | `BRG_CS_F`<br>`BRG_CS_R` | 2 | Bearing 30207 (front, rear) |
| 27 | S5M-403 | `BRG_OUT_30208` | 1 | Bearing 30208 |
| 28 | S5M-407 | `SEAL_IN` | 1 | Seal 35x52x7 |
| 29 | S5M-408 | `SEAL_OUT` | 1 | Seal 38x62x8 |
| 30 | S5M-404 | `NEEDLE_PILOT` | 1 | Needle K20x26x17 pilot |
| 31, 32, 33, 34 | S5M-406 | `NEEDLE_3`<br>`NEEDLE_2`<br>`NEEDLE_1`<br>`NEEDLE_5` | 4 | Needle K40x48x20 (3rd, 2nd, 1st, 5th) |
| 35 | S5M-405 | `NEEDLE_IDLER` | 1 | Needle K25x33x20 idler |
| 36 | S5M-101 | `INPUT_SHAFT` | 1 | Input shaft |
| 37 | S5M-102 | `COUNTERSHAFT` | 1 | Countershaft cluster |
| 38 | S5M-103 | `OUTPUT_SHAFT` | 1 | Output shaft |
| 39 | S5M-111 | `GEAR_3` | 1 | 3rd gear |
| 40 | S5M-112 | `GEAR_2` | 1 | 2nd gear |
| 41 | S5M-113 | `GEAR_1` | 1 | 1st gear |
| 42 | S5M-114 | `GEAR_5` | 1 | 5th gear |
| 43 | S5M-115 | `REV_OUT_GEAR` | 1 | Reverse output gear |
| 44 | S5M-121 | `REV_IDLER` | 1 | Reverse idler |
| 45 | S5M-122 | `REV_PIN` | 1 | Reverse idler shaft |
| 46, 47 | S5M-123 | `REV_WASHER_F`<br>`REV_WASHER_R` | 2 | Idler thrust washer (front, rear) |
| 48, 49, 50 | S5M-161 | `HUB_34`<br>`HUB_12`<br>`HUB_5` | 3 | Sync hub (3/4, 1/2, 5th) |
| 51, 52, 53 | S5M-162 | `SLEEVE_34`<br>`SLEEVE_12`<br>`SLEEVE_5` | 3 | Sync sleeve (3/4, 1/2, 5th) |
| 54, 55, 56, 57, 58, 59 | S5M-163 | `RING_34F`<br>`RING_34R`<br>`RING_12F`<br>`RING_12R`<br>`RING_5F`<br>`RING_5R` | 6 | Blocking ring (6) |
| 60 | S5M-177 | `OUTPUT_FLANGE` | 1 | Output flange |

**Total: 60 occurrences, 44 distinct part numbers.** Grouped quantities: S5M-163 x6; S5M-406 x4; S5M-161 x3; S5M-162 x3; S5M-415 x3; S5M-123 x2; S5M-402 x2; and S5M-101, 102, 103, 111-115, 121, 122, 131-142, 146, 171-177, 401, 403-405, 407, 408 x1 each.

## 3. Module subassembly occurrence counts (from `tmt_build_subs.py` / build log)

| Module IAM | Occurrences | Content (part number x qty) |
|---|---:|---|
| S5M-301 | 3 | Input shaft: 101 x1, 401 x1, 407 x1 |
| S5M-302 | 3 | Countershaft: 102 x1, 402 x2 |
| S5M-303 | 40 | Output shaft: 103, 111-115 x1 each; 406 x4; 403, 408, 177 x1; sync 161 x3, 162 x3, 163 x6, 164 x9, 165 x6 |
| S5M-304 | 9 | Sync 1/2: 161 x1, 162 x1, 163 x2, 164 x3, 165 x2 |
| S5M-305 | 9 | Sync 3/4: 161 x1, 162 x1, 163 x2, 164 x3, 165 x2 |
| S5M-306 | 9 | Sync 5th: 161 x1, 162 x1, 163 x2, 164 x3, 165 x2 |
| S5M-307 | 5 | Reverse idler: 121 x1, 122 x1, 123 x2, 405 x1 |
| S5M-308 | 36 | Shift selector: 131-138 x1 each (4 rails + 4 forks), 139, 140, 141, 142, 146 x1; 143 x8, 144 x8, 145 x3; 178 x4 |
| S5M-309 | 14 | Bearing support: 401 x1, 402 x2, 403 x1, 404 x1, 405 x1, 406 x4, 407 x1, 408 x1, 173 x1, 174 x1 |
| S5M-310 | 94 | Housing (Rev A.2): 171, 172, 176, 173, 174, 175, 140, 141, 416 x1 each; 415 x3; 409 x40 (24 flange + 6 front ret + 6 rear cover + 4 lever); 413 x28 (24 flange + 4 lever); 411 x6; 417 x4; 178 x4 |
| **Total** | **222** (Rev A.2) | 10 standalone module IAMs; **none is nested in the main IAM** |

S5M-310 breakdown (Rev A.2) of 94 occurrences: 8 major parts (171, 172, 176, 173, 174, 175, 140, 141) + 3 plugs 415 + 1 breather 416 + 40 bolts 409 (24 casing flange + 6 front retainer + 6 rear bearing cover + 4 lever housing) + 28 washers 413 (24 flange + 4 lever housing) + 6 bolts 411 (inspection cover) + 4 dowel pins 417 + 4 rail plugs 178 = **94**. Rev A.2 split the front/rear flange lands around the shaft openings and reduced casing flange bolts from 28 to 24 (side lands 16 + front/rear lands 8).

S5M-308 breakdown of 36 occurrences: 4 rails (131, 133, 135, 137) + 4 forks (132, 134, 136, 138) + lever 139 + lever housing 140 + gate plate 141 + selector finger 142 + lockout plunger 146 + 8 detent balls 143 + 8 detent springs 144 + 3 interlock pins 145 + 4 rail plugs 178 = **36**.

## 4. Mapping of all 198 BOM component pieces to where they are instantiated

`Main_Qty` is the actual count in the main IAM; module columns are actual occurrence counts in the module IAMs. `Module_Total` is the sum of all module occurrences (modules overlap).

| PartNo | Qty (BOM) | Main_Qty | Module placements (qty) | Module_Total | Instantiated where |
|---|---:|---:|---|---:|---|
| S5M-101 | 1 | 1 | S5M-301 x1 | 1 | Main + module(s) |
| S5M-102 | 1 | 1 | S5M-302 x1 | 1 | Main + module(s) |
| S5M-103 | 1 | 1 | S5M-303 x1 | 1 | Main + module(s) |
| S5M-111 | 1 | 1 | S5M-303 x1 | 1 | Main + module(s) |
| S5M-112 | 1 | 1 | S5M-303 x1 | 1 | Main + module(s) |
| S5M-113 | 1 | 1 | S5M-303 x1 | 1 | Main + module(s) |
| S5M-114 | 1 | 1 | S5M-303 x1 | 1 | Main + module(s) |
| S5M-115 | 1 | 1 | S5M-303 x1 | 1 | Main + module(s) |
| S5M-161 | 3 | 3 | S5M-303 x3; S5M-304 x1; S5M-305 x1; S5M-306 x1 | 6 | Main + module(s) |
| S5M-162 | 3 | 3 | S5M-303 x3; S5M-304 x1; S5M-305 x1; S5M-306 x1 | 6 | Main + module(s) |
| S5M-163 | 6 | 6 | S5M-303 x6; S5M-304 x2; S5M-305 x2; S5M-306 x2 | 12 | Main + module(s) |
| S5M-164 | 9 | 0 | S5M-303 x9; S5M-304 x3; S5M-305 x3; S5M-306 x3 | 18 | Module(s) only (not in main) |
| S5M-165 | 6 | 0 | S5M-303 x6; S5M-304 x2; S5M-305 x2; S5M-306 x2 | 12 | Module(s) only (not in main) |
| S5M-121 | 1 | 1 | S5M-307 x1 | 1 | Main + module(s) |
| S5M-122 | 1 | 1 | S5M-307 x1 | 1 | Main + module(s) |
| S5M-123 | 2 | 2 | S5M-307 x2 | 2 | Main + module(s) |
| S5M-131 | 1 | 1 | S5M-308 x1 | 1 | Main + module(s) |
| S5M-132 | 1 | 1 | S5M-308 x1 | 1 | Main + module(s) |
| S5M-133 | 1 | 1 | S5M-308 x1 | 1 | Main + module(s) |
| S5M-134 | 1 | 1 | S5M-308 x1 | 1 | Main + module(s) |
| S5M-135 | 1 | 1 | S5M-308 x1 | 1 | Main + module(s) |
| S5M-136 | 1 | 1 | S5M-308 x1 | 1 | Main + module(s) |
| S5M-137 | 1 | 1 | S5M-308 x1 | 1 | Main + module(s) |
| S5M-138 | 1 | 1 | S5M-308 x1 | 1 | Main + module(s) |
| S5M-139 | 1 | 1 | S5M-308 x1 | 1 | Main + module(s) |
| S5M-140 | 1 | 1 | S5M-308 x1; S5M-310 x1 | 2 | Main + module(s) |
| S5M-141 | 1 | 1 | S5M-308 x1; S5M-310 x1 | 2 | Main + module(s) |
| S5M-142 | 1 | 1 | S5M-308 x1 | 1 | Main + module(s) |
| S5M-143 | 8 | 0 | S5M-308 x8 | 8 | Module(s) only (not in main) |
| S5M-144 | 8 | 0 | S5M-308 x8 | 8 | Module(s) only (not in main) |
| S5M-145 | 3 | 0 | S5M-308 x3 | 3 | Module(s) only (not in main) |
| S5M-146 | 1 | 1 | S5M-308 x1 | 1 | Main + module(s) |
| S5M-401 | 1 | 1 | S5M-301 x1; S5M-309 x1 | 2 | Main + module(s) |
| S5M-402 | 2 | 2 | S5M-302 x2; S5M-309 x2 | 4 | Main + module(s) |
| S5M-403 | 1 | 1 | S5M-303 x1; S5M-309 x1 | 2 | Main + module(s) |
| S5M-404 | 1 | 1 | S5M-309 x1 | 1 | Main + module(s) |
| S5M-405 | 1 | 1 | S5M-307 x1; S5M-309 x1 | 2 | Main + module(s) |
| S5M-406 | 4 | 4 | S5M-303 x4; S5M-309 x4 | 8 | Main + module(s) |
| S5M-407 | 1 | 1 | S5M-301 x1; S5M-309 x1 | 2 | Main + module(s) |
| S5M-408 | 1 | 1 | S5M-303 x1; S5M-309 x1 | 2 | Main + module(s) |
| S5M-409 | 18 | 0 | S5M-310 x40 | 40 | Module(s) only (not in main) |
| S5M-410 | 16 | 0 | - | 0 | **NOT PLACED ANYWHERE - IPT only** |
| S5M-411 | 6 | 0 | S5M-310 x6 | 6 | Module(s) only (not in main) |
| S5M-412 | 4 | 0 | - | 0 | **NOT PLACED ANYWHERE - IPT only** |
| S5M-413 | 40 | 0 | S5M-310 x28 | 28 | Module(s) only (not in main) |
| S5M-414 | 4 | 0 | - | 0 | **NOT PLACED ANYWHERE - IPT only** |
| S5M-415 | 3 | 3 | S5M-310 x3 | 3 | Main + module(s) |
| S5M-416 | 1 | 1 | S5M-310 x1 | 1 | Main + module(s) |
| S5M-417 | 4 | 0 | S5M-310 x4 | 4 | Module(s) only (not in main) |
| S5M-418 | 2 | 0 | - | 0 | **NOT PLACED ANYWHERE - IPT only** |
| S5M-419 | 2 | 0 | - | 0 | **NOT PLACED ANYWHERE - IPT only** |
| S5M-171 | 1 | 1 | S5M-310 x1 | 1 | Main + module(s) |
| S5M-172 | 1 | 1 | S5M-310 x1 | 1 | Main + module(s) |
| S5M-173 | 1 | 1 | S5M-309 x1; S5M-310 x1 | 2 | Main + module(s) |
| S5M-174 | 1 | 1 | S5M-309 x1; S5M-310 x1 | 2 | Main + module(s) |
| S5M-175 | 1 | 1 | S5M-310 x1 | 1 | Main + module(s) |
| S5M-176 | 1 | 1 | S5M-310 x1 | 1 | Main + module(s) |
| S5M-177 | 1 | 1 | S5M-303 x1 | 1 | Main + module(s) |
| S5M-178 | 8 | 0 | S5M-308 x4; S5M-310 x4 | 8 | Module(s) only (not in main) |

**Totals (Rev A.2):** Qty = 198; Main_Qty = 60; Module_Total = 222 (S5M-310 = 94). 44 part numbers appear in both the main IAM and at least one module; 10 part numbers appear only in modules; 5 part numbers appear nowhere.

## 5. The 138 design pieces not instantiated in the main IAM

| PartNo | Item | Qty (BOM) | In main | In module(s) | Status |
|---|---|---:|---:|---|---|
| S5M-164 | 12 | 9 | 0 | S5M-303 x9; S5M-304 x3; S5M-305 x3; S5M-306 x3 | In module(s) only |
| S5M-165 | 13 | 6 | 0 | S5M-303 x6; S5M-304 x2; S5M-305 x2; S5M-306 x2 | In module(s) only |
| S5M-143 | 29 | 8 | 0 | S5M-308 x8 | In module(s) only |
| S5M-144 | 30 | 8 | 0 | S5M-308 x8 | In module(s) only |
| S5M-145 | 31 | 3 | 0 | S5M-308 x3 | In module(s) only |
| S5M-409 | 41 | 18 | 0 | S5M-310 x40 | In module(s) only |
| S5M-410 | 42 | 16 | 0 | - | **In no assembly (IPT only, not placed)** |
| S5M-411 | 43 | 6 | 0 | S5M-310 x6 | In module(s) only |
| S5M-412 | 44 | 4 | 0 | - | **In no assembly (IPT only, not placed)** |
| S5M-413 | 45 | 40 | 0 | S5M-310 x28 | In module(s) only |
| S5M-414 | 46 | 4 | 0 | - | **In no assembly (IPT only, not placed)** |
| S5M-417 | 49 | 4 | 0 | S5M-310 x4 | In module(s) only |
| S5M-418 | 50 | 2 | 0 | - | **In no assembly (IPT only, not placed)** |
| S5M-419 | 51 | 2 | 0 | - | **In no assembly (IPT only, not placed)** |
| S5M-178 | 59 | 8 | 0 | S5M-308 x4; S5M-310 x4 | In module(s) only |
| **Total** | 15 part numbers | **138** | **0** | 110 in modules / 28 nowhere | |

Breakdown of the 138: **110 design pieces** (S5M-143 x8, 144 x8, 145 x3, 164 x9, 165 x6, 409 x18, 411 x6, 413 x40, 417 x4, 178 x8) are instantiated in modules; **28 design pieces** (S5M-410 x16, 412 x4, 414 x4, 418 x2, 419 x2) are not instantiated in any assembly.

## 6. BOM items instantiated in NO assembly (main or module) - delivered as IPT only, not placed

| PartNo | FileName | Description (design intent) | BOM Qty | Main | Modules | Finding |
|---|---|---|---:|---:|---:|---|
| S5M-410 | `S5M-410_Bolt_M8x40.ipt` | Hex flange bolt M8x40 grade 10.9: design BOM calls for 16 (lower casing / housing flange); not placed in any assembly - IPT only (housing flange is bolted with 24x S5M-409 M8x30 in S5M-310, Rev A.2) | 16 | 0 | 0 | **Delivered as IPT only, not placed** in any assembly |
| S5M-412 | `S5M-412_Bolt_M10x35.ipt` | Hex flange bolt M10x35 grade 10.9: design BOM calls for 4 (output flange to output shaft); not placed in any assembly - IPT only | 4 | 0 | 0 | **Delivered as IPT only, not placed** in any assembly |
| S5M-414 | `S5M-414_Washer_M10.ipt` | Flat washer M10: design BOM calls for 4 (one per M10x35 output flange bolt); not placed in any assembly - IPT only | 4 | 0 | 0 | **Delivered as IPT only, not placed** in any assembly |
| S5M-418 | `S5M-418_SnapRing_35.ipt` | Snap ring for dia 35 shaft: design BOM calls for 2 (input/countershaft bearings); not placed in any assembly - IPT only | 2 | 0 | 0 | **Delivered as IPT only, not placed** in any assembly |
| S5M-419 | `S5M-419_SnapRing_40.ipt` | Snap ring for dia 40 shaft: design BOM calls for 2 (output shaft); not placed in any assembly - IPT only | 2 | 0 | 0 | **Delivered as IPT only, not placed** in any assembly |
| **Total** | 5 part numbers | | **28** | **0** | **0** | |

These 5 files exist and passed their individual build/hardware checks (all 70 BOM CAD files are present on disk), but no assembly references them: S5M-410 M8x40 bolt (16) is not used because the casing flange in S5M-310 is bolted with 24x S5M-409 M8x30 (Rev A.2); S5M-412 M10x35 bolt (4) and S5M-414 M10 washer (4) are not placed on the output flange S5M-177 in S5M-303 (or in the main IAM); S5M-418 snap ring dia 35 (2) is not placed in S5M-301/S5M-302; S5M-419 snap ring dia 40 (2) is not placed in S5M-303.

## 7. Module subassembly duplication and over-instantiation (222 occurrences in Rev A.2 vs 198 design pieces)

The 10 module IAMs are standalone breakdowns; they are not nested in the main IAM. Their 222 occurrences in Rev A.2 (S5M-310 = 94; was 230 at Rev A.1) exceed the 170 design pieces they cover (198 minus 28 not placed anywhere) by **+52** because parts are repeated across modules and hardware counts differ from the design BOM:

| PartNo | BOM Qty | Module_Total | Delta | Reason |
|---|---:|---:|---:|---|
| S5M-161 | 3 | 6 | +3 | S5M-303 has 3 hubs AND S5M-304/305/306 have 1 each |
| S5M-162 | 3 | 6 | +3 | S5M-303 has 3 sleeves AND S5M-304/305/306 have 1 each |
| S5M-163 | 6 | 12 | +6 | S5M-303 has 6 rings AND S5M-304/305/306 have 2 each |
| S5M-164 | 9 | 18 | +9 | S5M-303 has 9 struts AND S5M-304/305/306 have 3 each |
| S5M-165 | 6 | 12 | +6 | S5M-303 has 6 springs AND S5M-304/305/306 have 2 each |
| S5M-140 | 1 | 2 | +1 | placed in both S5M-308 and S5M-310 |
| S5M-141 | 1 | 2 | +1 | placed in both S5M-308 and S5M-310 |
| S5M-401 | 1 | 2 | +1 | S5M-301 and S5M-309 |
| S5M-402 | 2 | 4 | +2 | S5M-302 (2) and S5M-309 (2) |
| S5M-403 | 1 | 2 | +1 | S5M-303 and S5M-309 |
| S5M-405 | 1 | 2 | +1 | S5M-307 and S5M-309 |
| S5M-406 | 4 | 8 | +4 | S5M-303 (4) and S5M-309 (4) |
| S5M-407 | 1 | 2 | +1 | S5M-301 and S5M-309 |
| S5M-408 | 1 | 2 | +1 | S5M-303 and S5M-309 |
| S5M-409 | 18 | 40 | +22 | actual placement 40 in S5M-310 (24 flange + 6 front + 6 rear + 4 lever) vs BOM 18 (Rev A.2) |
| S5M-410 | 16 | 0 | -16 | not placed anywhere (IPT only) |
| S5M-412 | 4 | 0 | -4 | not placed anywhere (IPT only) |
| S5M-413 | 40 | 28 | -12 | actual placement 28 in S5M-310 (24 flange + 4 lever) vs BOM 40 (Rev A.2) |
| S5M-414 | 4 | 0 | -4 | not placed anywhere (IPT only) |
| S5M-418 | 2 | 0 | -2 | not placed anywhere (IPT only) |
| S5M-419 | 2 | 0 | -2 | not placed anywhere (IPT only) |
| S5M-173 | 1 | 2 | +1 | placed in both S5M-309 and S5M-310 |
| S5M-174 | 1 | 2 | +1 | placed in both S5M-309 and S5M-310 |
| **Total (Rev A.2)** | **198** | **222** | **+24** | 170 design pieces are covered by modules and over-instantiated by +52; 28 design pieces are not placed anywhere (-28): +52 - 28 = +24 |

Note on S5M-178 rail plugs: module total 8 equals BOM 8, but it is 4 plugs in S5M-308 + 4 plugs in S5M-310 at the same nominal positions (x = 540, y = -45/-15/+15/+45, z = 100) - i.e. duplicated between the two modules, not 8 distinct plugs in one assembly.

## 8. Hardware allocation: design BOM vs actual CAD placement (`tmt_build_subs.py`)

| PartNo | Hardware | BOM Qty | Old BOM Subassembly text | Actual S5M-308 | Actual S5M-309 | Actual S5M-310 | Actual total in modules | Main | Verdict |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| S5M-409 | Bolt M8x30 | 18 | S5M-308/309/310 (4/6/8) | 0 | 0 | 40 | 40 | 0 | Qty mismatch: 40 placed vs 18 BOM; all in S5M-310 (24 flange + 6 front retainer + 6 rear cover + 4 lever housing, Rev A.2); none in S5M-308/309 |
| S5M-410 | Bolt M8x40 | 16 | S5M-310_Housing_Assembly | 0 | 0 | 0 | 0 | 0 | NOT PLACED anywhere; IPT only (flange uses 24x M8x30 S5M-409, Rev A.2) |
| S5M-411 | Bolt M8x16 | 6 | S5M-310_Housing_Assembly | 0 | 0 | 6 | 6 | 0 | Match (6 inspection cover bolts in S5M-310) |
| S5M-412 | Bolt M10x35 | 4 | S5M-303_Output_Shaft_Assembly | 0 | 0 | 0 | 0 | 0 | NOT PLACED anywhere; IPT only |
| S5M-413 | Washer M8 | 40 | S5M-308/309/310 (4/6/30) | 0 | 0 | 28 | 28 | 0 | Qty mismatch: 28 placed vs 40 BOM; all in S5M-310 (24 flange + 4 lever housing, Rev A.2); none under the 6 front retainer or 6 rear cover bolts |
| S5M-414 | Washer M10 | 4 | S5M-303_Output_Shaft_Assembly | 0 | 0 | 0 | 0 | 0 | NOT PLACED anywhere; IPT only |
| S5M-415 | Plug M18x1.5 | 3 | S5M-310_Housing_Assembly | 0 | 0 | 3 | 3 | 3 | Match in S5M-310; also 3 in main |
| S5M-416 | Breather M12x1.5 | 1 | S5M-310_Housing_Assembly | 0 | 0 | 1 | 1 | 1 | Match in S5M-310; also 1 in main |
| S5M-417 | Dowel pin 8x24 | 4 | S5M-310_Housing_Assembly | 0 | 0 | 4 | 4 | 0 | Match (4 in S5M-310) |
| S5M-418 | Snap ring dia 35 | 2 | S5M-301/302 (1 each) | 0 | 0 | 0 | 0 | 0 | NOT PLACED anywhere; IPT only |
| S5M-419 | Snap ring dia 40 | 2 | S5M-303_Output_Shaft_Assembly | 0 | 0 | 0 | 0 | 0 | NOT PLACED anywhere; IPT only |
| S5M-178 | Fork rail plug | 8 | S5M-310_Housing_Assembly | 4 | 0 | 4 | 8 | 0 | Total 8 matches BOM, but split 4 in S5M-308 + 4 in S5M-310 (duplicated positions) |

Additional placement corrections now reflected in `BOM.csv`:

- **S5M-301** contains only S5M-101 + S5M-401 + S5M-407 (3 occurrences). It does **not** contain S5M-404 (pilot needle is placed in S5M-309) or S5M-418 (not placed anywhere).
- **S5M-302** contains only S5M-102 + 2x S5M-402 (3 occurrences). It does **not** contain S5M-418.
- **S5M-303** contains S5M-103 + gears 111-115 + 4x S5M-406 + S5M-403 + S5M-408 + S5M-177 + 3 complete synchronizer sets (161 x3, 162 x3, 163 x6, 164 x9, 165 x6) = 40 occurrences. It does **not** contain S5M-412, S5M-414 or S5M-419.
- **S5M-308** contains no bolts or washers. It has rails/forks 131-138, 139, 140, 141, 142, 146, 8x 143, 8x 144, 3x 145 and 4x 178 = 36 occurrences.
- **S5M-309** contains no bolts or washers. It has 14 occurrences: 401, 402 x2, 403, 404, 405, 406 x4, 407, 408, 173, 174.
- **S5M-310** contains 94 occurrences (Rev A.2) as detailed in section 3; in particular **40** M8x30 S5M-409 bolts (not 18) and **28** M8 washers S5M-413 (not 40), and **no** M8x40 S5M-410 bolts. The 24 casing flange bolts are S5M-409 M8x30, not S5M-410 M8x40; flange bolt count was reduced from 28 (Rev A.1) to 24 when the front/rear flange lands were split around the shaft openings.
- The old BOM descriptions of rows S5M-301, 302, 303, 308, 309, 310 and the hardware rows S5M-409, 410, 412, 413, 414, 418, 419 were corrected in `BOM.csv`; `Qty` values were deliberately left at the original design quantities (198 total) so the discrepancy remains visible and auditable.

## 9. Reconciliation verdict

- **Main IAM:** 60/60 occurrences accounted for; 44 distinct component part numbers; no subassembly nested. Flat kinematic master as disclosed in `Final_Engineering_Report.md` section 9.4.
- **BOM vs main IAM:** 198 design pieces vs 60 occurrences - **138 pieces not in main**; documented here (closes QA finding D-04 for BOM documentation, not for CAD content).
- **Not instantiated anywhere:** **28 pieces / 5 part numbers** (S5M-410 x16, S5M-412 x4, S5M-414 x4, S5M-418 x2, S5M-419 x2) - delivered as IPT only, not placed.
- **Module IAMs:** 222 occurrences across 10 standalone module files (3/3/40/9/9/9/5/36/14/94 in Rev A.2), matching the build script and build log. (Rev A.1 had 230 because 4 more flange bolts + 4 more washers were placed.)
- **Hardware allocation (Rev A.2):** actual placements differ from the design BOM for S5M-409 (40 vs 18), S5M-413 (28 vs 40), and S5M-410/412/414/418/419 (0 placed); these are recorded, not silently normalised.
