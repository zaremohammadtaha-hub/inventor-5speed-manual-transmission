# S5M Drawing Package Index (12_Drawings)

All drawings are Autodesk Inventor 2027 ISO A3 landscape sheets (`*.idw`), exported 1 page each to PDF (`*.pdf`), and merged into `16_Exports/S5M_Drawing_Package.pdf` (19 pages).
Every sheet is generated from the live native models by `14_Automation/Build_Scripts/tmt_drawings.py`; views are true Inventor projections and the overall dimensions are placed from actual drawing curves and verified against the model extents (manifest `*.dims.json` per sheet).

| # | Required drawing topic | File (IDW/PDF) | Content |
|---|---|---|---|
| 1 | Complete transmission assembly | `S5M-D01_Transmission_Assembly` | GA front/top/side orthographic views + shaded iso, overall dims 685 x 468 x 377 mm, design data, top-level BOM summary |
| 2 | Exploded transmission assembly | `S5M-D02_Exploded_Internal_Layout` | Internal/exploded layout presentation views (main assembly iso, noted assembly sequence & key component table; cutaway renders in `16_Exports/Screenshots`) |
| 3 | Main housing | `S5M-D03_Lower_Casing` | Lower casing S5M-171: front/top/side + iso, overall dims, notes & material |
| 4 | Housing cover | `S5M-D04_Upper_Cover` | Upper cover S5M-172: front/top/side + iso, overall dims, notes & material |
| 5 | Input shaft | `S5M-D05_Input_Shaft` | S5M-101: side HLR + end view (teeth/dog ring) + iso, overall 194 x 103.84 mm, z26 gear data table, material/heat treatment |
| 6 | Countershaft | `S5M-D06_Countershaft` | S5M-102 integral cluster: shaded side/end/iso, full gear data table for z42/37/30/21/45/20 |
| 7 | Output shaft | `S5M-D07_Output_Shaft` | S5M-103: side HLR + end + iso, overall 519 x 46 mm, notes/material |
| 8 | First gear pair | `S5M-D08_Gear_Pair_1st` | Output gear S5M-113 z47 RH + gear-pair data for z47/z21, shaded views, notes |
| 9 | Second gear pair | `S5M-D09_Gear_Pair_2nd` | Output gear S5M-112 z38 RH + data z38/z30 |
| 10 | Third gear pair | `S5M-D10_Gear_Pair_3rd` | Output gear S5M-111 z31 RH + data z31/z37 |
| 11 | Fifth gear pair | `S5M-D11_Gear_Pair_5th` | Output gear S5M-114 z23 RH + data z23/z45 |
| 12 | Reverse gear train | `S5M-D12_Reverse_Gear_Train` | Reverse output gear S5M-115 z45 spur + data for z45/z20/z18 and triangle geometry; ratio -3.6346 |
| 13 | Reverse idler | `S5M-D13_Reverse_Idler` | S5M-121 z18 spur, bore D33, hub D56/D45x8 fork groove, travel 49 mm |
| 14 | Synchronizer hub assemblies | `S5M-D14_Sync_Hub` | S5M-161 hub (24-tooth dog hub OD80, D46 bore 8 spline lugs, strut slots) + module sync assemblies S5M-304/305/306 in `10_Subassemblies` |
| 15 | Sliding synchronizer sleeves | `S5M-D15_Sync_Sleeve` | S5M-162 sleeve OD92, fork groove D84x8, 24 internal lugs, width 32, travel +/-8.8 realized in CAD Rev A.2 (design 9.5; 0.2 mm face clearance) |
| 16 | Shift forks | `S5M-D16_Shift_Forks` | S5M-132 fork 1/2 (plus forks 3/4, 5th, Reverse in `07_Shift_Selector`) |
| 17 | Selector rails | `S5M-D17_Selector_Rails` | S5M-131 rail 1/2 (4 rails in `07_Shift_Selector`) |
| 18 | Gear selector assembly | `S5M-D18_Gear_Selector_Assembly` | S5M-308 shift selector module assembly (rails, forks, lever, tower, gate plate, detents, interlock, lockout) |
| 19 | Bearing support details | `S5M-D19_Bearing_Support_Details` | S5M-309 bearing & support module assembly + retainers S5M-173/174 |

## Honest limitations
- Each sheet carries the main overall dimensions and the complete feature/parameter data block; individual features of complex castings and gears are fully defined in the native IPT models rather than every feature being individually dimensioned on the sheet.
- Gear pair, countershaft and reverse drawings use **shaded drawing views** (not HLR) because hidden-line projection of multi-gear 3D involute clusters exceeded practical computation time.
- No section views / detail views / balloons were produced on the sheets (time limit); the internal arrangement is shown by the cutaway screenshots and the 308/309 module assemblies.
- Tolerances/thread callouts are given as general notes (ISO 2768-mK, H7/h6 fits, M18x1.5, M12x1.5, M8, M10); individual thread callouts per hole are not annotated.
- D02 is an internal-layout/exploded presentation sheet; a true exploded presentation (`.ipn`) file was not produced.
