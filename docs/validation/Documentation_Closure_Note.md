# S5M - Documentation Closure Note

- **Date:** 2026-12-23
- **Scope:** documentation-only closure of the QA findings that concern the BOM, README, BOM-to-assembly reconciliation and exports documentation. **No CAD file, `tmt_params.py`, `QA_Report.md`, `Final_Engineering_Report.md` or other analysis report was edited.** No Autodesk Inventor / COM session was used.
- **Audit record:** `15_Validation_Reports/QA_Report.md` is preserved unchanged as the independent audit record; findings that need CAD, analysis or drawing work remain open there (see section 3).

## 1. QA documentation findings and disposition

| QA ID | Finding (from QA_Report.md) | Action taken | Status |
|---|---|---|---|
| **D-01** | `00_Design_Basis/BOM.md` header said `Status: IN PROGRESS / PLANNED` and notes claimed every row was `PLANNED`, while `BOM.csv` rows were all `BUILT`. | Updated `14_Automation/Build_Scripts/tmt_bom.py`: header now generated as `Status: **BUILT / VERIFIED - 70/70 CAD files present on disk**`; notes rewritten (BUILT status, reconciliation summary, actual hardware allocation, not-placed items). Added `Main_Qty` and `Placed_In` columns to the generated tables. Regenerated `00_Design_Basis/BOM.md` with `python 14_Automation\\Build_Scripts\\tmt_bom.py --md`; `--strict` confirms 70/70 CAD files present (exit 0). | **CLOSED** |
| **D-02** | `README.md` header said deliverable complete, but the status notes still said `IN PROGRESS` / deliverables "still to come"; directory map called `00_Design_Basis` "planning documents". | Updated `README.md`: removed stale "planning"/"IN PROGRESS" wording, status notes now say BUILT / VERIFIED, added exact BOM reconciliation note (198 pieces vs 60 main occurrences; 138 not in main; 28 pieces / 5 part numbers not placed anywhere) and a **Deliverables map / documentation links** section linking the BOM, reconciliation, reports, drawings, simulation and exports. | **CLOSED** |
| **D-04** (documentation part) | BOM has 198 component pieces but main IAM has 60 occurrences; 138 hardware/internal piece-instances are in module subassemblies and the reconciliation was not documented in the BOM. | Added `Placed_In` and `Main_Qty` columns to `00_Design_Basis/BOM.csv` (70 rows; all `Status = BUILT`; 11 columns: Item, PartNo, FileName, Description, Qty, Material_Spec, Category, Subassembly, Status, Placed_In, Main_Qty). Corrected Subassembly allocation text and assembly/hardware row descriptions to match `tmt_build_subs.py` and `tmt_main_build.py`. Wrote `00_Design_Basis/BOM_Reconciliation.md` with: main 60-occurrence list, module occurrence counts (3/3/40/9/9/9/5/36/14/102 = 230), full mapping of the 198 pieces, the 138 pieces not in the main IAM, the 28 pieces / 5 part numbers instantiated in no assembly (S5M-410 x16, S5M-412 x4, S5M-414 x4, S5M-418 x2, S5M-419 x2 - delivered as IPT only, not placed), module duplication (+60 over the 170 covered design pieces), and the design-BOM vs actual hardware allocation table. | **CLOSED as documentation** (the CAD content is unchanged: the main IAM still has 60 occurrences, 138 pieces remain outside it and 28 pieces remain unplaced; this is now disclosed, not silently normalized) |
| **D-05** (documentation part) | Screenshot count discrepancy: Final Engineering Report/brief say 8, QA counted 7. | Wrote `16_Exports/README_Exports.md` with the verified file list: **6 valid 1600 x 1000 RGB PNGs** (01_Transmission_Assembled_Iso, 02_Transmission_Internal_Iso, 03_Transmission_Internal_Iso2, State_1st_Internal, State_4th_Internal, State_Reverse_Internal), sizes and SHA-256 hashes; also manifests STEP (47,641,761 B), S5M_Drawing_Package.pdf (19 pages, 3,182,389 B) and Deliverable_Manifest.json with hashes/notes. Stated explicitly that no 7th/8th screenshot exists. | **CLOSED as documentation** (screenshot count remains 6 on disk; no new screenshot was fabricated) |
| **Exports documentation** (no QA ID; requested manifest) | No manifest/readme in `16_Exports/` describing the exports, hashes and screenshots. | Added `16_Exports/README_Exports.md`; verified all six PNGs decode with Pillow, drawing package has 19 A3 pages, STEP header is ISO-10303-21 and hashes match QA_Report.md §1. Noted that `Deliverable_Manifest.json` was generated before BOM closure, so its `BOM.csv` size/hash is historical, and that its `drawings: []` and `drawings_summary` should be read with QA D-06. | **CLOSED** |

## 2. Files written or updated during closure

| File | Change |
|---|---|
| `00_Design_Basis/BOM.csv` | Updated: added `Placed_In`, `Main_Qty`; corrected `Subassembly` and allocation text for 301, 302, 303, 308, 309, 310 and hardware rows 409, 410, 412, 413, 414, 418, 419; all 70 rows `Status = BUILT`; `Qty` left at design values (198 component pieces). |
| `00_Design_Basis/BOM.md` | Regenerated from the updated CSV via `tmt_bom.py --md` (BUILT/VERIFIED header, new columns, corrected notes). |
| `00_Design_Basis/BOM_Reconciliation.md` | New: full BOM / main / module reconciliation. |
| `14_Automation/Build_Scripts/tmt_bom.py` | Header/notes text updated to BUILT/VERIFIED; Markdown output displays `Main_Qty` and `Placed_In`; wording of missing-file report cleaned. No change to file-presence logic. |
| `README.md` | Added deliverables map / documentation links and BOM reconciliation note; fixed stale status/directory wording. |
| `16_Exports/README_Exports.md` | New: exports and screenshot manifest with sizes, hashes and caveats. |
| `15_Validation_Reports/Documentation_Closure_Note.md` | New: this note. |

## 3. Items NOT closed by this documentation note (remain open in QA_Report.md)

- **D-03** Neutral PASS run traceability (simulation log) - unchanged.
- **D-06** 8/19 drawing `.dims.json` manifests with no dimensions; D-05 `SIDE_H` mismatch - unchanged.
- **D-07** Drawings are overall-envelope layouts, not production-ready - unchanged.
- **D-08** `Motion_Report.md` references `Select_Gear.txt` while the file is `Select_Gear.iLogic` - report not edited in this closure.
- **A-05** Inventor Stress Analysis FEA not run; **A-06/A-08/A-09/A-10/A-12/A-16** blocking stress/design findings at 525 N.m - unchanged. The design verdict remains **CONDITIONAL - NOT READY FOR RELEASE**; this closure only fixes documentation accuracy and traceability.
- **D-04 CAD content**: 138 piece-instances still not in the main IAM and 28 pieces still not placed in any assembly; now documented in `BOM_Reconciliation.md` and `README.md`.
- **Fastener_Stack_Check.md**: was not present on disk at closure time; the hardware allocation in `BOM_Reconciliation.md` is derived from `tmt_build_subs.py`. If that report is added later, its allocation should be checked against the table in `BOM_Reconciliation.md` section 8.


## Designer identity closure (post-QA)

- Per updated project rule, **Author / Designer / Engineer = Taha Zare** was written into iProperties of all delivered Inventor documents: 59 IPT parts, 18 IAM assemblies (10 modules + main + 7 state configs), 19 IDW drawings. All 19 drawing PDFs were re-exported from the updated IDWs and the 19-page merged package rebuilt (`16_Exports/S5M_Drawing_Package.pdf`, 3.2 MB). Script: `14_Automation/Validation_Scripts/tmt_set_designer.py`; completion record `work/designer_update_state.json` (updated 59/59 ipt, 18/18 iam, 19/19 idw, 0 failed). Verified text 'Taha Zare' present in drawing title block PDF (D05).

## Post-QA closure corrections (after QA_Closure_Report.md)

The independent closure audit `15_Validation_Reports/QA_Closure_Report.md` (snapshot 19:53) verified the CAD/kinematic deliverable and listed documentation/reproducibility residues (C-01 ... C-10). This section supersedes the earlier statements in this note and records the corrections applied afterwards:

- **Fastener_Stack_Check.md** is present on disk (written 19:30, after this note's first draft) and was verified by the closure auditor (FAIL findings on the flange bolts and other joints unchanged); the line above saying it "was not present on disk at closure time" is historical. The check body was computed for the Rev A.1 28-bolt flange; CAD Rev A.2 reduced the casing flange to 24 bolts and a Rev A.2 note at the top of that report states the finding is unchanged for all 24.
- **D-08** (Select_Gear.txt vs .iLogic) is closed in `Motion_Report.md` (now cites `Select_Gear.iLogic`); the rule itself was never executed (execution remains NOT CHECKED).
- **C-01/C-02/C-03**: `BOM_Reconciliation.md` sections 4-9, `BOM.csv`/`BOM.md` row descriptions (S5M-410, S5M-413, S5M-310, S5M-162, rails), `README.md`, `Drawing_Index.md`, `DOF_Audit.md`, `Design_Specification.md`, `Assembly_and_Service_Manual.md`, `Parameter_Register.csv` were updated to the Rev A.2 counts (S5M-310 = 94 occ; module total 222; S5M-409 = 40; S5M-413 = 28; 24 flange bolts; travel 8.8 realized / 9.5 design).
- **C-04** is addressed by this section. **C-05/C-07**: `interference_postfix_summary.json` now records 70 tested rows = **68 unique (assembly, unordered pair) combinations** (2 ordered duplicates of FORK_R/REV_IDLER), all 68 PASS 0.0 mm3; the Addendum, Final Engineering Report addendum, Motion Report, README, manifest and `README_Exports.md` use 68/70 correctly. `Deliverable_Manifest.json` and `README_Exports.md` were regenerated after the final BOM edits.
- **C-06**: the post-fix Neutral evidence is `13_Simulation/neutral_test_logged.json` + `work/logs/neutral_dedicated.log` (19:08, PASS); the Neutral entry inside `kinematic_test_results.json` is the pre-closure 15:03 record (which also PASSed) and was not overwritten (raw evidence left as recorded); `Motion_Report.md` states this explicitly.
- **C-08/C-09 (reproducibility)**: `tmt_main_build.py` and `tmt_main_build_bc.py` now place `REV_WASHER_F` at X = 522.3 mm (was 420); `tmt_params.py` `SYNC_TRAVEL = 8.8`; `tmt_parts_selector.py` writes `Shift_Rail_Travel = 8.8 mm` and corrected description; stale comments/descriptions in `tmt_build_subs.py`, `tmt_parts_housing.py` corrected. The saved S5M-131/133/135 rail user parameter `Shift_Rail_Travel` was updated to 8.8 mm and the Description iProperties of S5M-131/133/135, S5M-171, S5M-172 were refreshed in Inventor (text only, geometry untouched, parts re-saved).
- **C-10**: revision labels in `RevB_Design_Closure_Report.md` and `Analysis_Closure_Summary.md` now read Rev A.2 (with a note that the working label was Rev A.1), and the flange-bolt wording there and in `Fastener_Stack_Check.md` now states 24 bolts (Rev A.2) with the finding unchanged.
- Remaining NOT CHECKED/FAIL items from `QA_Closure_Report.md` section 5 are unchanged and not claimed as closed by this note. The design release remains **NO-GO**.

## Rev A.3 CAD closure pass (after this note, 2026-12-23 late evening)

A further CAD pass (Rev A.3) closed the CAD-actionable fastener, detent and reverse-pin conformance items; details and verification evidence are in `RevA3_CAD_Closure_Report.md` and `RevA3_Analysis_Closure.md`:

- **BOM:** 71 rows now (new `S5M-420` Bolt M8x140; `S5M-411` redefined as M8x25 and file renamed `S5M-411_Bolt_M8x25.ipt`; old M8x16 file moved to `work/obsolete/`); 60 component part numbers / 202 component pieces. `S5M-409` placed 36 (24 flange + 6 front retainer + 6 rear cover); `S5M-420` placed 4; `S5M-411` placed 6; `S5M-413` placed 28. `S5M-410` is superseded (not used); `S5M-412/414/418/419` remain unplaced. `BOM.csv`, `BOM.md`, `BOM_Reconciliation.md`, `Fastener_Stack_Check.md` updated.
- **Housing/fasteners:** tapped flange bosses, front/rear retainer and cover taps, inspection-cover bosses + M8x25 bolts, lever-housing M8x140 through-bolts + gate plate clamping, long-shank plugs/breather with bosses, lower dowel holes, washer spot-faces. See `RevA3_CAD_Closure_Report.md` section 1.1.
- **Selector:** rail detent notches (6/6/5/4), balls seated in grooves, gate plate neutral cross channel + lockout bore, lever-housing rod clearance bore, narrower selector finger. See section 1.2.
- **Reverse pin/washers:** pin re-profiled to D25 X 415..522 + D20 X 522..535; D46.2 washer recess in upper cover. See section 1.3. The cantilever pin still FAILS at 525 N.m per `RevA3_Analysis_Closure.md` (front-support redesign not implemented).
- **Interference evidence:** `S5M-310` 193/193 pairs PASS 0.0 mm3, `S5M-308` 80/80 PASS 0.0 mm3, main-state pin/washer 36/36 PASS 0.0 mm3 (`13_Simulation/interference_revA3_results.json`, `interference_revA3_main_results.json`).
- **Drawings/iProps:** D03, D04, D17, D18, D19 regenerated (D01 not regenerated in Rev A.3); designer iProperties re-applied to all 60 IPT, 18 IAM, 19 IDW; all 19 PDFs re-exported and merged package rebuilt (3.27 MB, 19 A3 pages); live read-back in `work/iproperty_readback.json`.
- **Still open:** design release NO-GO at 525 N.m; reverse pin cantilever FAIL; reverse train no package-feasible PASS on existing axes; FEA and Dynamic Simulation not run; snap rings 418/419 and output flange bolts 412/414 not placed; drawings not production-ready (8/19 sheets without auto dims, no section/detail/balloon); iLogic native rule execution not tested; whole-assembly single-call interference and exhaustive all-pairs matrix not checked.

## Rev A.4 functional selector pass (2026-12-24)

See `RevA4_Selector_Functional_Report.md`. Summary: S5M-139/140/141/142/146/172/175/131/133/135/137/132 rebuilt for a functional H-pattern selector; main IAM and 7 State IAMs lockout constraints updated in place; kinematic 7/7 PASS and state config 7/7 PASS re-run; S5M-310 193/193 and S5M-308 80/80 targeted interference re-tested PASS; selector rig 840 checks with 0 unintended failures; reverse direct drive not feasible (relay input 12.2 mm modelled in gate, relay lever not modelled); drawings D04/D16/D17/D18/D01/D02 not regenerated for Rev A.4 yet.
