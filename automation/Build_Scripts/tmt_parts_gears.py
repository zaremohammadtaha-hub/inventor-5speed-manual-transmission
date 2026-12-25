# -*- coding: utf-8 -*-
"""Build output-shaft free gears, reverse output gear and reverse idler (genuine involute teeth from cache)."""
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
ONLY = globals().get("TMT_ONLY", ["out_3", "out_2", "out_1", "out_5", "rev_out", "rev_idler"])
RESULTS = {}
RES_PATH = os.path.join(ROOT, "work", "gear_parts_result.json")
if os.path.isfile(RES_PATH):
    try:
        RESULTS = json.load(open(RES_PATH))
    except Exception:
        RESULTS = {}


def add_params(comp, items):
    for nm, ex, unit in items:
        try:
            comp.Parameters.UserParameters.AddByExpression(nm, ex, unit)
        except Exception as e:
            print("  param warn", nm, str(e)[:50])


def save(doc, path, partno, desc, mat, key, title):
    info = T.finish_part(app, doc, path, partno, desc, mat, title=title)
    RESULTS[key] = info
    json.dump(RESULTS, open(RES_PATH, "w"), indent=1)
    print("SAVED", os.path.basename(path), "bodies", info["bodies"], "feats", info["feats"], "vol", info["vol_mm3"], "bbox", info["bbox"], "mat", info["material"])
    doc.Close(True)


def build_free_gear(key, dog_span, neck_span, part_min, part_max, partno, fname, title, ratio_param, ratio_expr):
    g = P.GEARS[key]
    path = os.path.join(ROOT, "04_Gear_Sets", fname)
    T.close_if_open(app, path)
    doc = T.new_part(app); comp = doc.ComponentDefinition
    t0 = time.time()
    face0 = g["station"] - g["b"] / 2.0; face1 = g["station"] + g["b"] / 2.0
    # teeth first (root cylinder + loft + pattern)
    rf, lf, pf, gi = T.add_gear_teeth(app, comp, g, z_start=face0, z_end=face1, name_prefix="Gear_%s_z%d" % (key, g["z"]))
    # dog ring blank r40 overlapping face and neck
    d0, d1 = dog_span
    T.circle_feature(app, comp, d0 - 0.25, d1 + 0.25, 80.0, op="join", name="DogRing_Blank_OD80")
    # cone neck r31.3 over blocking-ring zone, overlapping dog ring
    n0, n1 = neck_span
    T.circle_feature(app, comp, n0, n1 + 0.3, 62.6, op="join", name="ConeNeck_D62.6")
    # dog slots 24x at 7.5 deg
    zc0, zc1 = (d0, d1 + 0.3) if key == "out_2" else (d0 - 0.3, d1)
    T.rect_cut_pattern(app, comp, zc0, zc1, 35.6, 41.5, P.SYNC_DOG_SLOT_W, P.SYNC_DOG_TEETH, angle0_deg=7.5,
                       name="DogSlots_z%d_24x" % g["z"])
    # bore D48 through whole gear
    T.circle_feature(app, comp, part_min - 0.5, part_max + 0.5, 48.0, op="cut", name="Bore_D48H7_NeedleSeat")
    add_params(comp, [("Gear_Module_Normal", "3.5 mm", "mm"), ("Gear_Helix_Angle", "20 deg", "deg"),
                      ("Gear_Pressure_Angle", "20 deg", "deg"), ("Gear_Face_Width", "%.1f mm" % g["b"], "mm"),
                      ("Main_Center_Distance", "126.637 mm", "mm"), (ratio_param, ratio_expr, "ul"),
                      ("Input_Torque", "350 N m", "N m"), ("Design_Torque", "525 N m", "N m")])
    desc = ("%s: z%d %s helical (mn3.5 beta20), b=%.0f, 24-tooth dog ring (OD80, slot 5.5x4) + 7deg cone neck D62.6, bore D48 (needle bearing K40x48x20). 18CrNiMo7-6 case-carburized."
            % (title, g["z"], "RH", g["b"]))
    save(doc, path, partno, desc, "gears", key, title)
    print("  %s built in %.1fs %s" % (key, time.time() - t0, {k: round(v, 2) for k, v in gi.items() if k in ("rf", "ra", "twist_deg")}))


def build_rev_out():
    g = P.GEARS["rev_out"]
    path = os.path.join(ROOT, "04_Gear_Sets", "S5M-115_Gear_Reverse_Output.ipt")
    T.close_if_open(app, path)
    doc = T.new_part(app); comp = doc.ComponentDefinition
    t0 = time.time()
    face0 = g["station"] - g["b"] / 2.0; face1 = g["station"] + g["b"] / 2.0
    rf, lf, pf, gi = T.add_gear_teeth(app, comp, g, z_start=face0, z_end=face1, name_prefix="Gear_rev_out_z45")
    T.circle_feature(app, comp, 430.5, 471.5, 46.0, op="cut", name="Bore_D46H7")
    T.rect_cut_pattern(app, comp, 431.0, 471.0, 20.2, 24.2, 5.6, 8, angle0_deg=22.5, name="HubSplineLugs_8x", join=True)
    add_params(comp, [("Gear_Module_Normal", "3.5 mm", "mm"), ("Gear_Pressure_Angle", "25 deg", "deg"),
                      ("Gear_Face_Width", "40 mm", "mm"), ("Reverse_Gear_Ratio", "-3.634615 ul", "ul"),
                      ("Input_Torque", "350 N m", "N m"), ("Design_Torque", "525 N m", "N m")])
    desc = "Reverse driven gear z45 spur (m3.5, alpha25, b40), fixed on output shaft via D46 bore with 8 spline lugs, 18CrNiMo7-6 case-carburized."
    save(doc, path, "S5M-115", desc, "gears", "rev_out", "Reverse Output Gear S5M-115")
    print("  rev_out built in %.1fs" % (time.time() - t0))


def build_rev_idler():
    g = P.GEARS["rev_idler"]
    path = os.path.join(ROOT, "06_Reverse_Mechanism", "S5M-121_Reverse_Idler.ipt")
    T.close_if_open(app, path)
    doc = T.new_part(app); comp = doc.ComponentDefinition
    t0 = time.time()
    face0 = 481.0; face1 = 521.0
    rf, lf, pf, gi = T.add_gear_teeth(app, comp, g, z_start=face0, z_end=face1, name_prefix="Idler_z18")
    # hub with fork groove: front disc D56 [463,468], core D45 [468,476], rear disc D56 [476,482]
    T.circle_feature(app, comp, 463.0, 468.0, 56.0, op="join", name="IdlerHub_DiscFront_D56")
    T.circle_feature(app, comp, 468.0, 476.0, 45.0, op="join", name="IdlerHub_GrooveCore_D45")
    T.circle_feature(app, comp, 476.0, 482.0, 56.0, op="join", name="IdlerHub_DiscRear_D56")
    T.circle_feature(app, comp, 462.5, 521.5, 33.0, op="cut", name="Bore_D33H7_Needle_K25x33x20")
    add_params(comp, [("Gear_Module_Normal", "3.5 mm", "mm"), ("Gear_Pressure_Angle", "25 deg", "deg"),
                      ("Gear_Face_Width", "40 mm", "mm"), ("Reverse_Gear_Ratio", "-3.634615 ul", "ul")])
    desc = "Reverse idler gear z18 spur (m3.5, alpha25, b40), bore D33 H7 for needle bearing K25x33x20 on fixed D25 pin, hub D56 with D45x8 fork groove, slides 49 mm axially to engage. 18CrNiMo7-6 case-carburized."
    save(doc, path, "S5M-121", desc, "gears", "rev_idler", "Reverse Idler Gear S5M-121")
    print("  rev_idler built in %.1fs" % (time.time() - t0))


try:
    specs = [
        ("out_3", (126.0, 135.0), (121.5, 125.5), 121.5, 171.0, "S5M-111", "S5M-111_Gear_3rd_Output.ipt", "3rd Gear Output", "Third_Gear_Ratio", "1.3534 ul"),
        ("out_2", (235.0, 244.0), (244.5, 248.5), 195.0, 248.5, "S5M-112", "S5M-112_Gear_2nd_Output.ipt", "2nd Gear Output", "Second_Gear_Ratio", "2.0462 ul"),
        ("out_1", (276.0, 285.0), (271.5, 275.5), 271.5, 330.0, "S5M-113", "S5M-113_Gear_1st_Output.ipt", "1st Gear Output", "First_Gear_Ratio", "3.6154 ul"),
        ("out_5", (369.0, 378.0), (364.5, 368.5), 364.5, 412.0, "S5M-114", "S5M-114_Gear_5th_Output.ipt", "5th Gear Output", "Fifth_Gear_Ratio", "0.8256 ul"),
    ]
    for key, dog, neck, pmin, pmax, pn, fn, title, rp, rex in specs:
        if key in ONLY:
            build_free_gear(key, dog, neck, pmin, pmax, pn, fn, title, rp, rex)
    if "rev_out" in ONLY:
        build_rev_out()
    if "rev_idler" in ONLY:
        build_rev_idler()
    print("GEAR_PARTS_OK", list(RESULTS.keys()))
except Exception:
    traceback.print_exc()
finally:
    app.SilentOperation = False
