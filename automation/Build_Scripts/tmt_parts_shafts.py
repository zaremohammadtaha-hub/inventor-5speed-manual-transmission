# -*- coding: utf-8 -*-
"""Build the three main shafts: input shaft (integral z26 RH), countershaft cluster (6 integral gears), output shaft.
Run inside Inventor: TMT_ONLY=['input','output'] ; exec(open(...).read(), globals())
"""
import os, sys, math, time, json, traceback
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
app.SilentOperation = True
ONLY = globals().get("TMT_ONLY", ["input", "output", "countershaft"])
RESULTS = {}
RES_PATH = os.path.join(ROOT, "work", "shaft_parts_result.json")
if os.path.isfile(RES_PATH):
    try:
        RESULTS = json.load(open(RES_PATH))
    except Exception:
        RESULTS = {}


def save(doc, path, partno, desc, mat_key, key, title=None):
    info = T.finish_part(app, doc, path, partno, desc, mat_key, title=title)
    RESULTS[key] = info
    json.dump(RESULTS, open(RES_PATH, "w"), indent=1)
    print("SAVED", os.path.basename(path), "bodies", info["bodies"], "feats", info["feats"], "vol", info["vol_mm3"], "bbox", info["bbox"], "mat", info["material"])
    doc.Close(True)


def build_input():
    path = os.path.join(ROOT, "01_Input_Shaft", "S5M-101_Input_Shaft.ipt")
    T.close_if_open(app, path)
    doc = T.new_part(app); comp = doc.ComponentDefinition
    t0 = time.time()
    segs = [
        (-100.0, -36.0, 32.0), (-36.0, -28.0, 38.0), (-28.0, 8.5, 35.0),
        (8.5, 25.0, 42.0), (65.0, 85.0, 42.0), (85.0, 94.0, 80.0),
    ]
    for i, (z0, z1, d) in enumerate(segs):
        T.circle_feature(app, comp, z0, z1, d, op="join", name="Input_Seg_%d_D%.0f" % (i + 1, d))
    # integral input gear z26 RH (root cylinder + tooth loft + pattern)
    rf, lf, pf, gi = T.add_gear_teeth(app, comp, P.GEARS["input_26"], z_start=25.0, z_end=65.0, name_prefix="InputGear_z26")
    print("  input gear teeth done t=%.1f" % (time.time() - t0), gi)
    # front clutch spline: 12 slots on D32, width 4.0, depth 2.0
    T.rect_cut_pattern(app, comp, -100.2, -35.8, 13.6, 16.8, 4.0, 12, angle0_deg=15.0, name="ClutchSpline_12x")
    # 4th direct dog ring slots: 24 slots, width 5.5, depth 4, z 85..94 at 7.5 deg + k*15
    T.rect_cut_pattern(app, comp, 84.9, 94.0, 35.6, 41.5, P.SYNC_DOG_SLOT_W, P.SYNC_DOG_TEETH, angle0_deg=7.5, name="InputDogSlots_24x")
    # pilot bore D26 from rear face z=94 to bottom z=66
    T.circle_feature(app, comp, 66.0, 94.5, 26.0, op="cut", name="PilotBore_D26x28")
    # chamfers skipped on toothed body (edge-scan cost); see drawing notes
    # user parameters
    params = comp.Parameters.UserParameters
    for nm, ex in [("Input_Shaft_Diameter", "35 mm"), ("Input_Gear_Teeth", "26 ul"),
                   ("Gear_Module_Normal", "3.5 mm"), ("Gear_Helix_Angle", "20 deg"),
                   ("Input_Torque", "350 N m"), ("Design_Torque", "525 N m")]:
        try:
            params.AddByExpression(nm, ex, "mm" if "mm" in ex else ("ul" if "ul" in ex else ("deg" if "deg" in ex else "N m")))
        except Exception as e:
            print("  param warn", nm, str(e)[:60])
    save(doc, path, "S5M-101",
         "Input shaft: integral z26 RH helical gear (mn3.5 beta20), clutch spline 12T, D35 bearing/seal journals, 24-tooth 4th-direct dog ring, D26 pilot bore. 18CrNiMo7-6 case-carburized, journals ground.",
         "gears", "input", title="Input Shaft S5M-101")
    print("input built in %.1fs" % (time.time() - t0))


def build_output():
    path = os.path.join(ROOT, "03_Output_Shaft", "S5M-103_Output_Shaft.ipt")
    T.close_if_open(app, path)
    doc = T.new_part(app); comp = doc.ComponentDefinition
    t0 = time.time()
    segs = [
        (66.0, 94.0, 20.0), (94.0, 97.0, 30.0), (97.0, 98.9, 40.0),
        (98.9, 121.0, 46.0),          # 3/4 sync hub seat
        (121.0, 248.9, 40.0),         # 3rd & 2nd free gear seats
        (248.9, 271.0, 46.0),         # 1/2 sync hub seat
        (271.0, 341.9, 40.0),         # 1st free gear seat
        (341.9, 364.0, 46.0),         # 5th sync hub seat
        (364.0, 430.0, 40.0),         # 5th free gear seat
        (430.0, 472.0, 46.0),         # reverse gear seat
        (472.0, 516.0, 40.0),         # rear bearing journal region (30208 center 505)
        (516.0, 520.0, 46.0),         # bearing shoulder
        (520.0, 542.0, 38.0),         # seal journal (38x62x8)
        (542.0, 585.0, 35.0),         # output flange spline
    ]
    for i, (z0, z1, d) in enumerate(segs):
        T.circle_feature(app, comp, z0, z1, d, op="join", name="Output_Seg_%d_D%.0f" % (i + 1, d))
    # spline slots on 3 sync hub seats + reverse gear seat: 8 slots at 22.5 deg + k*45
    for nm, (z0, z1) in [("Hub34", (99.2, 120.8)), ("Hub12", (249.2, 270.8)), ("Hub5", (342.2, 363.8)), ("RevGear", (431.0, 471.0))]:
        T.rect_cut_pattern(app, comp, z0, z1, 19.8, 24.5, 5.6, 8, angle0_deg=22.5, name="ShaftSpline_%s_8x" % nm)
    # output flange spline at D35 rear end: 8 slots at 22.5 deg
    T.rect_cut_pattern(app, comp, 542.2, 584.8, 14.5, 18.5, 5.6, 8, angle0_deg=22.5, name="FlangeSpline_8x")
    # chamfers skipped (edge-scan cost)
    params = comp.Parameters.UserParameters
    for nm, ex, unit in [("Output_Shaft_Diameter", "40 mm", "mm"), ("Output_Shaft_Max_Diameter", "46 mm", "mm"),
                         ("Input_Torque", "350 N m", "N m"), ("Design_Torque", "525 N m", "N m")]:
        try:
            params.AddByExpression(nm, ex, unit)
        except Exception as e:
            print("  param warn", nm, str(e)[:60])
    save(doc, path, "S5M-103",
         "Output shaft: D20 pilot nose, D40 gear seats (needle bearings K40x48x20), 3x D46 8-lug sync hub/reverse-gear seats, D40 rear bearing journal, D38 seal journal, D35 8-spline output flange drive. 42CrMo4 quenched & tempered, journals ground.",
         "shafts", "output", title="Output Shaft S5M-103")
    print("output built in %.1fs" % (time.time() - t0))


def build_countershaft():
    path = os.path.join(ROOT, "02_Countershaft", "S5M-102_Countershaft_Cluster.ipt")
    T.close_if_open(app, path)
    doc = T.new_part(app); comp = doc.ComponentDefinition
    t0 = time.time()
    # core D50 + bearing journals D35
    T.circle_feature(app, comp, 9.125, 495.875, 50.0, op="join", name="CS_Core_D50")
    T.circle_feature(app, comp, -9.125, 9.125, 35.0, op="join", name="CS_Journal_Front_D35")
    T.circle_feature(app, comp, 495.875, 514.125, 35.0, op="join", name="CS_Journal_Rear_D35")
    order = ["cs_42", "cs_3", "cs_2", "cs_1", "cs_5", "rev_cs"]
    for key in order:
        g = P.GEARS[key]
        z0 = g["station"] - g["b"] / 2.0; z1 = g["station"] + g["b"] / 2.0
        rf, lf, pf, gi = T.add_gear_teeth(app, comp, g, z_start=z0, z_end=z1, name_prefix="CS_%s_z%d" % (key, g["z"]))
        print("  %s done t=%.1f" % (key, time.time() - t0), {k: (round(v, 3) if isinstance(v, float) else v) for k, v in gi.items()})
    params = comp.Parameters.UserParameters
    for nm, ex, unit in [("Countershaft_Diameter", "50 mm", "mm"), ("Gear_Module_Normal", "3.5 mm", "mm"),
                         ("Gear_Helix_Angle", "20 deg", "deg"), ("Main_Center_Distance", "126.637 mm", "mm"),
                         ("Input_Torque", "350 N m", "N m"), ("Design_Torque", "525 N m", "N m")]:
        try:
            params.AddByExpression(nm, ex, unit)
        except Exception as e:
            print("  param warn", nm, str(e)[:60])
    save(doc, path, "S5M-102",
         "Countershaft gear cluster (integral): z42 input-driven LH, z37 3rd LH, z30 2nd LH, z21 1st LH, z45 5th LH, z20 reverse pinion spur 25deg; D50 core, D35 tapered-roller journals 30207. 18CrNiMo7-6 case-carburized.",
         "gears", "countershaft", title="Countershaft Gear Cluster S5M-102")
    print("countershaft built in %.1fs" % (time.time() - t0))


try:
    if "input" in ONLY:
        build_input()
    if "output" in ONLY:
        build_output()
    if "countershaft" in ONLY:
        build_countershaft()
    print("SHAFT_PARTS_OK", list(RESULTS.keys()))
except Exception:
    traceback.print_exc()
finally:
    app.SilentOperation = False

