# S5M 5-Speed Manual Transmission - Bill of Materials

Status: **BUILT / VERIFIED - 71/71 CAD files present on disk** (generated from `BOM.csv` by `tmt_bom.py --md` on 2026-12-23)

Part numbers: `1xx` manufactured parts, `2xx` weldments (none in this design), `3xx` subassemblies, `4xx` purchased standard parts / hardware.

## Summary

| Category | Part numbers | Total qty | CAD files present | CAD files missing |
|---|---:|---:|---:|---:|
| 01_Input_Shaft | 1 | 1 | 1 | 0 |
| 02_Countershaft | 1 | 1 | 1 | 0 |
| 03_Output_Shaft | 1 | 1 | 1 | 0 |
| 04_Gear_Sets | 5 | 5 | 5 | 0 |
| 05_Synchronizers | 5 | 27 | 5 | 0 |
| 06_Reverse_Mechanism | 3 | 4 | 3 | 0 |
| 07_Shift_Selector | 16 | 32 | 16 | 0 |
| 08_Bearings_And_Fasteners | 20 | 116 | 20 | 0 |
| 09_Housing | 8 | 15 | 8 | 0 |
| 10_Subassemblies | 10 | 10 | 10 | 0 |
| 11_Main_Assembly | 1 | 1 | 1 | 0 |
| **Component parts (01-09)** | **60** | **202** | | |
| **Assemblies (10-11)** | **11** | **11** | | |
| **All BOM rows** | **71** | **213** | **71** | **0** |

## 01_Input_Shaft

| Item | PartNo | FileName | Description | Qty | Main_Qty | Material_Spec | Subassembly | Placed_In | Status |
|---:|---|---|---|---:|---:|---|---|---|---|
| 1 | S5M-101 | `S5M-101_Input_Shaft.ipt` | Input shaft with integral z26 helical gear (RH, mn 3.5, beta 20 deg, b 40) and 4th-gear dog ring; front seal/bearing journals dia 35, rear pilot bore dia 26 | 1 | 1 | 42CrMo4 quenched and tempered | S5M-301 | Main x1; S5M-301 x1 | BUILT |

## 02_Countershaft

| Item | PartNo | FileName | Description | Qty | Main_Qty | Material_Spec | Subassembly | Placed_In | Status |
|---:|---|---|---|---:|---:|---|---|---|---|
| 2 | S5M-102 | `S5M-102_Countershaft_Cluster.ipt` | Countershaft gear cluster with 6 integral gears: z42 input-driven (LH), z37 3rd, z30 2nd, z21 1st, z45 5th, z20 reverse pinion (spur); journals dia 35 front and rear | 1 | 1 | 42CrMo4 quenched and tempered | S5M-302 | Main x1; S5M-302 x1 | BUILT |

## 03_Output_Shaft

| Item | PartNo | FileName | Description | Qty | Main_Qty | Material_Spec | Subassembly | Placed_In | Status |
|---:|---|---|---|---:|---:|---|---|---|---|
| 3 | S5M-103 | `S5M-103_Output_Shaft.ipt` | Output shaft: nose dia 20 (pilot in needle cage), free-gear seat dia 40, rear seal journal dia 38, rear end dia 40 for bearing 30208; 519 mm long (stations 66 to 585 mm) | 1 | 1 | 42CrMo4 quenched and tempered | S5M-303 | Main x1; S5M-303 x1 | BUILT |

## 04_Gear_Sets

| Item | PartNo | FileName | Description | Qty | Main_Qty | Material_Spec | Subassembly | Placed_In | Status |
|---:|---|---|---|---:|---:|---|---|---|---|
| 4 | S5M-111 | `S5M-111_Gear_3rd_Output.ipt` | 3rd gear free on output shaft, z31 helical (RH, mn 3.5, beta 20 deg, b 36), dia 48 bore, 24-tooth dog ring + cone collar | 1 | 1 | 18CrNiMo7-6 case-carburized | S5M-303 | Main x1; S5M-303 x1 | BUILT |
| 5 | S5M-112 | `S5M-112_Gear_2nd_Output.ipt` | 2nd gear free on output shaft, z38 helical (RH, mn 3.5, beta 20 deg, b 40), dia 48 bore, 24-tooth dog ring + cone collar | 1 | 1 | 18CrNiMo7-6 case-carburized | S5M-303 | Main x1; S5M-303 x1 | BUILT |
| 6 | S5M-113 | `S5M-113_Gear_1st_Output.ipt` | 1st gear free on output shaft, z47 helical (RH, mn 3.5, beta 20 deg, b 45), dia 48 bore, 24-tooth dog ring + cone collar | 1 | 1 | 18CrNiMo7-6 case-carburized | S5M-303 | Main x1; S5M-303 x1 | BUILT |
| 7 | S5M-114 | `S5M-114_Gear_5th_Output.ipt` | 5th gear free on output shaft, z23 helical (RH, mn 3.5, beta 20 deg, b 34), dia 48 bore, 24-tooth dog ring + cone collar | 1 | 1 | 18CrNiMo7-6 case-carburized | S5M-303 | Main x1; S5M-303 x1 | BUILT |
| 8 | S5M-115 | `S5M-115_Gear_Reverse_Output.ipt` | Reverse driven gear z45 spur (m 3.5, alpha 25 deg, b 40) on output shaft, mates via reverse idler z18 | 1 | 1 | 18CrNiMo7-6 case-carburized | S5M-303 | Main x1; S5M-303 x1 | BUILT |

## 05_Synchronizers

| Item | PartNo | FileName | Description | Qty | Main_Qty | Material_Spec | Subassembly | Placed_In | Status |
|---:|---|---|---|---:|---:|---|---|---|---|
| 9 | S5M-161 | `S5M-161_Sync_Hub.ipt` | Synchronizer hub, 24-tooth dog hub, 8 internal spline lugs, half-width 11 mm; common design for 1/2, 3/4 and 5th synchronizers | 3 | 3 | 16MnCr5 case-carburized | S5M-303 (3); S5M-304; S5M-305; S5M-306 | Main x3; S5M-303 x3; S5M-304 x1; S5M-305 x1; S5M-306 x1 | BUILT |
| 10 | S5M-162 | `S5M-162_Sync_Sleeve.ipt` | Synchronizer sleeve, 24 internal lugs (lug width 5.1), OD 92, fork groove dia 84 x 8 wide, width 32, travel 8.8 mm realized in CAD Rev A.2/A.3 (design 9.5 mm; 0.2 mm face clearance) | 3 | 3 | 16MnCr5 case-carburized | S5M-303 (3); S5M-304; S5M-305; S5M-306 | Main x3; S5M-303 x3; S5M-304 x1; S5M-305 x1; S5M-306 x1 | BUILT |
| 11 | S5M-163 | `S5M-163_Blocking_Ring.ipt` | Blocking (baulk) ring, brass cone ring, cone mean dia 62, cone angle 7 deg, width 4; 2 per synchronizer | 6 | 6 | CuSn6 / special brass | S5M-303 (6); S5M-304 (2); S5M-305 (2); S5M-306 (2) | Main x6; S5M-303 x6; S5M-304 x2; S5M-305 x2; S5M-306 x2 | BUILT |
| 12 | S5M-164 | `S5M-164_Sync_Strut.ipt` | Synchronizer strut (dog key), 3 per synchronizer | 9 | 0 | 16MnCr5 case-carburized | S5M-303 (9); S5M-304 (3); S5M-305 (3); S5M-306 (3) | Main x0; S5M-303 x9; S5M-304 x3; S5M-305 x3; S5M-306 x3 | BUILT |
| 13 | S5M-165 | `S5M-165_Sync_Spring.ipt` | Synchronizer strut retention spring, simplified wire ring, 2 per synchronizer | 6 | 0 | Spring steel wire 1.4310 | S5M-303 (6); S5M-304 (2); S5M-305 (2); S5M-306 (2) | Main x0; S5M-303 x6; S5M-304 x2; S5M-305 x2; S5M-306 x2 | BUILT |

## 06_Reverse_Mechanism

| Item | PartNo | FileName | Description | Qty | Main_Qty | Material_Spec | Subassembly | Placed_In | Status |
|---:|---|---|---|---:|---:|---|---|---|---|
| 14 | S5M-121 | `S5M-121_Reverse_Idler.ipt` | Reverse idler gear z18 spur (m 3.5, alpha 25 deg, b 40), bore dia 33 for needle cage K25x33x20; slides 49 mm on fixed pin to engage | 1 | 1 | 18CrNiMo7-6 case-carburized | S5M-307 | Main x1; S5M-307 x1 | BUILT |
| 15 | S5M-122 | `S5M-122_Reverse_Idler_Shaft.ipt` | Reverse idler shaft, fixed pin dia 25, straddle mounted in casing bosses | 1 | 1 | 42CrMo4 quenched and tempered | S5M-307 | Main x1; S5M-307 x1 | BUILT |
| 16 | S5M-123 | `S5M-123_Idler_Thrust_Washer.ipt` | Reverse idler thrust washer, bore dia 25, one each side of idler | 2 | 2 | CuSn8 bronze | S5M-307 (2) | Main x2; S5M-307 x2 | BUILT |

## 07_Shift_Selector

| Item | PartNo | FileName | Description | Qty | Main_Qty | Material_Spec | Subassembly | Placed_In | Status |
|---:|---|---|---|---:|---:|---|---|---|---|
| 17 | S5M-131 | `S5M-131_Rail_1_2.ipt` | Shift rail 1/2, dia 12, gate position y = -45, travel 8.8 mm realized in CAD Rev A.3 (design 9.5 mm), 6 detent notches R4x1.2 at X = 161.2/170/178.8 and 341.2/350/358.8 | 1 | 1 | 42CrMo4 | S5M-308 | Main x1; S5M-308 x1 | BUILT |
| 18 | S5M-132 | `S5M-132_Fork_1_2.ipt` | Shift fork 1/2, engages 1/2 synchronizer sleeve groove (dia 84 x 8) | 1 | 1 | 42CrMo4 | S5M-308 | Main x1; S5M-308 x1 | BUILT |
| 19 | S5M-133 | `S5M-133_Rail_3_4.ipt` | Shift rail 3/4, dia 12, gate position y = -15, travel 8.8 mm realized in CAD Rev A.3 (design 9.5 mm), 6 detent notches R4x1.2 at X = 161.2/170/178.8 and 341.2/350/358.8 | 1 | 1 | 42CrMo4 | S5M-308 | Main x1; S5M-308 x1 | BUILT |
| 20 | S5M-134 | `S5M-134_Fork_3_4.ipt` | Shift fork 3/4, engages 3/4 synchronizer sleeve groove (dia 84 x 8) | 1 | 1 | 42CrMo4 | S5M-308 | Main x1; S5M-308 x1 | BUILT |
| 21 | S5M-135 | `S5M-135_Rail_5.ipt` | Shift rail 5th, dia 12, gate position y = +15, travel 8.8 mm realized in CAD Rev A.3 (design 9.5 mm), 5 detent notches R4x1.2 at X = 161.2/170/178.8 and 321.2/330 (detent balls at X=170 and 330) | 1 | 1 | 42CrMo4 | S5M-308 | Main x1; S5M-308 x1 | BUILT |
| 22 | S5M-136 | `S5M-136_Fork_5.ipt` | Shift fork 5th, engages 5th synchronizer sleeve groove (dia 84 x 8) | 1 | 1 | 42CrMo4 | S5M-308 | Main x1; S5M-308 x1 | BUILT |
| 23 | S5M-137 | `S5M-137_Rail_Reverse.ipt` | Shift rail reverse, dia 12, gate position y = +45, travel -49 mm, 4 detent notches R4x1.2 at X = 170/350 (neutral) and 219/399 (reverse; rail moved -49) | 1 | 1 | 42CrMo4 | S5M-308 | Main x1; S5M-308 x1 | BUILT |
| 24 | S5M-138 | `S5M-138_Fork_Reverse.ipt` | Reverse shift fork, engages reverse idler groove, travel 49 mm | 1 | 1 | 42CrMo4 | S5M-308 | Main x1; S5M-308 x1 | BUILT |
| 25 | S5M-139 | `S5M-139_Shift_Lever.ipt` | Gear shift lever (operating lever, H-pattern) | 1 | 1 | 42CrMo4 | S5M-308 | Main x1; S5M-308 x1 | BUILT |
| 26 | S5M-140 | `S5M-140_Shift_Lever_Housing.ipt` | Shift lever housing (turret), seated on upper cover Z 128..242, clamped by 4x M8x140 S5M-420 through gate plate into tapped cover bosses (Rev A.3) | 1 | 1 | AlSi10Mg | S5M-308; S5M-310 | Main x1; S5M-308 x1; S5M-310 x1 | BUILT |
| 27 | S5M-141 | `S5M-141_Gate_Plate.ipt` | Shift gate plate, H-pattern 4 gates left to right: 1/2, 3/4, 5th, Reverse; 4x D9 mounting holes aligned with tower bolts (Rev A.3) | 1 | 1 | 42CrMo4 quenched and tempered | S5M-308; S5M-310 | Main x1; S5M-308 x1; S5M-310 x1 | BUILT |
| 28 | S5M-142 | `S5M-142_Selector_Finger.ipt` | Selector finger / striker, selects gate and drives the engaged rail | 1 | 1 | 42CrMo4 | S5M-308 | Main x1; S5M-308 x1 | BUILT |
| 29 | S5M-143 | `S5M-143_Detent_Ball.ipt` | Detent ball dia 8; 2 per rail (neutral and engaged detents) | 8 | 0 | 100Cr6 bearing steel, hardened | S5M-308 (8) | Main x0; S5M-308 x8 | BUILT |
| 30 | S5M-144 | `S5M-144_Detent_Spring.ipt` | Detent compression spring, simplified coil, 2 per rail | 8 | 0 | Spring steel wire 1.4310 | S5M-308 (8) | Main x0; S5M-308 x8 | BUILT |
| 31 | S5M-145 | `S5M-145_Interlock_Pin.ipt` | Interlock pin between adjacent rails (only one rail can move at a time) | 3 | 0 | 42CrMo4 | S5M-308 (3) | Main x0; S5M-308 x3 | BUILT |
| 32 | S5M-146 | `S5M-146_Reverse_Lockout_Plunger.ipt` | Reverse lockout plunger, spring-loaded, must be lifted before the gate to Reverse can be selected | 1 | 1 | 42CrMo4 | S5M-308 | Main x1; S5M-308 x1 | BUILT |

## 08_Bearings_And_Fasteners

| Item | PartNo | FileName | Description | Qty | Main_Qty | Material_Spec | Subassembly | Placed_In | Status |
|---:|---|---|---|---:|---:|---|---|---|---|
| 33 | S5M-401 | `S5M-401_Bearing_7207.ipt` | Angular contact ball bearing 7207-BECBP, 35 x 72 x 17, input shaft front (simplified envelope) | 1 | 1 | Bearing steel 100Cr6 (purchased standard) | S5M-301; S5M-309 | Main x1; S5M-301 x1; S5M-309 x1 | BUILT |
| 34 | S5M-402 | `S5M-402_Bearing_30207.ipt` | Tapered roller bearing 30207, 35 x 72 x 18.25, countershaft front and rear (simplified envelope) | 2 | 2 | Bearing steel 100Cr6 (purchased standard) | S5M-302 (2); S5M-309 (2) | Main x2; S5M-302 x2; S5M-309 x2 | BUILT |
| 35 | S5M-403 | `S5M-403_Bearing_30208.ipt` | Tapered roller bearing 30208, 40 x 80 x 19.75, output shaft rear (simplified envelope) | 1 | 1 | Bearing steel 100Cr6 (purchased standard) | S5M-303; S5M-309 | Main x1; S5M-303 x1; S5M-309 x1 | BUILT |
| 36 | S5M-404 | `S5M-404_Needle_K20x26x17.ipt` | Needle roller cage K20x26x17, 20 x 26 x 17, input/output pilot bearing inside input shaft bore | 1 | 1 | Bearing steel 100Cr6 (purchased standard) | S5M-309 | Main x1; S5M-309 x1 | BUILT |
| 37 | S5M-405 | `S5M-405_Needle_K25x33x20.ipt` | Needle roller cage K25x33x20, 25 x 33 x 20, reverse idler on fixed pin | 1 | 1 | Bearing steel 100Cr6 (purchased standard) | S5M-307; S5M-309 | Main x1; S5M-307 x1; S5M-309 x1 | BUILT |
| 38 | S5M-406 | `S5M-406_Needle_K40x48x20.ipt` | Needle roller cage K40x48x20, 40 x 48 x 20, free gears 1st/2nd/3rd/5th on output shaft | 4 | 4 | Bearing steel 100Cr6 (purchased standard) | S5M-303 (4); S5M-309 (4) | Main x4; S5M-303 x4; S5M-309 x4 | BUILT |
| 39 | S5M-407 | `S5M-407_Seal_35x52x7.ipt` | Radial shaft seal 35 x 52 x 7, input shaft front, pressed into front bearing retainer | 1 | 1 | NBR 70 Shore A with steel case (purchased standard) | S5M-301; S5M-309 | Main x1; S5M-301 x1; S5M-309 x1 | BUILT |
| 40 | S5M-408 | `S5M-408_Seal_38x62x8.ipt` | Radial shaft seal 38 x 62 x 8, output shaft rear, pressed into rear bearing cover | 1 | 1 | NBR 70 Shore A with steel case (purchased standard) | S5M-303; S5M-309 | Main x1; S5M-303 x1; S5M-309 x1 | BUILT |
| 41 | S5M-409 | `S5M-409_Bolt_M8x30.ipt` | ISO 4762 socket head cap screw M8x30 class 8.8: design BOM calls for 18; actual CAD placement in S5M-310 (Rev A.3) is 36 (24 casing flange in tapped bosses in lower casing, 6 front bearing retainer, 6 rear bearing cover); 4 former lever-housing bolts replaced by 4x S5M-420 M8x140 | 18 | 0 | ISO 898-1 class 8.8 alloy steel (modelled class 8.8), zinc-flake coated | S5M-310 (36) | Main x0; S5M-310 x36 (24 casing flange + 6 front retainer + 6 rear cover) | BUILT |
| 42 | S5M-410 | `S5M-410_Bolt_M8x40.ipt` | ISO 4762 socket head cap screw M8x40 class 8.8: design BOM calls for 16 (lower casing / housing flange); NOT USED in Rev A.3 - flange bolts are 24x S5M-409 M8x30 in tapped bosses of lower casing; IPT only, not placed | 16 | 0 | ISO 898-1 class 8.8 alloy steel (modelled class 8.8), zinc-flake coated | Not placed - IPT only | Not placed in any assembly (IPT only) | BUILT - IPT ONLY / NOT INSTALLED |
| 43 | S5M-411 | `S5M-411_Bolt_M8x25.ipt` | ISO 4762 socket head cap screw M8x25 class 8.8 (Rev A.3 length 25, was M8x16): inspection cover, 6x in S5M-310 into tapped bosses in upper cover (19 mm engagement) | 6 | 0 | ISO 898-1 class 8.8 alloy steel (modelled class 8.8), zinc-flake coated | S5M-310 (6) | Main x0; S5M-310 x6 | BUILT |
| 44 | S5M-412 | `S5M-412_Bolt_M10x35.ipt` | ISO 4762 socket head cap screw M10x35 class 8.8 (modelled class 8.8; design BOM called it hex flange bolt M10x35 grade 10.9): design BOM calls for 4 (output flange to output shaft); not placed in any assembly - IPT only (external driveline companion-flange interface; flange axial retention not modelled) | 4 | 0 | ISO 898-1 class 8.8 alloy steel (modelled class 8.8), zinc-flake coated | Not placed - IPT only | Not placed in any assembly (IPT only) | BUILT - IPT ONLY / NOT INSTALLED |
| 45 | S5M-413 | `S5M-413_Washer_M8.ipt` | Flat washer M8: design BOM calls for 40 (one per M8 bolt 18+16+6); actual CAD placement (Rev A.3) is 28 in S5M-310 (24 casing flange under S5M-409 heads + 4 lever housing under S5M-420 heads on gate plate) - no washers under the 6 front retainer and 6 rear bearing cover bolts; BOM Qty kept at 40 for audit | 40 | 0 | Hardened steel 200 HV, zinc-plated | S5M-310 (28) | Main x0; S5M-310 x28 (24 casing flange + 4 lever housing) | BUILT |
| 46 | S5M-414 | `S5M-414_Washer_M10.ipt` | Flat washer M10: design BOM calls for 4 (one per M10x35 output flange bolt); not placed in any assembly - IPT only | 4 | 0 | Hardened steel 200 HV, zinc-plated | Not placed - IPT only | Not placed in any assembly (IPT only) | BUILT - IPT ONLY / NOT INSTALLED |
| 47 | S5M-415 | `S5M-415_Plug_M18x1.5.ipt` | Threaded plug M18x1.5 (seal ring not modelled): drain (magnetic), fill and oil-level plugs; Rev A.3 long shank 30 mm (overall 38 mm) - drain in D30 inner boss, fill in D30 inner boss, level in D30 outer boss; thread engagement 30 mm = 1.67 d | 3 | 3 | Steel, zinc-plated (seal ring not modelled) | S5M-310 (3) | Main x3; S5M-310 x3 | BUILT |
| 48 | S5M-416 | `S5M-416_Breather_M12x1.5.ipt` | Breather / vent M12x1.5 in upper cover; Rev A.3 long shank 18 mm (overall 29 mm) through D22 boss + 10 mm top wall = 18 mm engagement = 1.5 d (body modelled steel; design BOM listed PA66 body/steel thread; 3 mm vent hole) | 1 | 1 | Steel, zinc-plated (body modelled Steel, Alloy; purchased breather - design BOM listed PA66 body / steel thread) | S5M-310 | Main x1; S5M-310 x1 | BUILT |
| 49 | S5M-417 | `S5M-417_Dowel_Pin_8x24.ipt` | Dowel pin dia 8 x 24, casing / cover alignment | 4 | 0 | Hardened steel 60 HRC, ground | S5M-310 (4) | Main x0; S5M-310 x4 | BUILT |
| 50 | S5M-418 | `S5M-418_SnapRing_35.ipt` | Snap ring for dia 35 shaft: design BOM calls for 2 (input/countershaft bearings); not placed in any assembly - IPT only | 2 | 0 | Spring steel C67S, phosphated | Not placed - IPT only | Not placed in any assembly (IPT only) | BUILT - IPT ONLY / NOT INSTALLED |
| 51 | S5M-419 | `S5M-419_SnapRing_40.ipt` | Snap ring for dia 40 shaft: design BOM calls for 2 (output shaft); not placed in any assembly - IPT only | 2 | 0 | Spring steel C67S, phosphated | Not placed - IPT only | Not placed in any assembly (IPT only) | BUILT - IPT ONLY / NOT INSTALLED |
| 70 | S5M-420 | `S5M-420_Bolt_M8x140.ipt` | ISO 4762 socket head cap screw M8x140 class 8.8 (Rev A.3): shift lever housing + gate plate through-bolt into tapped bosses in upper cover (4x in S5M-310); clamps 6 mm gate plate + 114 mm tower + 1.6 mm washer + 18.4 mm thread engagement | 4 | 0 | ISO 898-1 class 8.8 alloy steel (modelled class 8.8), zinc-flake coated | S5M-310 (4) | Main x0; S5M-310 x4 (lever housing / gate plate through-bolts) | BUILT |

## 09_Housing

| Item | PartNo | FileName | Description | Qty | Main_Qty | Material_Spec | Subassembly | Placed_In | Status |
|---:|---|---|---|---:|---:|---|---|---|---|
| 52 | S5M-171 | `S5M-171_Lower_Casing.ipt` | Lower casing (sump half), split at Z = 0, X -12 to 522, Y -232 to 112, bottom Z = -110, wall 7; bearing bores, rail bores, plug bosses | 1 | 1 | AlSi10Mg | S5M-310 | Main x1; S5M-310 x1 | BUILT |
| 53 | S5M-172 | `S5M-172_Upper_Cover.ipt` | Upper cover (top half up to Z = +122), sealed to lower casing by S5M-176 gasket, 8x M8x30 | 1 | 1 | AlSi10Mg | S5M-310 | Main x1; S5M-310 x1 | BUILT |
| 54 | S5M-173 | `S5M-173_Front_Bearing_Retainer.ipt` | Front bearing retainer: carries input seal 35x52x7 and 7207 bearing outer ring, bolted to casing front face | 1 | 1 | AlSi10Mg | S5M-309; S5M-310 | Main x1; S5M-309 x1; S5M-310 x1 | BUILT |
| 55 | S5M-174 | `S5M-174_Rear_Bearing_Cover.ipt` | Rear bearing cover: carries output seal 38x62x8 and 30208 bearing outer ring | 1 | 1 | AlSi10Mg | S5M-309; S5M-310 | Main x1; S5M-309 x1; S5M-310 x1 | BUILT |
| 56 | S5M-175 | `S5M-175_Inspection_Cover.ipt` | Inspection cover 142x112x6 (X 14..156, Y -121..-9), 6x D9 holes, fastened with 6x M8x25 S5M-411 into tapped bosses in upper cover (19 mm engagement, Rev A.3); gasket seat on upper cover | 1 | 1 | AlSi10Mg | S5M-310 | Main x1; S5M-310 x1 | BUILT |
| 57 | S5M-176 | `S5M-176_Housing_Gasket.ipt` | Housing split-line gasket, 0.5 mm fibre, cut to casing flange (simplified flat part) | 1 | 1 | 0.5 mm fibre gasket sheet | S5M-310 | Main x1; S5M-310 x1 | BUILT |
| 58 | S5M-177 | `S5M-177_Output_Flange.ipt` | Output flange, design intent bolted to output shaft rear with 4x M10x35 (S5M-412 bolts and S5M-414 washers are not placed in any assembly; flange placed alone in S5M-303 and main) | 1 | 1 | 42CrMo4 quenched and tempered | S5M-303 | Main x1; S5M-303 x1 | BUILT |
| 59 | S5M-178 | `S5M-178_Fork_Rail_Plug.ipt` | Fork rail bore plug, simplified plug closing the 4 rail bores at both casing ends | 8 | 0 | AlSi10Mg | S5M-308 (4); S5M-310 (4) | Main x0; S5M-308 x4; S5M-310 x4 | BUILT |

## 10_Subassemblies

| Item | PartNo | FileName | Description | Qty | Main_Qty | Material_Spec | Subassembly | Placed_In | Status |
|---:|---|---|---|---:|---:|---|---|---|---|
| 60 | S5M-301 | `S5M-301_Input_Shaft_Assembly.iam` | Input shaft subassembly: S5M-101 + 401 + 404 + 418; supported in front bearing 7207, rear nose pilots in output shaft via K20x26x17 | 1 | 0 | ASSY | Not nested in main (standalone module IAM) | Not nested in main (standalone module IAM, 3 occurrences) | BUILT |
| 61 | S5M-302 | `S5M-302_Countershaft_Assembly.iam` | Countershaft subassembly: S5M-102 cluster + 2x S5M-402 bearings + 1x S5M-418 snap ring | 1 | 0 | ASSY | Not nested in main (standalone module IAM) | Not nested in main (standalone module IAM, 3 occurrences) | BUILT |
| 62 | S5M-303 | `S5M-303_Output_Shaft_Assembly.iam` | Output shaft subassembly: S5M-103 + gears 111-115 + synchronizer sets 161-165 + 4x 406 needle cages + 403 bearing + 2x 419 snap rings + 177 flange with 4x 412 bolts and 414 washers | 1 | 0 | ASSY | Not nested in main (standalone module IAM) | Not nested in main (standalone module IAM, 40 occurrences) | BUILT |
| 63 | S5M-304 | `S5M-304_Sync_1_2.iam` | Synchronizer 1/2: hub 161, sleeve 162, 2x blocking ring 163, 3x strut 164, 2x spring 165 | 1 | 0 | ASSY | Not nested in main (standalone module IAM) | Not nested in main (standalone module IAM, 9 occurrences) | BUILT |
| 64 | S5M-305 | `S5M-305_Sync_3_4.iam` | Synchronizer 3/4: hub 161, sleeve 162, 2x blocking ring 163, 3x strut 164, 2x spring 165; sleeve +X engages 4th (input shaft dog ring) | 1 | 0 | ASSY | Not nested in main (standalone module IAM) | Not nested in main (standalone module IAM, 9 occurrences) | BUILT |
| 65 | S5M-306 | `S5M-306_Sync_5.iam` | Synchronizer 5th: hub 161, sleeve 162, 2x blocking ring 163, 3x strut 164, 2x spring 165 | 1 | 0 | ASSY | Not nested in main (standalone module IAM) | Not nested in main (standalone module IAM, 9 occurrences) | BUILT |
| 66 | S5M-307 | `S5M-307_Reverse_Idler_Assembly.iam` | Reverse idler subassembly: idler 121, fixed shaft 122, 2x thrust washer 123, needle cage 405; slides 49 mm on shaft | 1 | 0 | ASSY | Not nested in main (standalone module IAM) | Not nested in main (standalone module IAM, 5 occurrences) | BUILT |
| 67 | S5M-308 | `S5M-308_Shift_Selector_Assembly.iam` | Shift selector (standalone module, 36 occurrences; no bolts/washers - the 4 lever-housing S5M-420 bolts + 4 washers are placed in S5M-310): rails 131-138, lever 139, lever housing 140 (Z 128..242, D30 rod clearance), gate plate 141 (neutral cross channel + D12.4 lockout bore), selector finger 142 (20x13x16), 8x detent ball 143, 8x detent spring 144, 3x interlock pin 145, reverse lockout plunger 146 | 1 | 0 | ASSY | Not nested in main (standalone module IAM) | Not nested in main (standalone module IAM, 36 occurrences) | BUILT |
| 68 | S5M-309 | `S5M-309_Bearing_Support_Assembly.iam` | Bearing support (standalone module, 14 occurrences; no bolts/washers): bearings 401-406, seals 407-408, front retainer 173, rear bearing cover 174 | 1 | 0 | ASSY | Not nested in main (standalone module IAM) | Not nested in main (standalone module IAM, 14 occurrences) | BUILT |
| 69 | S5M-310 | `S5M-310_Housing_Assembly.iam` | Housing (Rev A.3, 94 occurrences): lower casing 171, upper cover 172, inspection cover 175, gasket 176, 4x rail plug 178, 36x bolt 409 (24 tapped casing flange + 6 front retainer + 6 rear cover), 28x washer 413 (24 flange + 4 lever-housing under bolt 420), 4x bolt 420 M8x140 (lever housing + gate plate), 6x bolt 411 M8x25 (inspection cover), 3x plug 415 (long shank), breather 416 (long shank), 4x dowel 417; bolts 410/412, washers 414, snap rings 418/419 not placed (S5M-410 superseded) | 1 | 0 | ASSY | Not nested in main (standalone module IAM, 94 occ) | Not nested in main (standalone module IAM, 94 occurrences in Rev A.3) | BUILT |

## 11_Main_Assembly

| Item | PartNo | FileName | Description | Qty | Main_Qty | Material_Spec | Subassembly | Placed_In | Status |
|---:|---|---|---|---:|---:|---|---|---|---|
| 71 | S5M-000 | `5Speed_Manual_Transmission.iam` | Complete 5-speed manual transmission main assembly: subassemblies 301-310 with shafts, gear trains, synchronizers, reverse idler, shift selector and housing | 1 | 0 | ASSY | - | Is the main assembly (not an occurrence) | BUILT |

## Notes and assumptions

- **Status:** every row is `BUILT` and verified on disk - 71 of 71 CAD files (60 `.ipt`, 10 module `.iam`,
  1 main `.iam`) are present; `tmt_bom.py --strict` exits 0. Rev A.3 added `S5M-420` Bolt M8x140
  (shift lever housing / gate plate through-bolt) and redefined `S5M-411` as M8x25.
- **Quantities:** `Qty` is the design piece count for one complete transmission (main assembly, qty 1)
  = **202 component pieces** (60 part numbers) + 10 module subassemblies + 1 main assembly = 213 rows-qty.
- **Placement (`Placed_In`, `Main_Qty`):** the main IAM is a flat kinematic master with **60 component
  occurrences referencing 44 distinct part numbers**; the 10 module IAMs are standalone breakdowns
  (222 occurrences total in Rev A.2/A.3; S5M-310 = 94; S5M-308 = 36) and are **not nested** in the main IAM.
  Therefore **142 design pieces are not instantiated in the main IAM** (16 part numbers).
  Full per-part reconciliation is in `00_Design_Basis/BOM_Reconciliation.md`.
- **Not placed anywhere (IPT only):** 5 part numbers / **28 pieces** are instantiated in no assembly
  (main or module): `S5M-410` Bolt M8x40 (16, superseded by tapped casing bosses), `S5M-412` Bolt M10x35 (4),
  `S5M-414` Washer M10 (4), `S5M-418` SnapRing 35 (2), `S5M-419` SnapRing 40 (2). They are delivered as
  verified IPT files only / design-BOM spares.
- **Hardware allocation actually built (`tmt_build_subs.py`, Rev A.3):** bolts/washers/plugs/dowels are in `S5M-310`:
  36x S5M-409 M8x30 (24 casing flange in tapped bosses of the lower casing + 6 front retainer + 6 rear bearing cover),
  4x S5M-420 M8x140 (lever housing + gate plate through-bolts into tapped upper-cover bosses),
  6x S5M-411 M8x25 (inspection cover into tapped bosses), 28x S5M-413 M8 washer (24 flange + 4 lever-housing),
  4x S5M-417 dowel pin (Z -12..12 flush, lower holes added), 3x S5M-415 plug (long shank 30 mm), 1x S5M-416 breather
  (long shank 18 mm), 4x S5M-178 rail plug. `S5M-308` carries 8x S5M-143 detent ball, 8x S5M-144 detent spring,
  3x S5M-145 interlock pin and 4x S5M-178 rail plug (balls seated at Z=104.8 in R4x1.2 rail notches; 5th rail balls at
  X=170 and 330). `S5M-309` carries no bolts or washers. Design-BOM hardware quantities (S5M-409 x18, S5M-410 x16,
  S5M-412 x4, S5M-413 x40, S5M-414 x4, S5M-418 x2, S5M-419 x2) differ from actual placements - recorded honestly in
  `BOM_Reconciliation.md`; `Qty` is not silently changed.
- **Synchronizers** are a common design: 3 hubs, 3 sleeves, 6 blocking rings, 9 struts, 6 springs
  (one set each in S5M-304, S5M-305, S5M-306). `S5M-303` also contains 3 complete sets of 161-165
  (3/3/6/9/6), so sync parts are duplicated between S5M-303 and S5M-304/305/306.
- **Bearing support duplication:** `S5M-309` repeats bearings/seals/needles also present in
  S5M-301/302/303/307 (S5M-401 x1, S5M-402 x2, S5M-403 x1, S5M-404 x1, S5M-405 x1, S5M-406 x4,
  S5M-407 x1, S5M-408 x1). `S5M-310` repeats S5M-173/174 (from S5M-309) and S5M-140/141 (from S5M-308).
- **Detents:** 8 balls + 8 springs = 2 per shift rail (neutral and engaged positions), all in S5M-308;
  rails S5M-131/133/135/137 now carry matching R4 x 1.2 deep detent notches at the ball positions.
- **Plugs:** S5M-415 M18x1.5 x3 (Rev A.3 long shank 30 mm) = drain in D30 inner boss, fill in D30 inner boss,
  oil-level in D30 outer boss; S5M-416 breather M12x1.5 x1 (Rev A.3 shank 18 mm) in D22 boss on upper cover.
- **Fork rail plugs:** S5M-178 x8 = 4 in S5M-308 + 4 in S5M-310 (same rail positions, duplicated modules).
- **Main assembly PartNo:** `S5M-000` is a placeholder project-code number for
  `5Speed_Manual_Transmission.iam` (no part number was assigned in the brief).
- **Materials** follow `tmt_params.py` MATERIALS (steel/brass/aluminium/fibre); bearing, seal, bolt and
  spring grades are standard purchased-part specifications (bolts modelled class 8.8). Simplified CAD envelopes
  (bearings, seals, threads, springs and gear teeth) keep the real interface dimensions.
