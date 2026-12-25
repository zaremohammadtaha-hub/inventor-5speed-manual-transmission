# -*- coding: utf-8 -*-
"""Build common synchronizer components (hub, sleeve, blocking ring, strut, spring).
Parts are built around local +Z, centred at z=0; assembly places them at hub stations.
Run inside Inventor: exec(open(...).read())
"""
import os, sys, math, time, traceback
ROOT = r"<WORKSPACE>\5Speed_Manual_Transmission"
HERE = os.path.join(ROOT, "14_Automation", "Build_Scripts")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import win32com.client, win32com.client.gencache
app = win32com.client.gencache.EnsureDispatch(app)
import tmt_params as P
import tmt_inv as T
T.init(app)
C = T.C
OUT = os.path.join(ROOT, "05_Synchronizers")
app.SilentOperation = True
RESULTS = {}

def save(doc, path, partno, desc, mat, title=None, key=None):
    info = T.finish_part(app, doc, path, partno, desc, mat, title=title)
    RESULTS[key or partno] = info
    print("SAVED", os.path.basename(path), "bodies", info["bodies"], "vol", info["vol_mm3"], "mat", info["material"])
    doc.Close(True)

try:
    # ------------------------------------------------------------ 161 Sync Hub
    path = os.path.join(OUT, "S5M-161_Sync_Hub.ipt"); T.close_if_open(app, path)
    doc = T.new_part(app); comp = doc.ComponentDefinition
    # blank OD 80, z -11..11
    T.circle_feature(app, comp, -11.0, 11.0, 80.0, op="join", name="Hub_Blank_OD80")
    # 24 external dog slots (width 5.5, depth 4 -> root r36), starting angle 7.5 deg
    T.rect_cut_pattern(app, comp, -11.2, 11.2, 35.6, 41.5, P.SYNC_DOG_SLOT_W, P.SYNC_DOG_TEETH,
                       angle0_deg=7.5, name="Hub_DogSlots_24x")
    # 3 widened strut slots at 7.5, 127.5, 247.5 deg (center on existing slots)
    for k, ang in enumerate((7.5, 127.5, 247.5)):
        T.rect_cut_pattern(app, comp, -11.2, 11.2, 30.5, 41.5, 10.0, 1, angle0_deg=ang, name="Hub_StrutSlot_%d" % (k + 1))
    # bore D46 through
    T.circle_feature(app, comp, -11.5, 11.5, 46.0, op="cut", name="Hub_Bore_D46")
    # 8 internal spline lugs (width 5.6, r 20.2..24.0)
    T.rect_cut_pattern(app, comp, -11.0, 11.0, 20.2, 24.2, 5.6, 8, angle0_deg=22.5, name="Hub_SplineLugs_8x", join=True)
    T.chamfer_circle_edges(app, comp, [-11.0, 11.0], 23.0, 0.8)
    save(doc, path, "S5M-161", "Synchronizer hub: 24-tooth dog hub OD80, D46 bore with 8 spline lugs, 3 strut slots, 16MnCr5 case-carburized (SIMPLIFIED dog profile)", "sync_hub")

    # ------------------------------------------------------------ 162 Sync Sleeve
    path = os.path.join(OUT, "S5M-162_Sync_Sleeve.ipt"); T.close_if_open(app, path)
    doc = T.new_part(app); comp = doc.ComponentDefinition
    # stepped OD: 92 / 84 groove / 92, total length 32 (-16..16)
    T.circle_feature(app, comp, -16.0, -4.0, 92.0, op="join", name="Sleeve_OD92_Front")
    T.circle_feature(app, comp, -4.0, 4.0, 84.0, op="join", name="Sleeve_GrooveOD84")
    T.circle_feature(app, comp, 4.0, 16.0, 92.0, op="join", name="Sleeve_OD92_Rear")
    T.circle_feature(app, comp, -16.5, 16.5, 80.8, op="cut", name="Sleeve_Bore_D80.8")
    # 24 internal lugs (width 5.1, r_in 36.4 .. r_out 41.2) at 7.5 deg + k*15 (fills hub slots at neutral)
    T.rect_cut_pattern(app, comp, -16.0, 16.0, P.SYNC_LUG_R_IN, 41.2, P.SYNC_LUG_W, P.SYNC_DOG_TEETH,
                       angle0_deg=7.5, name="Sleeve_Lugs_24x", join=True)
    # chamfer outer ends
    T.chamfer_circle_edges(app, comp, [-16.0, 16.0], 46.0, 1.2)
    T.chamfer_circle_edges(app, comp, [-4.0, 4.0], 42.0, 0.6)
    save(doc, path, "S5M-162", "Synchronizer sliding sleeve: OD92, fork groove D84x8, bore 80.8 with 24 internal dog lugs, travel +/-9.5, 16MnCr5 case-carburized (SIMPLIFIED dog profile)", "sync_hub")

    # ------------------------------------------------------------ 163 Blocking Ring
    path = os.path.join(OUT, "S5M-163_Blocking_Ring.ipt"); T.close_if_open(app, path)
    doc = T.new_part(app); comp = doc.ComponentDefinition
    T.circle_feature(app, comp, -2.0, 2.0, 70.0, op="join", name="Ring_Blank_OD70")
    T.circle_feature(app, comp, -2.5, 2.5, 63.2, op="cut", name="Ring_ConeBore_D63.2")
    T.chamfer_circle_edges(app, comp, [-2.0, 2.0], 35.0, 0.7)
    T.chamfer_circle_edges(app, comp, [-2.0, 2.0], 31.6, 0.5)
    save(doc, path, "S5M-163", "Synchronizer blocking ring: brass cone ring OD70 / cone bore D63.2 x 4 wide, 7 deg friction cone (SIMPLIFIED: no index tabs)", "sync_ring")

    # ------------------------------------------------------------ 164 Sync Strut
    path = os.path.join(OUT, "S5M-164_Sync_Strut.ipt"); T.close_if_open(app, path)
    doc = T.new_part(app); comp = doc.ComponentDefinition
    # block x 30.8..34.8 (radial), y +/-4.0, z -10..10 (sit in widened hub slots)
    T.rect_feature(app, comp, -10.0, 10.0, 30.8, -4.0, 34.8, 4.0, op="join", name="Strut_Block_8x4x20")
    T.chamfer_circle_edges
    save(doc, path, "S5M-164", "Synchronizer strut (key): 8x4x20 mm block in hub strut slot, 16MnCr5", "sync_hub")

    # ------------------------------------------------------------ 165 Sync Spring (garter)
    path = os.path.join(OUT, "S5M-165_Sync_Spring.ipt"); T.close_if_open(app, path)
    doc = T.new_part(app); comp = doc.ComponentDefinition
    T.circle_feature(app, comp, -0.6, 0.6, 72.0, op="join", name="Spring_OD72")
    T.circle_feature(app, comp, -1.0, 1.0, 70.2, op="cut", name="Spring_ID70.2")
    save(doc, path, "S5M-165", "Synchronizer garter spring: simplified wire ring OD72 x 0.9 radial x 1.2 wide around blocking ring, spring steel (SIMPLIFIED ENVELOPE)", "sync_hub")

    print("SYNC_PARTS_OK", len(RESULTS))
    import json
    os.makedirs(os.path.join(ROOT, "work"), exist_ok=True)
    with open(os.path.join(ROOT, "work", "sync_parts_result.json"), "w") as f:
        json.dump(RESULTS, f, indent=1)
except Exception:
    traceback.print_exc()
finally:
    app.SilentOperation = False
