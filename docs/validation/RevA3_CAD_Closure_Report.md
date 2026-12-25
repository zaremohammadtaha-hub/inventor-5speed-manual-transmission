# Rev A.3 CAD Closure Report - Fastener, Detent & Reverse-Pin Conformance Pass

Date: 2026-12-23 (late-evening Rev A.3 pass)  
Project: `<WORKSPACE>\5Speed_Manual_Transmission`  
Scope: close the CAD-actionable findings that remained open after `QA_Closure_Report.md` (fastener stack failures F-01..F-05, F-07..F-11; plain rails without detent notches; selector/lever/gate interferences; reverse pin / thrust washer overlaps with the Rev A.2 upper-cover pad; bolt grade / material description mismatches). Analysis deliverables from the parallel Rev A.3 closure study: `RevA3_Analysis_Closure.md`.

## 1. Changes made (CAD Rev A.2 -> Rev A.3)

### 1.1 Fastener joints (all in `S5M-310` / housing parts; bolts modelled class 8.8)

| Joint | Pre-A.3 finding | Rev A.3 change | Engagement (as built) | Verdict |
|---|---|---|---|---|
| Casing flange (24x S5M-409 M8x30 + 24x S5M-413 washer) | clearance holes in both halves, no nuts/taps -> 0 clamp | lower casing `S5M-171`: 24 cast bosses D16 under flange (Z -20..-11.5) + nominal tapped holes D8.05; upper cover `S5M-172`: 24x D16.4 washer spot-faces (Z 12..13.8) clearing wall corners; rear-root flange row at y=-80 moved to y=-150 (clear of idler support pad); gasket `S5M-176` 24x D9 clearance holes | 16.4 mm = 2.05 d in AlSi10Mg | **PASS** (threads modelled as nominal D8.05 cylinders; thread-strip SF 1.76 class 8.8 per `RevA3_Analysis_Closure.md`) |
| Front bearing retainer (6x M8x30) | no holes/taps in housing front wall | lower casing 3 taps (210/270/330 deg) + upper cover 3 taps (30/90/150 deg), R55 PCD, D8.05 x 19 mm | 18 mm = 2.25 d | **PASS** |
| Rear bearing cover (6x M8x30) | cover holes 30 deg out of phase with housing taps | `S5M-174` holes re-cut at 30+60i; plate narrowed Y +/-60 (clears level boss); upper/lower rear wall taps 3+3 at 30+60i R58, D8.05 | 18 mm = 2.25 d | **PASS** |
| Inspection cover (6x S5M-411, redefined M8x25) | D9 clearance holes, 10 mm wall, 16 mm bolt flush -> 0 thread | `S5M-411` redefined M8x25 (`S5M-411_Bolt_M8x25.ipt`); upper cover 6 lower bosses D16 (Z 108..118.5) + D8.05 holes through wall+boss; cover `S5M-175` enlarged to 142x112x6 (X 14..156, Y -121..-9) giving full borders; middle top rib shortened to start X=166 | 19 mm = 2.4 d | **PASS** |
| Lever housing (4x new S5M-420 M8x140 + 4x washer) | M8x30 ended 82 mm short; tower floated 2 mm above cover; washers inside heads | `S5M-140` tower Z 128..242 seated on cover, 4x D9 through-holes full height, D30 lower-rod clearance bore; upper cover 4 bosses D16 + D8.05 holes; `S5M-141` gate plate 4x D9 holes aligned with tower bolts and clamped by the same bolts; 4x `S5M-420` M8x140 + 4x washers on gate top (Z 248) | 18.4 mm = 2.3 d | **PASS** |
| Drain plug (S5M-415) | 12 mm = 0.67 d | plug shank 14 -> 30 mm (overall 38); lower casing D30 inner boss (Z -103..-82), hole to Z -81; plug at Z -124 | 30 mm = 1.67 d | **PASS** |
| Level plug (S5M-415) | floated 16 mm off wall, 0 engagement | lower casing D30 outer boss (X 522..534.5), hole X 502..535.5; plug origin X=542.5 | 30 mm = 1.67 d | **PASS** |
| Fill plug (S5M-415) | shank pointed upward, 0 engagement | plug rotated 180 deg at (150, 65, 136); upper cover D26 inner boss (Z 98..118.5) + hole Z 98..132; moved to y=65 to clear top rib and rail | 30 mm = 1.67 d | **PASS** |
| Breather (S5M-416) | shank above cover, 0 engagement | breather shank 7 -> 18 mm (overall 29); upper cover D22 boss (Z 128..136) + hole Z 117.5..137; placed at Z=118 | 18 mm = 1.5 d | **PASS** |
| Dowel pins (4x S5M-417 8x24) | protruded 4 mm, no lower holes | lower casing 4x D8.05 holes, gasket 4x D8.05 holes; dowels placed Z -12..12 (flush both faces) | full 24 mm through both flanges | **PASS** |
| Output flange bolts S5M-412/414, snap rings S5M-418/419 | not placed | not changed in Rev A.3 (S5M-412/414 belong to the external driveline companion-flange interface; snap rings require shaft-groove rebuilds) | - | **NOT PLACED (open)** |
| S5M-410 M8x40 | design BOM part not placed | superseded by the tapped-boss flange joint; retained as IPT / design-BOM spare (BOM note updated) | - | **NOT USED (superseded)** |

New hardware part added: `S5M-420_Bolt_M8x140.ipt` (ISO 4762 class 8.8, head D13x8, shank 140, b=28). `S5M-411` renamed/redefined to `S5M-411_Bolt_M8x25.ipt` (old M8x16 moved to `work/obsolete`). BOM is now 71 rows / 60 component part numbers / 202 component pieces (see `BOM.csv`, `BOM.md`).

### 1.2 Rails, detents, gate plate, lever housing, selector finger

- `S5M-131/133/135/137` rails: R4 x 1.2 deep transverse detent notches cut on top of the rail at the detent-ball positions: 6 notches each for 1/2 and 3/4 rails (X = 161.2, 170, 178.8 and 341.2, 350, 358.8); 5 notches for the 5th rail (X = 161.2, 170, 178.8 and 321.2, 330; 5th rail detent balls moved to X=170 and 330 because the fork boss occupies X 339..367); 4 notches for reverse rail (X = 170, 350 neutral and 219, 399 reverse, rail travel -49).
- `S5M-143` detent balls are now placed lying along the notch axis inside the R4 groove at the notch axis height (Z=108.8), springs at Z=112.8.
- `S5M-141` gate plate: neutral cross channel (X 252..268 across Y -53..53) added to connect the four gates; D12.4 lockout-plunger bore added at X=254, Z=245.5 into the reverse gate; mounting holes aligned to tower bolts.
- `S5M-140` lever housing: seated on cover (Z 128..242), through holes, D30 lower-rod clearance bore through tower floor.
- `S5M-142` selector finger narrowed to 20 x 13 x 16 (Y +/-6.5) for 0.5 mm clearance to adjacent rail shift lugs.

### 1.3 Reverse idler pin and thrust washers (conformance with the Rev A.2 upper-cover pad)

- `S5M-122` pin re-profiled: D25 ground body X 415..522 (107 mm) + D20 retained shank X 522..535 in the upper-cover rear pad/boss; the old front stub X 408..415 (which protruded toward the countershaft 5th gear root) was removed.
- `S5M-172` upper cover: D46.2 washer recess X 520.9..525.8 cut into the rear support pad/boss to seat the two S5M-123 thrust washers (OD45 at X 522.3..523.8 and 524.0..525.5).
- Note: the Rev A.3 analysis (`RevA3_Analysis_Closure.md`) was computed at snapshot 21:09, before the CAD conformance edits above (21:12-21:25); its section 1.5 flags P-1 (pin D25 inside D20.2 bore), P-2 (front stub vs CS 5th gear), P-3 (washers embedded in D40 boss) and P-4 (0.8 mm web behind D74 pocket) were all removed in CAD and re-tested to 0.0 mm3 (`interference_revA3_main_results.json`: REV_PIN / REV_WASHER_F/R / REV_IDLER vs UPPER_COVER, LOWER_CASING, COUNTERSHAFT, REV_OUT_GEAR, FORK_R, each other). P-5 (no dedicated axial retention feature for the pin - shoulder/press fit assumed only) remains open.
- Note: the reverse idler pin remains a **cantilever** from the upper-cover rear pad. The analysis shows this as-built support **FAILS** at 525 N.m (sigma_eq 802 MPa vs 500 MPa allowable, SF 0.63; tip deflection 0.513 mm vs 0.10 mm; as-built torque ceiling ~102 N.m; values computed on the same cantilever root X=522 and D25 section, unchanged by removing the useless front stub). The recommended front-support fix (reverse stage +6.5 mm, 5th gear b 34 -> 30, 8 mm support rib in upper cover at X 411.5..419.5, idler travel 49 -> 42.5 mm) is **not implemented**; see section 4.

## 2. Verification evidence (native Inventor, 2026-12-23 evening)

| Check | Result | Evidence |
|---|---|---|
| Housing/fastener module `S5M-310` targeted interference | **193 / 193 pairs PASS, 0.0000 mm3** (94 occurrences; batch re-run 22:14:11-22:14:24 on the final upper cover and final S5M-310 rebuild, after QA flag A3-01) | `13_Simulation/interference_revA3_results.json` batch 310; pairs: 24 flange bolts x lower/upper/gasket, 24 washers x upper, 4 bolt-washer pairs, 18 front retainer bolt pairs, 18 rear cover bolt pairs, 12 inspection bolt pairs, 4x5 lever/dowel pairs, plug/breather/rail-plug pairs, cover/housing pairs |
| Selector module `S5M-308` targeted interference | **80 / 80 pairs PASS, 0.0000 mm3** (36 occurrences) | batch 308 of the same file: detent ball x rail/fork/spring, spring x rail, interlock pin x rails, finger x rails/housing/gate, gate x housing, lever x gate/housing, lockout plunger x gate, fork pairs |
| Main-state reverse pin/washer checks (Neutral + Reverse) | **36 / 36 pairs PASS, 0.0000 mm3** | `13_Simulation/interference_revA3_main_results.json`: REV_PIN, REV_WASHER_F/R, REV_IDLER, FORK_R against UPPER_COVER, LOWER_CASING, COUNTERSHAFT, REV_OUT_GEAR, REV_PIN, each other |
| First-pass failures found and fixed during this pass (raw JSON holds the final PASS records; the initial failure volumes are recorded in this report only) | 28 fails in `S5M-310` (24 washers clipping cover walls/corners 2.99 mm3, flange bolt 22 in idler pad 498 mm3, level plug 89 mm3, fill plug 216 mm3, breather 50 mm3) + 13 fails in `S5M-308` (balls 21.95 mm3 each, finger 80 mm3 x2, lever x gate/housing, lockout plunger 1064 mm3) + 2 main-state fails (REV_PIN x UPPER_COVER 102.24 mm3) | after fixes all re-tested to 0.0 mm3 (above) |
| `S5M-310` / `S5M-308` occurrence counts | 94 / 36 (unchanged) | rebuilt 21:10-21:25 |
| Kinematic states after Rev A.3 part rebuilds | main master constraints untouched (60 occ / 167 constraints); part geometry changes are local material additions/removals away from joint axes; **states NOT re-driven in this pass** (previous Rev A.2 re-run PASS; saved configurations still reference the same part files) | NOT CHECKED in Rev A.3 pass / see open items |
| Fastener stack numbers | see table 1.1; thread-strip SF 1.76 (24 M8 class 8.8 in 16.4 mm Al bosses), torques 28.1 N.m (M8) per `RevA3_Analysis_Closure.md` | hand calc |
| iProperty live read-back (Author/Designer/Engineer) | **97 / 97 docs OK (60 IPT, 18 IAM, 19 IDW)**, Author = Designer = Engineer = 'Taha Zare', 0 bad | `work/iproperty_readback.json` (timestamp 2026-12-23 21:51:02; COM read-back opening each document) |

## 3. Documentation / identity updates

- BOM (`00_Design_Basis/BOM.csv`, `BOM.md`, `BOM_Reconciliation.md`): 71 rows (adds S5M-420), S5M-411 file/description -> M8x25, S5M-409 -> 36 placed, S5M-410 -> superseded, plug/breather/rail description updates, class 8.8 material wording.
- Designer identity: `Author/Designer/Engineer = Taha Zare` re-applied to all delivered IPT/IAM/IDW after the rebuilds (`tmt_set_designer.py`), PDFs re-exported and merged package rebuilt; read-back evidence in `work/iproperty_readback.json`.
- Drawings regenerated for changed parts: `S5M-D17` selector rails, `S5M-D18` gear selector assembly, `S5M-D19` bearing support details (21:32-21:46); `S5M-D03` lower casing, `S5M-D04` upper cover, `S5M-D02` exploded layout and `S5M-D01` transmission assembly regenerated 22:16-22:22 with updated notes (D01: '71-item BOM' and class 8.8 torque text 28/56 N.m; D03/D04: Rev A.3 casing/cover descriptions). D05-D16 unchanged in Rev A.3. All 19 IDW/PDF carry 'Taha Zare' (19/19 merged pages), all 19 PDFs re-exported 22:24-22:26, merged package 19 A3 pages 3.26 MB; IDW iProperty live re-check 19/19 at 22:26 (`work/iproperty_readback.json`). All 19 PDFs were re-exported after designer iProperties update and the 19-page merged package rebuilt (3.27 MB, A3, 'Taha Zare' on all 19 pages).

## 4. Still open after Rev A.3 (honest register)

| Item | Status | Detail |
|---|---|---|
| Design release at 525 N.m | **NO-GO** | Rev A geometry unchanged for gears/shafts; 1st & reverse strength FAIL; output/CS deflection FAIL; Rev B proposal not implemented |
| Reverse idler pin cantilever support | **FAIL (analysis)** | SF 0.63, deflection 0.513 mm at 525 N.m; front-support redesign recommended in `RevA3_Analysis_Closure.md` (stage +6.5 mm, rib in upper cover) not implemented; as-built ceiling ~102 N.m |
| Reverse train capacity at 525 N.m | **FAIL / NO package-feasible PASS** | 15,192 evaluations: 0 pass on existing axes; best package-feasible single-idler ~168-210 N.m; twin-rim constant-mesh idler at a=126.637 is the recommended architectural route (needs rear extension / new housing) |
| Whole-assembly single-call interference (60 occ) and exhaustive all-pairs matrix | **NOT CHECKED** | Targeted pairs passing at 0.0000 mm3: Rev A.2 main states 68 unique pairs (70 rows; `interference_postfix_summary.json`) + Rev A.3 `S5M-310` 193 pairs + `S5M-308` 80 pairs + main-state pin/washer 36 pairs: **379 test rows; distinct (assembly, unordered pair) union = 362 tests** (Rev A.2 68 unique + Rev A.3 193 + 80 + 36 minus 15 main-state pairs already tested in Rev A.2; the 70 Rev A.2 rows include 2 ordered duplicates), all PASS 0.0 mm3; whole-assembly single-call and exhaustive all-pairs matrix still not run; other modules' hardware not exhaustively tested |
| Inventor FEA (Stress Analysis) | **NOT RUN / BLOCKED** | Study shell only; no solver result |
| Dynamic Simulation (force-based) | **NOT RUN** | Kinematic constraints + Angle drive only |
| Physical interlock / lockout / lever motion | **NOT TESTED** | Gate cross-channel & lockout bore modelled, static positions only |
| Snap rings S5M-418/419, output flange bolts S5M-412/414 | **NOT PLACED** | Shaft grooves / companion-flange redesign not implemented |
| S5M-410 M8x40 | **SUPERSEDED / not used** | BOM design spare; flange uses 24x M8x30 in tapped bosses |
| Drawings production-readiness | **FAIL** | 8/19 sheets still have no auto dims; no section/detail/balloon views; changed sheets regenerated |
| iLogic rule native execution | **NOT CHECKED** (semantic replication PASS) | `13_Simulation/ilogic_semantic_test.json`: same constraint/parameter operations as `Select_Gear.iLogic` executed via Python COM on the native master for states 0..6 -> 7/7 PASS, no missing params, 0 unhealthy; native iLogic engine execution not performed |
| Materials / fatigue / thermal / housing FEA | **ASSUMED / NOT CHECKED** | allowables assumed; see `RevA3_Analysis_Closure.md` section 3 |

## 5. Post-QA corrections (after QA_RevA3_Report.md)

The independent Rev A.3 audit (`QA_RevA3_Report.md`, verdict: Rev A.3 CAD closure PASS WITH CONDITIONS; design release NO-GO; 63 checks) raised the following findings, which were corrected after its snapshot:

| QA ID | Finding | Correction |
|---|---|---|
| A3-01 | S5M-310 193-pair batch (21:09-21:10) predated the final upper-cover edit (21:20-21:23) and S5M-310 rebuild (21:24) | batch 310 **re-run 22:14:11-22:14:24 on the final files: 193/193 PASS 0.0 mm3** (`interference_revA3_results.json` meta `last_run_310 = 2026-12-23 22:14:24`) |
| A3-02 | "379 rows = 377 unique tests" over-counted (15 main-state pairs repeat Rev A.2 pairs) | corrected to **379 test rows; 362 distinct (assembly, unordered pair) tests** (68 + 193 + 80 + 36 - 15) in README, RevA3 report, Final report addendum, manifest, README_Exports |
| A3-03 | `RevA3_Analysis_Closure.md` snapshot (21:09) predates final pin/washer/BOM fixes | post-snapshot reconciliation note added at the top of that report (pin D25 415..522 + D20 522..535, washer recess, P-1..P-4 fixed, BOM class 8.8 corrected; pin stress/deflection numbers unchanged) |
| A3-04/A3-05 | D01/D02 notes stale ("70-item BOM", "Grade 10.9"); D03/D04 notes said Rev A.2 | `tmt_drawings.py` note texts updated; **D02 and D01 regenerated** (22:17/22:21) and **D03/D04 regenerated again** (22:16) with Rev A.3 notes; PDFs re-exported and merged package rebuilt (3.26 MB, 19 pages, Taha Zare 19/19) |
| A3-06 | `hardware_manifest.json` stale (19 parts, no S5M-420) | `revA3_note` added to `work/hardware/hardware_manifest.json` and Rev A.3 section appended to `work/hardware/hardware_notes.md` with build stats for S5M-411/415/416/420; **full 20-part verify manifest re-run NOT done** (remains a minor open item) |
| A3-07/A3-08 | BOM rows S5M-175 ("6x M8x16"), S5M-308/309 hardware text stale | BOM.csv descriptions corrected (S5M-175: 6x M8x25 into tapped bosses; S5M-308/309: no bolts/washers inside, lever bolts are in S5M-310); BOM.md regenerated, `--strict` 71/71 exit 0 |
| A3-09 | Manifest entries / README_Exports stale after later edits | manifest and README_Exports regenerated at the end of the pass |

Remaining limits from `QA_RevA3_Report.md`: no live CAD re-measure by QA (all CAD verified from scripts/JSON/PDF); kinematic states not re-driven after the local Rev A.3 material changes; whole-assembly single-call interference, exhaustive all-pairs matrix, FEA, Dynamic Simulation, iLogic native execution, physical interlock motion and hardware-manifest full re-verify remain NOT CHECKED; design release remains NO-GO.

*End of Rev A.3 CAD closure report.*
