# Automation scripts (reference copy) — 5-speed manual transmission

These scripts are the Python / Autodesk Inventor COM automation used to build, check and document the S5M 5-speed manual transmission. They are included for provenance and review.

## Folders

| Folder | Contents |
|---|---|
| `Build_Scripts/` | Parametric builders and helpers: `tmt_params.py` (design parameters), `tmt_gear_math.py`, `tmt_parts_*.py` (shafts, gears, synchronisers, selector, housing), `tmt_build_subs.py`, `tmt_main_build*.py`, `tmt_drawings.py`, `tmt_pdf_merge.py`, plus the shared kit (`inventor_bridge.py`, `inv_helpers.py`, `inv_primitives.py`, `inv_preflight.py`, `inv_fast_draw.py`, `inv_templates.py`, `inv_drawing_kit.py`). |
| `Validation_Scripts/` | Checks and studies: gear-math unit test, DOF audit, interference runs, configured-position generation/verification, kinematic simulation (`tmt_sim.py`), selector rig and far-view renders, designer iProperty setter. |
| `iLogic_Rules/Select_Gear.iLogic` | iLogic rule used for gear selection in the main model. Native iLogic execution in Inventor was not verified as part of the published checks. |

## Notes before running anything

- They target **Autodesk Inventor Professional 2027** through `win32com` and were written for the author's original workspace layout.
- Local machine paths in these copies have been redacted (`<WORKSPACE>`, `<REPO_ROOT>`, `<USERPROFILE>`). Output paths follow the original project layout (`01_Input_Shaft/`, `11_Main_Assembly/`, `16_Exports/`, …) rather than this repository's normalized `cad/`, `drawings/`, `exports/` layout, so the scripts need path adaptation before they can regenerate files.
- Some scripts depend on the authoring workspace's project file and on each other in a fixed order; they are reference source, not a one-click rebuild kit.
- Several build/validation scripts create or replace files in their output folders. Do not run them against the only copy of your CAD.
